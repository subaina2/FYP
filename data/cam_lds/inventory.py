"""
=============================================================================
SENTRA: CAM-LDS Dataset Inventory Scanner (Phase 1, Step 1)
=============================================================================
High-performance inventory scanner following Section 5.2 of SENTRA Plan:
  - Scans target FYP scenarios and key hosts.
  - Audits essential files (Wazuh, Suricata eve.json, auth.log, syslog,
    audit.log, apache logs, and attackmate.json).
  - Skips ignored files (collectd, configs, raw pcaps, journals).
  - Reports line counts, sizes, and UTC time ranges.
  - Generates JSON and Markdown inventory reports.
=============================================================================
"""

import os
import sys
import json
import re
import argparse
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_CAM_LDS_PATH = r"C:\Users\my computer & laptop\Downloads\CAM LDS DATASET"

TARGET_SCENARIOS = [
    "scenario_1_pwnkit_sshkey",
    "scenario_1_racecondition_pam",
    "scenario_2_rootkit",
    "scenario_3_ssh_apt",
    "scenario_3_vnc_puppet",
    "scenario_7"
]

# Essential telemetry files to inspect (per Section 5.2)
ESSENTIAL_FILENAMES = {
    "alerts.json", "alerts.log", "eve.json", "attackmate.json",
    "auth.log", "syslog", "audit.log", "access.log", "error.log"
}

ISO_TIME_RE = re.compile(r"(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?)")
SYSLOG_TIME_RE = re.compile(r"^([A-Z][a-z]{2}\s+\d+\s+\d{2}:\d{2}:\d{2})")


def extract_ts(line: str) -> str:
    m = ISO_TIME_RE.search(line)
    if m:
        return m.group(1)
    m2 = SYSLOG_TIME_RE.match(line)
    if m2:
        return m2.group(1)
    return None


def fast_inspect_file(filepath: str) -> dict:
    """Fast inspection: counts lines efficiently and samples head/tail for timestamps."""
    size_bytes = os.path.getsize(filepath)
    if size_bytes == 0:
        return {"size_kb": 0.0, "lines": 0, "start_time": None, "end_time": None}

    start_ts = None
    end_ts = None
    line_count = 0

    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            # Read first 50 lines for start timestamp
            head_lines = []
            for _ in range(50):
                line = f.readline()
                if not line:
                    break
                head_lines.append(line)
                line_count += 1

            for l in head_lines:
                ts = extract_ts(l)
                if ts:
                    start_ts = ts
                    break

            # Count the remaining lines
            for _ in f:
                line_count += 1

        # Read last chunk for end timestamp
        with open(filepath, "rb") as f:
            chunk_size = min(size_bytes, 8192)
            f.seek(size_bytes - chunk_size)
            tail_lines = f.read().decode("utf-8", errors="ignore").splitlines()
            for l in reversed(tail_lines):
                ts = extract_ts(l)
                if ts:
                    end_ts = ts
                    break

    except Exception as e:
        return {"size_kb": round(size_bytes / 1024, 2), "lines": line_count, "error": str(e)}

    return {
        "size_kb": round(size_bytes / 1024, 2),
        "lines": line_count,
        "start_time": start_ts,
        "end_time": end_ts
    }


def find_scenario_root(base_dir: str, scenario_name: str) -> str:
    direct = os.path.join(base_dir, scenario_name)
    if os.path.exists(direct):
        nested = os.path.join(direct, scenario_name)
        return nested if os.path.exists(nested) else direct

    for entry in os.listdir(base_dir):
        if entry.startswith(scenario_name) and os.path.isdir(os.path.join(base_dir, entry)):
            cand = os.path.join(base_dir, entry)
            nested = os.path.join(cand, scenario_name)
            return nested if os.path.exists(nested) else cand
    return None


