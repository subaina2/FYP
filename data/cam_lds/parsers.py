"""
=============================================================================
SENTRA: CAM-LDS Heterogeneous Log Parsers (Phase 3: Production Pipeline)
=============================================================================
Converts heterogeneous Linux server & network security logs into SENTRA's
Standardized Common Schema:
  - timestamp_utc: ISO-8601 UTC Normalized (All clocks synchronized)
  - host: Hostname or Virtual Asset identifier
  - src_ip: Source IPv4/IPv6 (Attacker IP)
  - dst_ip: Destination IPv4/IPv6 (Target IP)
  - user: User identity context (Attacked/Compromised Account)
  - event_type: Event or Rule description
  - message: Raw log payload / signature summary
  - source_type: Origin ('wazuh', 'suricata', 'auth', 'apache', 'audit', 'syslog', 'cron', 'netflow')
  - mitre_rule_id: Embedded MITRE technique ID (if available)

Parser Execution Hierarchy (Phase 3 Sequence):
  1. Structured JSON:
     - Wazuh SIEM alerts (alerts.json)
     - Suricata NIDS telemetry (eve.json)
  2. Semi-Structured Logs:
     - Linux auth.log (SSH, sudo, PAM)
     - Apache access.log & error.log (Web exploits, SQLi, Traversal)
  3. System, Scheduler & Network Telemetry:
     - Linux auditd (audit.log)
     - System log (syslog)
     - Scheduled jobs (cron.log)
     - Network flows (netflow summaries)
=============================================================================
"""

import os
import re
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import pandas as pd

# Regex for IPv4 addresses
IP_REGEX = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")

# Regex for SSH / Auth usernames
USER_REGEX = re.compile(r"(?:for user|for invalid user|user=)\s+([a-zA-Z0-9_\-\.]+)", re.IGNORECASE)

# Syslog standard header: 'Sep 17 13:08:34 <host> <daemon>[pid]: <msg>'
SYSLOG_LINE_RE = re.compile(
    r"^([A-Z][a-z]{2}\s+\d+\s+\d{2}:\d{2}:\d{2})\s+([^\s]+)\s+([^:\[]+)(?:\[\d+\])?:\s+(.*)$"
)

# Apache Combined Log Format:
# '192.168.1.50 - frank [17/Sep/2025:13:35:10 +0000] "GET /admin HTTP/1.1" 200 2326'
APACHE_COMBINED_RE = re.compile(
    r'^(\S+)\s+\S+\s+(\S+)\s+\[([\w:/]+\s[+\-]\d{4})\]\s+"(\S+)\s+(.*?)\s+(\S+)"\s+(\d{3})\s+(\S+)'
)

# Linux auditd key-value line pattern
AUDIT_MSG_RE = re.compile(r"type=(\S+)\s+msg=audit\((\d+(?:\.\d+)?):(\d+)\):\s+(.*)")


def parse_timestamp_utc(ts_str: Optional[str], default_year: int = 2025) -> Optional[str]:
    """Converts diverse timestamp strings into timezone-aware ISO-8601 UTC datetime."""
    if not ts_str:
        return None
    ts_clean = str(ts_str).strip()

    # 1. Standard ISO format with or without offset
    try:
        dt = pd.to_datetime(ts_clean, utc=True)
        if pd.notnull(dt):
            return dt.isoformat()
    except Exception:
        pass

    # 2. Apache format: e.g. '17/Sep/2025:13:35:10 +0000'
    try:
        dt = datetime.strptime(ts_clean, "%d/%b/%Y:%H:%M:%S %z")
        return dt.astimezone(timezone.utc).isoformat()
    except Exception:
        pass

    # 3. Syslog format: e.g. 'Sep 17 13:08:34' (lacks year and timezone)
    try:
        dt = datetime.strptime(f"{default_year} {ts_clean}", "%Y %b %d %H:%M:%S")
        return dt.replace(tzinfo=timezone.utc).isoformat()
    except Exception:
        pass

    # 4. Unix Epoch timestamp (float seconds)
    try:
        epoch_val = float(ts_clean)
        dt = datetime.fromtimestamp(epoch_val, tz=timezone.utc)
        return dt.isoformat()
    except Exception:
        return None


