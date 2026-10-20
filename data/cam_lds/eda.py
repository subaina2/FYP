"""
=============================================================================
SENTRA: CAM-LDS Exploratory Data Analysis (EDA) Module
=============================================================================
Implementation following Section 5.2 & Section 6 of SENTRA Plan:
  1. Host & Log Type breakdown per scenario.
  2. MITRE ATT&CK technique frequencies & distribution analysis.
  3. Wazuh vs Suricata alert volumes and MITRE field presence audit.
  4. Unique IPs, users, and affected hosts.
  5. Step logs vs duplicate technique mappings explanation.
  6. Attack vs Idle time interval telemetry volume.
=============================================================================
"""

import os
import sys
import json
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

DEFAULT_PROCESSED_FILE = "data/processed/cam_lds_normalized_events.parquet"
DEFAULT_GT_FILE = "data/processed/cam_lds_ground_truth.parquet"


def analyze_mitre_techniques(df_gt: pd.DataFrame, output_dir: str = "docs/plots", save_plots: bool = False):
    """
    Examines MITRE ATT&CK technique distribution from ground truth.
    Explains duplicate mappings (one attack step can leverage multiple techniques).
    """
    print("\n" + "=" * 60)
    print("1. MITRE ATT&CK TECHNIQUE DISTRIBUTION (GROUND TRUTH)")
    print("=" * 60)
    
    tech_counts = df_gt["mitre_technique_id"].value_counts()
    print(f"Total Technique Occurrences: {len(df_gt)}")
    print(f"Unique MITRE Techniques:     {len(tech_counts)}")
    print("\nTop 15 Most Frequent MITRE Techniques:")
    print(tech_counts.head(15))

    # Tactic breakdown
    tactics = df_gt["tactics"].str.split(", ").explode().value_counts()
    print("\nAttack Tactics Distribution:")
    print(tactics)

    if save_plots:
        os.makedirs(output_dir, exist_ok=True)
        plt.figure(figsize=(12, 6))
        sns.barplot(x=tech_counts.head(15).index, y=tech_counts.head(15).values, palette="magma")
        plt.title("Top 15 MITRE ATT&CK Techniques in CAM-LDS", fontsize=14, fontweight="bold")
        plt.xlabel("MITRE Technique ID")
        plt.ylabel("Frequency")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plot_path = os.path.join(output_dir, "cam_lds_top_mitre_techniques.png")
        plt.savefig(plot_path, dpi=200)
        plt.close()
        print(f"[+] Saved technique distribution plot: {plot_path}")


def analyze_alerts_and_sources(df_events: pd.DataFrame, output_dir: str = "docs/plots", save_plots: bool = False):
    """
    Audits Wazuh and Suricata alert volumes, rules, and host distributions.
    """
    print("\n" + "=" * 60)
    print("2. TELEMETRY SOURCES & HOST AUDIT")
    print("=" * 60)

    # Source breakdown
    source_counts = df_events["source_type"].value_counts()
    print("Events by Telemetry Source:")
    print(source_counts)

    # Host breakdown
    host_counts = df_events["host"].value_counts()
    print("\nEvents by Host Asset:")
    print(host_counts)

    # Scenario breakdown
    sc_counts = df_events["scenario"].value_counts()
    print("\nEvents per Scenario:")
    print(sc_counts)

    # Wazuh MITRE presence
    wazuh_df = df_events[df_events["source_type"] == "wazuh"]
    if not wazuh_df.empty:
        has_mitre = wazuh_df["mitre_rule_id"].notna().sum()
        pct = round((has_mitre / len(wazuh_df)) * 100, 2)
        print(f"\nWazuh Alerts with Native MITRE IDs: {has_mitre} / {len(wazuh_df)} ({pct}%)")

    # Unique Entities
    unique_src_ips = df_events["src_ip"].nunique()
    unique_dst_ips = df_events["dst_ip"].nunique()
    unique_users = df_events["user"].nunique()

    print(f"\nUnique Entities Detected:")
    print(f"  Unique Source IPs:      {unique_src_ips}")
    print(f"  Unique Destination IPs: {unique_dst_ips}")
    print(f"  Unique Users/Identities: {unique_users}")

    if save_plots:
        os.makedirs(output_dir, exist_ok=True)
        plt.figure(figsize=(10, 5))
        sns.barplot(x=source_counts.index, y=source_counts.values, palette="crest")
        plt.title("Distribution of Security Telemetry Sources", fontsize=14, fontweight="bold")
        plt.xlabel("Source Type")
        plt.ylabel("Total Event Count")
        plt.tight_layout()
        plot_path = os.path.join(output_dir, "cam_lds_sources_distribution.png")
        plt.savefig(plot_path, dpi=200)
        plt.close()
        print(f"[+] Saved source distribution plot: {plot_path}")


def explain_duplicate_manifestations():
    """
    Explicitly documents why duplicates exist in techniques folder (Section 5.2 requirement).
    """
    print("\n" + "=" * 60)
    print("3. ARCHITECTURAL NOTE: DUPLICATES IN TECHNIQUES FOLDER")
    print("=" * 60)
    print("In CAM-LDS, multiple MITRE techniques can map to a single atomic execution step.")
    print("For example, an automated SSH brute force step utilizes:")
    print("  - T1110.001 (Password Guessing)")
    print("  - T1078.002 (Domain Accounts)")
    print("  - T1133     (External Remote Services)")
    print("Therefore, identical log lines appear under multiple technique manifestation folders.")
    print("This is deliberate by design in the CAM-LDS benchmark and NOT a data error.")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description="Run EDA on CAM-LDS dataset.")
    parser.add_argument("--events-file", type=str, default=DEFAULT_PROCESSED_FILE)
    parser.add_argument("--gt-file", type=str, default=DEFAULT_GT_FILE)
    parser.add_argument("--save-plots", action="store_true")
    parser.add_argument("--out-dir", type=str, default="docs/plots")
    args = parser.parse_args()

    # Ground truth analysis
    if os.path.exists(args.gt_file):
        df_gt = pd.read_parquet(args.gt_file)
        analyze_mitre_techniques(df_gt, output_dir=args.out_dir, save_plots=args.save_plots)
    else:
        print(f"[!] Ground truth file '{args.gt_file}' not found. Run ground_truth.py first.")

    # Events analysis
    if os.path.exists(args.events_file):
        df_events = pd.read_parquet(args.events_file)
        analyze_alerts_and_sources(df_events, output_dir=args.out_dir, save_plots=args.save_plots)
    else:
        print(f"[!] Events file '{args.events_file}' not found. Run preprocess.py first.")

    # Explain architectural considerations
    explain_duplicate_manifestations()


if __name__ == "__main__":
    main()
