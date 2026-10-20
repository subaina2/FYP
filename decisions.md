# Architecture & Project Decisions Document: SENTRA

**Project:** SENTRA – Autonomous AI Security Analyst  
**Team Members:** Mehreen, Eesha, Subaina  
**Supervisor:** Dr. Tahir Ejaz  
**Date:** October 2026 (Semesters 7 & 8)

---

## 1. Executive Summary & Purpose

This document formally records key architectural and methodological decisions agreed upon for the SENTRA Final Year Project (FYP). These decisions govern data modeling, log ingestion adapters, machine learning objectives, alert correlation strategy, and human-in-the-loop operational constraints.

---

## 2. Core Architectural Decisions

### Decision 1: Two Distinct Datasets with Strict Separation of Concerns
* **CICIDS2017 (Cleaned Network Flows):**
  - **Purpose:** Used strictly for training, validating, and testing detection models (Isolation Forest for anomaly detection, XGBoost for attack classification, and SHAP explainability). Also powers the DoS attack demonstration and the dashboard's "Use sample dataset" flow.
  - **Constraint:** CICIDS2017 cleaned records lack reliable real-world network host topologies and timestamps for multi-stage attacks. Therefore, **correlation will NOT be performed on CICIDS2017**.
* **CAM-LDS (Heterogeneous Linux Server Logs & Network Flow Events):**
  - **Purpose:** Used for log schema normalization, multi-stage alert correlation, NetworkX graph modeling, MITRE ATT&CK technique mapping, and RAG report generation.
  - **Constraint:** CAM-LDS contains predominantly attack scenarios and lacks normal/benign baseline traffic. Therefore, **Isolation Forest will NOT be trained on CAM-LDS**, preserving model validity.

### Decision 2: Two Log Ingestion Adapters (Common Schema)
Rather than forcing incompatible datasets into one pipeline, SENTRA implements two dedicated schema adapters:
1. **Network Flow Adapter (CICIDS):** Ingests tabular flow metrics (duration, packet lengths, flag counts, byte rates).
2. **Host & SIEM Event Adapter (CAM-LDS):** Ingests heterogeneous system logs (Wazuh `alerts.json`, Suricata `eve.json`, `auth.log`, `syslog`, `auditd`, `apache`).
* **Unified Output Schema:** Both adapters normalize events to the common schema:
  - `timestamp_utc`: Normalized ISO-8601 UTC timestamp
  - `host`: Hostname / Asset identifier
  - `src_ip`: Source IPv4/IPv6
  - `dst_ip`: Destination IPv4/IPv6
  - `user`: Identity / User account context
  - `event_type`: Security event classification
  - `message`: Human-readable summary
  - `source_type`: Log origin (`wazuh`, `suricata`, `auth`, `audit`, etc.)

### Decision 3: Splitting by Scenario / Run (Never Random Row Splitting)
* **Rationale:** CAM-LDS contains multiple runs of the same attack scenarios with correlated multi-step progressions. Random row-level train/test splitting leads to severe data leakage and artificially inflated metrics.
* **Decision:** Splits must always be partitioned by **distinct scenario or run identifier** (e.g., training on Scenarios 1, 2, 3 and evaluating on held-out Scenario 7).

### Decision 4: Target Classification Classes (5 Classes)
For supervised attack classification on network flows, labels are mapped to 5 core target classes:
1. `BENIGN`
2. `BRUTE_FORCE`
3. `DOS` (consolidating DoS and DDoS variants)
4. `PORT_SCAN`
5. `WEB_ATTACK`
* **Handling Rare Classes:** Rare or transient classes (e.g., `Bot`) are set aside from primary training and reserved for zero-day / "unseen attack" anomaly detection evaluation.

### Decision 5: Dual Detection Engine Trigger Logic
An alert is raised if either of the following conditions is satisfied:
$$\text{Alert Triggered} = (\text{Isolation Forest Anomaly Score} > \theta) \lor (\text{XGBoost Prediction} \neq \text{BENIGN})$$
Top influential features for every alert are computed using SHAP values to explain the trigger rationale to the analyst.

### Decision 6: Temporal Graph-Based Alert Correlation (NetworkX)
Alerts occurring within an adjustable sliding temporal window $W \in \{1, 5, 15, 30, 60\} \text{ minutes}$ sharing common attributes (same IP, target user, or destination host) are connected in an undirected correlation graph.
* **Noise Filtering:** Pervasive infrastructure IP addresses (DNS servers, default gateways) are filtered out prior to graph construction to prevent spurious incident merging.
* **Connected Components:** Subgraphs represent multi-stage security incidents.

### Decision 7: Strict Human-in-the-Loop Constraint
SENTRA operates as an advisory AI Security Analyst. **SENTRA will never autonomously execute intrusive or disruptive mitigation actions** (e.g., blocking an IP address, terminating accounts, shutting down services). All proposed actions require explicit Analyst approval or rejection recorded in an immutable audit log.

---

## 3. Citations & References

1. **CICIDS2017 Dataset:**  
   Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). *Toward generating a new intrusion detection dataset and intrusion traffic characterization*. In Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP).
2. **CAM-LDS Dataset & Paper:**  
   Landauer, M., Hotwagner, M., Boenke, A., Skopik, F., & Wurzenberger, M. (2026). *CAM-LDS: A comprehensive cybersecurity dataset for multi-stage attack detection and evaluation*. International Journal of Information Security, 25(5), DOI: `10.1007/s10207-026-01318-x`.
3. **CAM-LDS Data Repository:**  
   Zenodo, DOI: `10.5281/zenodo.18861762`, Version v2, License CC BY 4.0.