# =============================================================================
# STAGE 1: Structured JSON Telemetry (Wazuh & Suricata)
# =============================================================================

def parse_wazuh_alerts(file_path: str, host: str) -> List[Dict[str, Any]]:
    """
    Parses Wazuh alerts.json into Common Schema records.
    Extracts MITRE ATT&CK technique IDs embedded in Wazuh detection rules.
    """
    records = []
    if not os.path.exists(file_path):
        return records

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                alert = json.loads(line)
                rule = alert.get("rule", {})
                data = alert.get("data", {})
                agent = alert.get("agent", {})

                # Extract MITRE IDs if provided by Wazuh rule metadata
                mitre_info = rule.get("mitre", {})
                mitre_id = None
                if isinstance(mitre_info, dict):
                    mitre_id = mitre_info.get("id")
                    if isinstance(mitre_id, list) and mitre_id:
                        mitre_id = mitre_id[0]

                # Extract IPs and users
                src_ip = data.get("srcip") or alert.get("srcip")
                dst_ip = data.get("dstip") or alert.get("dstip")
                user = data.get("srcuser") or data.get("dstuser") or data.get("user")

                # If missing from structured data, search full_log
                full_log = alert.get("full_log", "")
                if not src_ip and full_log:
                    ips = IP_REGEX.findall(full_log)
                    if ips:
                        src_ip = ips[0]

                records.append({
                    "timestamp_utc": parse_timestamp_utc(alert.get("timestamp")),
                    "host": agent.get("name", host),
                    "src_ip": src_ip or "0.0.0.0",
                    "dst_ip": dst_ip or "0.0.0.0",
                    "user": user or "unknown",
                    "event_type": rule.get("description", "Wazuh Alert"),
                    "message": full_log or rule.get("description", ""),
                    "source_type": "wazuh",
                    "rule_id": str(rule.get("id", "")),
                    "rule_level": int(rule.get("level", 0)),
                    "mitre_rule_id": mitre_id or ""
                })
            except Exception:
                continue

    return records


def parse_suricata_eve(file_path: str, host: str, alert_only: bool = True) -> List[Dict[str, Any]]:
    """
    Parses Suricata eve.json (NIDS events).
    By default filters for 'alert' event types to keep high-signal intrusion telemetry.
    """
    records = []
    if not os.path.exists(file_path):
        return records

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
                event_type = event.get("event_type")

                # If alert_only is set, skip noise like DNS/stats
                if alert_only and event_type != "alert":
                    continue

                alert_details = event.get("alert", {})
                signature = alert_details.get("signature", event_type)

                records.append({
                    "timestamp_utc": parse_timestamp_utc(event.get("timestamp")),
                    "host": host,
                    "src_ip": event.get("src_ip", "0.0.0.0"),
                    "dst_ip": event.get("dest_ip", "0.0.0.0"),
                    "user": "network",
                    "event_type": alert_details.get("category", "NIDS Alert"),
                    "message": signature,
                    "source_type": "suricata",
                    "rule_id": str(alert_details.get("signature_id", "")),
                    "rule_level": int(alert_details.get("severity", 3)),
                    "mitre_rule_id": ""
                })
            except Exception:
                continue

    return records


# =============================================================================
# STAGE 2: Semi-Structured Logs (Auth & Apache Web)
# =============================================================================

