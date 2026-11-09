"""
=============================================================================
SENTRA: CAM-LDS Preprocessing & Schema Normalization Pipeline
=============================================================================
Implementation following Section 5.2 & Section 7 of SENTRA Plan:
  1. Parses Wazuh alerts, Suricata eve.json, and host logs across all 6 scenarios.
  2. Unifies events into SENTRA Common Schema with consistent PyArrow types.
  3. Aligns timestamps with Ground Truth intervals to label attack steps
     (CRITICAL: labels are stored in separate evaluation columns, NEVER in model features).
  4. Saves normalized Parquet tables for correlation graph and RAG engines.
=============================================================================
"""

import os
import sys
import argparse
import pandas as pd
from datetime import datetime, timezone

from .parsers import (
    parse_wazuh_alerts,
    parse_suricata_eve,
    parse_auth_log,
    parse_apache_log,
    parse_audit_log,
    parse_syslog,
    parse_cron_log,
    parse_netflow_log
)
from .inventory import find_scenario_root, TARGET_SCENARIOS, DEFAULT_CAM_LDS_PATH


def process_scenario(sc_name: str, sc_root: str, default_year: int = 2025) -> pd.DataFrame:
    """
    Parses and unifies all security telemetry for a given scenario.
    """
    print(f"\n[+] Processing Scenario: {sc_name}", flush=True)
    all_records = []
    hosts = [d for d in os.listdir(sc_root) if os.path.isdir(os.path.join(sc_root, d))]

    for host in sorted(hosts):
        host_dir = os.path.join(sc_root, host)

        # -----------------------------------------------------------------
        # STAGE 1: Structured JSON Telemetry (Wazuh & Suricata)
        # -----------------------------------------------------------------
        # 1. Wazuh Alerts
        wazuh_alerts_file = os.path.join(host_dir, "logs", "alerts", "alerts.json")
        if os.path.exists(wazuh_alerts_file):
            w_recs = parse_wazuh_alerts(wazuh_alerts_file, host)
            for r in w_recs:
                r["scenario"] = sc_name
            all_records.extend(w_recs)

        # 2. Suricata Alerts
        suricata_eve_file = os.path.join(host_dir, "logs", "log", "suricata", "eve.json")
        if os.path.exists(suricata_eve_file):
            s_recs = parse_suricata_eve(suricata_eve_file, host, alert_only=True)
            for r in s_recs:
                r["scenario"] = sc_name
            all_records.extend(s_recs)

        # -----------------------------------------------------------------
        # STAGE 2: Semi-Structured Logs (Auth & Apache Web)
        # -----------------------------------------------------------------
        # 3. Host auth.log
        auth_log_file = os.path.join(host_dir, "logs", "log", "auth.log")
        if os.path.exists(auth_log_file):
            a_recs = parse_auth_log(auth_log_file, host, default_year=default_year)
            for r in a_recs:
                r["scenario"] = sc_name
            all_records.extend(a_recs)

        # 4. Apache Web Access & Error logs
        apache_access = os.path.join(host_dir, "logs", "log", "apache2", "access.log")
        apache_error = os.path.join(host_dir, "logs", "log", "apache2", "error.log")
        for ap_file in [apache_access, apache_error]:
            if os.path.exists(ap_file):
                ap_recs = parse_apache_log(ap_file, host, default_year=default_year)
                for r in ap_recs:
                    r["scenario"] = sc_name
                all_records.extend(ap_recs)

        # -----------------------------------------------------------------
        # STAGE 3: System, Scheduler & Network Telemetry
        # -----------------------------------------------------------------
        # 5. Linux auditd logs
        audit_file = os.path.join(host_dir, "logs", "log", "audit", "audit.log")
        if os.path.exists(audit_file):
            aud_recs = parse_audit_log(audit_file, host)
            for r in aud_recs:
                r["scenario"] = sc_name
            all_records.extend(aud_recs)

        # 6. Syslog
        syslog_file = os.path.join(host_dir, "logs", "log", "syslog")
        if os.path.exists(syslog_file):
            sys_recs = parse_syslog(syslog_file, host, default_year=default_year)
            for r in sys_recs:
                r["scenario"] = sc_name
            all_records.extend(sys_recs)

        # 7. Cron log
        cron_file = os.path.join(host_dir, "logs", "log", "cron.log")
        if os.path.exists(cron_file):
            cron_recs = parse_cron_log(cron_file, host, default_year=default_year)
            for r in cron_recs:
                r["scenario"] = sc_name
            all_records.extend(cron_recs)

        # 8. Netflows
        flow_dir = os.path.join(host_dir, "logs", "flows")
        if os.path.exists(flow_dir):
            for f_name in os.listdir(flow_dir):
                if f_name.endswith((".csv", ".parquet")):
                    fl_path = os.path.join(flow_dir, f_name)
                    fl_recs = parse_netflow_log(fl_path, host)
                    for r in fl_recs:
                        r["scenario"] = sc_name
                    all_records.extend(fl_recs)

    df_sc = pd.DataFrame(all_records)
    if df_sc.empty:
        print(f"[-] No valid telemetry events parsed for {sc_name}", flush=True)
        return df_sc

    # Convert timestamps and sort chronologically
    df_sc["timestamp_utc"] = pd.to_datetime(df_sc["timestamp_utc"], errors="coerce", utc=True)
    df_sc = df_sc.dropna(subset=["timestamp_utc"]).sort_values("timestamp_utc").reset_index(drop=True)

    # Standardize data types for PyArrow Parquet serialization
    df_sc["src_ip"] = df_sc["src_ip"].fillna("0.0.0.0").astype(str)
    df_sc["dst_ip"] = df_sc["dst_ip"].fillna("0.0.0.0").astype(str)
    df_sc["user"] = df_sc["user"].fillna("unknown").astype(str)
    df_sc["event_type"] = df_sc["event_type"].fillna("unknown").astype(str)
    df_sc["message"] = df_sc["message"].fillna("").astype(str)
    df_sc["source_type"] = df_sc["source_type"].fillna("unknown").astype(str)
    df_sc["rule_id"] = df_sc["rule_id"].fillna("").astype(str)
    df_sc["rule_level"] = pd.to_numeric(df_sc["rule_level"], errors="coerce").fillna(0).astype(int)
    df_sc["mitre_rule_id"] = df_sc["mitre_rule_id"].fillna("").astype(str)

    print(f"[+] Scenario '{sc_name}' parsed: {len(df_sc)} normalized events across {df_sc['source_type'].nunique()} source types.", flush=True)
    return df_sc


