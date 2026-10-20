"""
=============================================================================
SENTRA: CAM-LDS Heterogeneous Log Parsers (Phase 1, Step 4 & 6)
=============================================================================
Parses heterogeneous system & network telemetry into SENTRA's Common Schema:
  - timestamp_utc: ISO-8601 UTC Normalized
  - host: Hostname or Virtual Asset identifier
  - src_ip: Source IPv4/IPv6
  - dst_ip: Destination IPv4/IPv6
  - user: User identity context
  - event_type: Event or Rule description
  - message: Raw log payload / signature summary
  - source_type: Origin ('wazuh', 'suricata', 'auth', 'syslog', 'audit', 'apache')
  - mitre_rule_id: Embedded MITRE technique ID from SIEM rule (if available)
=============================================================================
"""

import os
import re
import json
import pandas as pd
from datetime import datetime, timezone

# Regex for IPv4 addresses
IP_REGEX = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")

# Regex for SSH / Auth usernames
USER_REGEX = re.compile(r"(?:for user|for invalid user|user=)\s+([a-zA-Z0-9_\-\.]+)", re.IGNORECASE)

# Syslog header regex: 'Sep 17 13:08:34 <host> <daemon>[pid]: <msg>'
SYSLOG_LINE_RE = re.compile(
    r"^([A-Z][a-z]{2}\s+\d+\s+\d{2}:\d{2}:\d{2})\s+([^\s]+)\s+([^:\[]+)(?:\[\d+\])?:\s+(.*)$"
)


def parse_timestamp_utc(ts_str, default_year=2025):
    """Converts diverse timestamp strings into timezone-aware UTC datetime."""
    if not ts_str:
        return None
    try:
        # Standard ISO format with or without offset
        dt = pd.to_datetime(ts_str, utc=True)
        return dt.isoformat()
    except Exception:
        pass

    # Syslog format: e.g. 'Sep 17 13:08:34' (lacks year and timezone)
    try:
        dt = datetime.strptime(f"{default_year} {ts_str}", "%Y %b %d %H:%M:%S")
        return dt.replace(tzinfo=timezone.utc).isoformat()
    except Exception:
        return None


def parse_wazuh_alerts(file_path: str, host: str) -> list[dict]:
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
                    "rule_id": rule.get("id"),
                    "rule_level": rule.get("level", 0),
                    "mitre_rule_id": mitre_id
                })
            except Exception:
                continue

    return records


def parse_suricata_eve(file_path: str, host: str, alert_only: bool = True) -> list[dict]:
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
                    "rule_id": alert_details.get("signature_id"),
                    "rule_level": alert_details.get("severity", 3),
                    "mitre_rule_id": None
                })
            except Exception:
                continue

    return records


def parse_auth_log(file_path: str, host: str, default_year: int = 2025) -> list[dict]:
    """
    Parses Linux auth.log (SSH logins, PAM authentications, sudo commands).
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

            records.append({
                "timestamp_utc": parse_timestamp_utc(ts_raw, default_year=default_year),
                "host": log_host or host,
                "src_ip": src_ip,
                "dst_ip": "127.0.0.1",
                "user": user,
                "event_type": f"Auth: {daemon.strip()}",
                "message": msg,
                "source_type": "auth",
                "rule_id": None,
                "rule_level": 1,
                "mitre_rule_id": None
            })

    return records


def parse_syslog(file_path: str, host: str, default_year: int = 2025) -> list[dict]:
    """
    Parses Linux syslog messages.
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
                "rule_id": None,
                "rule_level": 0,
                "mitre_rule_id": None
            })

    return records