def parse_auth_log(file_path: str, host: str, default_year: int = 2025) -> List[Dict[str, Any]]:
    """
    Parses Linux auth.log (SSH logins, PAM authentications, sudo sessions).
    Extracts attacker IP, attacked username, and execution status.
    """
    records = []
    if not os.path.exists(file_path):
        return records

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            m = SYSLOG_LINE_RE.match(line)
            if not m:
                continue

            ts_raw, log_host, daemon, msg = m.groups()

            # Extract user
            u_match = USER_REGEX.search(msg)
            user = u_match.group(1) if u_match else "unknown"

            # Extract IP
            ip_matches = IP_REGEX.findall(msg)
            src_ip = ip_matches[0] if ip_matches else "127.0.0.1"

            # Classify event severity
            severity = 1
            if "failed" in msg.lower() or "invalid user" in msg.lower():
                severity = 3
            elif "accepted" in msg.lower():
                severity = 2

            records.append({
                "timestamp_utc": parse_timestamp_utc(ts_raw, default_year=default_year),
                "host": log_host or host,
                "src_ip": src_ip,
                "dst_ip": "127.0.0.1",
                "user": user,
                "event_type": f"Auth: {daemon.strip()}",
                "message": msg,
                "source_type": "auth",
                "rule_id": "",
                "rule_level": severity,
                "mitre_rule_id": ""
            })

    return records


def parse_apache_log(file_path: str, host: str, default_year: int = 2025) -> List[Dict[str, Any]]:
    """
    Parses Apache access.log and error.log (Web server requests, SQLi, web shells).
    """
    records = []
    if not os.path.exists(file_path):
        return records

    is_error_log = "error" in os.path.basename(file_path).lower()

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            if not is_error_log:
                m = APACHE_COMBINED_RE.match(line)
                if m:
                    client_ip, auth_user, ts_raw, method, uri, protocol, status_code, bytes_sent = m.groups()
                    user = auth_user if auth_user != "-" else "www-data"
                    
                    # Highlight suspicious web attacks
                    severity = 1
                    status_int = int(status_code)
                    if status_int >= 400:
                        severity = 2
                    if any(sqli in uri.lower() for sqli in ["select", "union", "' or 1=1", "../", "etc/passwd", "cmd="]):
                        severity = 4

                    records.append({
                        "timestamp_utc": parse_timestamp_utc(ts_raw, default_year=default_year),
                        "host": host,
                        "src_ip": client_ip,
                        "dst_ip": "127.0.0.1",
                        "user": user,
                        "event_type": f"HTTP {method} {status_code}",
                        "message": f"{method} {uri} {protocol} - Status {status_code}",
                        "source_type": "apache",
                        "rule_id": str(status_code),
                        "rule_level": severity,
                        "mitre_rule_id": ""
                    })
            else:
                # Apache error.log format: '[Wed Sep 17 13:35:10.123456 2025] [module:level] [pid] [client IP:port] msg'
                ip_matches = IP_REGEX.findall(line)
                client_ip = ip_matches[0] if ip_matches else "127.0.0.1"
                records.append({
                    "timestamp_utc": parse_timestamp_utc(line[:32], default_year=default_year),
                    "host": host,
                    "src_ip": client_ip,
                    "dst_ip": "127.0.0.1",
                    "user": "www-data",
                    "event_type": "Apache Error",
                    "message": line,
                    "source_type": "apache",
                    "rule_id": "",
                    "rule_level": 2,
                    "mitre_rule_id": ""
                })

    return records


# =============================================================================
# STAGE 3: System, Scheduler & Network Telemetry (Audit, Syslog, Cron, Netflow)
# =============================================================================

def parse_audit_log(file_path: str, host: str) -> List[Dict[str, Any]]:
    """
    Parses Linux auditd logs (/var/log/audit/audit.log).
    Extracts syscall execution, root escalations, and binary execution paths.
    """
    records = []
    if not os.path.exists(file_path):
        return records

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            m = AUDIT_MSG_RE.match(line)
            if not m:
                continue

            event_type, epoch_str, event_id, kv_payload = m.groups()
            ts_utc = parse_timestamp_utc(epoch_str)

            # Extract user from uid= or auid=
            uid_match = re.search(r"\b(?:auid|uid)=(\d+)", kv_payload)
            if uid_match:
                uid_val = uid_match.group(1)
                user = "root" if uid_val == "0" else f"uid_{uid_val}"
            else:
                user = "system"

            # Extract executable path
            exe_match = re.search(r'\bexe="([^"]+)"', kv_payload)
            comm_match = re.search(r'\bcomm="([^"]+)"', kv_payload)
            cmd_name = comm_match.group(1) if comm_match else (exe_match.group(1) if exe_match else event_type)

            # Extract IP from addr=
            addr_match = re.search(r'\baddr=([^\s]+)', kv_payload)
            src_ip = addr_match.group(1) if addr_match and addr_match.group(1) != "?" else "127.0.0.1"

            records.append({
                "timestamp_utc": ts_utc,
                "host": host,
                "src_ip": src_ip,
                "dst_ip": "127.0.0.1",
                "user": user,
                "event_type": f"Audit: {event_type} ({cmd_name})",
                "message": kv_payload[:250],
                "source_type": "audit",
                "rule_id": event_id,
                "rule_level": 1,
                "mitre_rule_id": ""
            })

    return records