def run_inventory(cam_lds_dir: str, output_dir: str = "docs") -> dict:
    print("=" * 80, flush=True)
    print("SENTRA CAM-LDS INVENTORY SCANNER (OPTIMIZED)", flush=True)
    print(f"Scanning base directory: {cam_lds_dir}", flush=True)
    print("=" * 80, flush=True)

    if not os.path.exists(cam_lds_dir):
        raise FileNotFoundError(f"CAM-LDS directory not found at: {cam_lds_dir}")

    inventory_data = {
        "scan_time_utc": datetime.now(timezone.utc).isoformat(),
        "base_directory": cam_lds_dir,
        "scenarios": {}
    }

    total_files_audited = 0
    total_lines_counted = 0

    for sc_name in TARGET_SCENARIOS:
        sc_path = find_scenario_root(cam_lds_dir, sc_name)
        if not sc_path:
            print(f"[-] Scenario '{sc_name}' not found. Skipping.", flush=True)
            continue

        print(f"\n[+] Scanning Scenario: {sc_name}", flush=True)
        inventory_data["scenarios"][sc_name] = {"path": sc_path, "hosts": {}}

        hosts = [d for d in os.listdir(sc_path) if os.path.isdir(os.path.join(sc_path, d))]

        for host in sorted(hosts):
            host_path = os.path.join(sc_path, host)
            inventory_data["scenarios"][sc_name]["hosts"][host] = {}

            for root, _, files in os.walk(host_path):
                # Skip ignored subfolders like collectd, systemd journal
                if any(ignored in root.lower() for ignored in ["collectd", "journal", "landscape", "configs"]):
                    continue

                for f in sorted(files):
                    # Check if file is one of essential telemetry logs or matches key patterns
                    is_essential = (f in ESSENTIAL_FILENAMES) or f.endswith((".json", ".log"))
                    if not is_essential:
                        continue

                    full_path = os.path.join(root, f)
                    rel_to_host = os.path.relpath(full_path, host_path)

                    info = fast_inspect_file(full_path)
                    inventory_data["scenarios"][sc_name]["hosts"][host][rel_to_host] = info

                    total_files_audited += 1
                    total_lines_counted += info.get("lines", 0)

                    t_range = f"{info.get('start_time') or 'N/A'} -> {info.get('end_time') or 'N/A'}"
                    print(f"    Host: {host:<12} | File: {rel_to_host:<32} | Lines: {info['lines']:<7} | Time: {t_range}", flush=True)

    print("\n" + "=" * 80, flush=True)
    print(f"INVENTORY SUMMARY:", flush=True)
    print(f"Total Log Files Audited: {total_files_audited}", flush=True)
    print(f"Total Lines Counted:     {total_lines_counted:,}", flush=True)
    print("=" * 80, flush=True)

    # Save to JSON
    os.makedirs(output_dir, exist_ok=True)
    json_path = os.path.join(output_dir, "cam_lds_inventory.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(inventory_data, f, indent=2)
    print(f"[+] Saved JSON inventory to: {json_path}", flush=True)

    # Generate Markdown Table Report
    md_path = os.path.join(output_dir, "cam_lds_inventory.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# SENTRA: CAM-LDS Dataset Inventory Report\n\n")
        f.write(f"- **Scan Time (UTC):** {inventory_data['scan_time_utc']}\n")
        f.write(f"- **Total Files Audited:** {total_files_audited}\n")
        f.write(f"- **Total Lines Counted:** {total_lines_counted:,}\n\n")
        f.write("| Scenario | Host | Telemetry File | Lines | Size (KB) | Time Range |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- | :--- |\n")

        for sc, sc_info in inventory_data["scenarios"].items():
            for host, host_files in sc_info["hosts"].items():
                for f_name, f_info in host_files.items():
                    t_range = f"{f_info.get('start_time') or 'N/A'} &rarr; {f_info.get('end_time') or 'N/A'}"
                    f.write(f"| `{sc}` | `{host}` | `{f_name}` | {f_info['lines']} | {f_info['size_kb']} | {t_range} |\n")

    print(f"[+] Saved Markdown report to: {md_path}", flush=True)
    return inventory_data


def main():
    parser = argparse.ArgumentParser(description="Scan and generate CAM-LDS inventory.")
    parser.add_argument(
        "--data-dir",
        type=str,
        default=DEFAULT_CAM_LDS_PATH,
        help="Path to unzipped CAM-LDS folder."
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="docs",
        help="Directory to save inventory JSON and Markdown reports."
    )
    args = parser.parse_args()

    run_inventory(args.data_dir, args.output_dir)


if __name__ == "__main__":
    main()