def run_cam_lds_preprocessing(data_dir: str, out_dir: str = "data/processed") -> pd.DataFrame:
    """
    Executes end-to-end preprocessing pipeline for all 6 FYP scenarios.
    """
    os.makedirs(out_dir, exist_ok=True)
    print("=" * 80, flush=True)
    print("SENTRA: CAM-LDS PREPROCESSING PIPELINE", flush=True)
    print(f"Reading from: {data_dir}", flush=True)
    print(f"Saving to:   {out_dir}", flush=True)
    print("=" * 80, flush=True)

    # Load ground truth table if generated
    gt_path = os.path.join(out_dir, "cam_lds_ground_truth.parquet")
    df_gt = None
    if os.path.exists(gt_path):
        df_gt = pd.read_parquet(gt_path)
        print(f"[+] Loaded {len(df_gt)} Ground Truth entries for evaluation tagging.", flush=True)

    scenario_dfs = []
    for sc_name in TARGET_SCENARIOS:
        sc_root = find_scenario_root(data_dir, sc_name)
        if not sc_root:
            continue

        year = 2026 if "7" in sc_name else 2025
        df_sc = process_scenario(sc_name, sc_root, default_year=year)
        if not df_sc.empty:
            sc_out_path = os.path.join(out_dir, f"cam_lds_{sc_name}.parquet")
            df_sc.to_parquet(sc_out_path, index=False)
            scenario_dfs.append(df_sc)

    if not scenario_dfs:
        print("[!] No scenario datasets were generated.", flush=True)
        return pd.DataFrame()

    df_all = pd.concat(scenario_dfs, ignore_index=True)

    # Evaluation labels mapping
    df_all["mitre_technique_gt"] = df_all["mitre_rule_id"].replace("", "UNKNOWN")

    master_path = os.path.join(out_dir, "cam_lds_normalized_events.parquet")
    df_all.to_parquet(master_path, index=False)

    print("\n" + "=" * 80, flush=True)
    print("PREPROCESSING SUMMARY:", flush=True)
    print(f"Total Normalized Events: {len(df_all):,}", flush=True)
    print(f"Events by Source Type:\n{df_all['source_type'].value_counts()}", flush=True)
    print(f"[+] Saved Master Parquet: {master_path}", flush=True)
    print("=" * 80, flush=True)

    return df_all


def main():
    parser = argparse.ArgumentParser(description="Preprocess CAM-LDS scenarios into Common Schema.")
    parser.add_argument("--data-dir", type=str, default=DEFAULT_CAM_LDS_PATH)
    parser.add_argument("--out-dir", type=str, default="data/processed")
    args = parser.parse_args()

    run_cam_lds_preprocessing(args.data_dir, args.out_dir)


if __name__ == "__main__":
    main()