def parse_syslog(file_path: str, host: str, default_year: int = 2025) -> List[Dict[str, Any]]:
    """
    Parses Linux syslog messages (/var/log/syslog).
    """
    records = []
    if not os.path.exists(file_path):
        return records

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            m = SYSLOG_LINE_RE.match(line)
            if not m:
                continue

            ts_raw, log_host, daemon, msg = m.groups()
            ip_matches = IP_REGEX.findall(msg)

            records.append({
                "timestamp_utc": parse_timestamp_utc(ts_raw, default_year=default_year),
                "host": log_host or host,
                "src_ip": ip_matches[0] if ip_matches else "127.0.0.1",
                "dst_ip": "127.0.0.1",
                "user": "system",
                "event_type": f"Syslog: {daemon.strip()}",
                "message": msg,
                "source_type": "syslog",
                "rule_id": "",
                "rule_level": 0,
                "mitre_rule_id": ""
            })

    return records


def parse_cron_log(file_path: str, host: str, default_year: int = 2025) -> List[Dict[str, Any]]:
    """
    Parses Linux cron execution logs (scheduled tasks, persistence mechanisms).
    """
    records = []
    if not os.path.exists(file_path):
        return records

    cron_re = re.compile(r"^([A-Z][a-z]{2}\s+\d+\s+\d{2}:\d{2}:\d{2})\s+([^\s]+)\s+CRON\[\d+\]:\s+\((.*?)\)\s+CMD\s+\((.*?)\)")

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            m = cron_re.match(line)
            if m:
                ts_raw, log_host, user, cmd = m.groups()
                records.append({
                    "timestamp_utc": parse_timestamp_utc(ts_raw, default_year=default_year),
                    "host": log_host or host,
                    "src_ip": "127.0.0.1",
                    "dst_ip": "127.0.0.1",
                    "user": user or "root",
                    "event_type": "Cron Execution",
                    "message": f"CMD ({cmd})",
                    "source_type": "cron",
                    "rule_id": "",
                    "rule_level": 1,
                    "mitre_rule_id": ""
                })

    return records


def parse_netflow_log(file_path: str, host: str) -> List[Dict[str, Any]]:
    """
    Parses NetFlow / tabular flow telemetry into Common Schema.
    """
    records = []
    if not os.path.exists(file_path):
        return records

    try:
        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path, nrows=5000)
        elif file_path.endswith(".parquet"):
            df = pd.read_parquet(file_path)
        else:
            return records

        for _, row in df.iterrows():
            ts = row.get("timestamp") or row.get("Timestamp") or datetime.now(timezone.utc).isoformat()
            src_ip = str(row.get("src_ip", row.get("Source IP", "0.0.0.0")))
            dst_ip = str(row.get("dst_ip", row.get("Destination IP", "0.0.0.0")))
            records.append({
                "timestamp_utc": parse_timestamp_utc(ts),
                "host": host,
                "src_ip": src_ip,
                "dst_ip": dst_ip,
                "user": "network",
                "event_type": "NetFlow Connection",
                "message": f"Flow {src_ip} -> {dst_ip}",
                "source_type": "netflow",
                "rule_id": "",
                "rule_level": 0,
                "mitre_rule_id": ""
            })
    except Exception:
        pass

    return records
