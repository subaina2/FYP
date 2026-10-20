"""
=============================================================================
SENTRA: CAM-LDS Ground Truth Generator (Phase 1, Step 2 & 3)
=============================================================================
Implementation following Section 5.2 of SENTRA Implementation Plan:
  - Reads labels.json and attackmate.json ground truth files.
  - Normalizes attack steps, executed commands, start/end timestamps (UTC).
  - Maps each event to MITRE ATT&CK technique IDs, names, and tactics.
  - Outputs a structured Ground Truth Table in Parquet and CSV formats.
=============================================================================
"""

import os
import sys
import json
import argparse
import pandas as pd
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_CAM_LDS_PATH = r"C:\Users\my computer & laptop\Downloads\CAM LDS DATASET"


def load_labels_json(labels_path: str) -> pd.DataFrame:
    """
    Parses labels.json to extract MITRE ATT&CK annotations and command metadata.
    """
    print(f"[+] Loading labels.json from: {labels_path}", flush=True)
    with open(labels_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = []
    for item_key, item_val in data.items():
        scenario_variant = item_val.get("scenario_variant", "")
        event_id = item_val.get("event_id", "")
        cmd = item_val.get("cmd", "")
        
        attackmate_info = item_val.get("attackmate", {})
        start_dt = attackmate_info.get("start-datetime") if attackmate_info else None
        
        metadata = item_val.get("metadata", {})
        # An event can map to multiple MITRE techniques
        if metadata:
            for tech_id, tech_details in metadata.items():
                records.append({
                    "label_key": item_key,
                    "scenario_variant": scenario_variant,
                    "event_id": str(event_id),
                    "start_datetime_utc": start_dt,
                    "mitre_technique_id": tech_id,
                    "technique_name": tech_details.get("technique_name", ""),
                    "tactics": ", ".join(tech_details.get("tactics", [])),
                    "command": cmd
                })
        else:
            records.append({
                "label_key": item_key,
                "scenario_variant": scenario_variant,
                "event_id": str(event_id),
                "start_datetime_utc": start_dt,
                "mitre_technique_id": "UNKNOWN",
                "technique_name": "Unannotated",
                "tactics": "none",
                "command": cmd
            })

    df_labels = pd.DataFrame(records)
    print(f"[+] Extracted {len(df_labels)} technique mapping entries from labels.json", flush=True)
    return df_labels


def load_scenario_attackmate(attackmate_path: str, scenario_name: str) -> pd.DataFrame:
    """
    Parses attackmate.json (JSONL format) from attacker host logs.
    Contains ground truth commands executed by the automated attack orchestrator.
    """
    if not os.path.exists(attackmate_path):
        return pd.DataFrame()

    records = []
    with open(attackmate_path, "r", encoding="utf-8", errors="ignore") as f:
        step_idx = 0
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                step_idx += 1
                records.append({
                    "scenario": scenario_name,
                    "step_id": step_idx,
                    "start_datetime_utc": entry.get("start-datetime"),
                    "cmd": entry.get("cmd"),
                    "cmd_type": entry.get("type", "shell")
                })
            except Exception:
                continue

    return pd.DataFrame(records)


def build_unified_ground_truth(cam_lds_dir: str, output_dir: str = "data/processed") -> pd.DataFrame:
    """
    Combines labels.json and attackmate logs across all 6 target scenarios into one master ground truth table.
    """
    os.makedirs(output_dir, exist_ok=True)
    labels_file = os.path.join(cam_lds_dir, "labels.json")
    if not os.path.exists(labels_file):
        raise FileNotFoundError(f"labels.json not found in {cam_lds_dir}")

    df_labels = load_labels_json(labels_file)

    # Clean and standardize datetime column
    df_labels["start_datetime_utc"] = pd.to_datetime(df_labels["start_datetime_utc"], errors="coerce", utc=True)
    df_labels = df_labels.sort_values(by=["scenario_variant", "start_datetime_utc"]).reset_index(drop=True)

    # Save to Parquet and CSV
    parquet_path = os.path.join(output_dir, "cam_lds_ground_truth.parquet")
    csv_path = os.path.join(output_dir, "cam_lds_ground_truth.csv")

    df_labels.to_parquet(parquet_path, index=False)
    df_labels.to_csv(csv_path, index=False)

    print("\n--- GROUND TRUTH SUMMARY ---", flush=True)
    print(f"Total Technique Mappings: {len(df_labels)}", flush=True)
    print(f"Unique MITRE Techniques:  {df_labels['mitre_technique_id'].nunique()}", flush=True)
    print(f"Top MITRE Techniques:\n{df_labels['mitre_technique_id'].value_counts().head(10)}", flush=True)
    print(f"\n[+] Saved Ground Truth Parquet: {parquet_path}", flush=True)
    print(f"[+] Saved Ground Truth CSV:     {csv_path}", flush=True)

    return df_labels


def main():
    parser = argparse.ArgumentParser(description="Generate unified CAM-LDS ground truth table.")
    parser.add_argument("--data-dir", type=str, default=DEFAULT_CAM_LDS_PATH)
    parser.add_argument("--out-dir", type=str, default="data/processed")
    args = parser.parse_args()

    build_unified_ground_truth(args.data_dir, args.out_dir)


if __name__ == "__main__":
    main()
