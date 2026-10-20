# SENTRA: Autonomous AI Security Analyst

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![MITRE ATT&CK](https://img.shields.io/badge/MITRE-ATT%26CK%20v14-red.svg)](https://attack.mitre.org/)

**SENTRA** is an end-to-end AI-powered Security Analyst designed to ingest heterogeneous enterprise and cloud security telemetry, detect novel and signature anomalies, correlate disparate alerts into contextual multi-stage attack incidents, attribute techniques to the MITRE ATT&CK framework, and generate grounded, verifiable incident reports.

---

## 👥 FYP Project Team & Supervision

- **Project:** SENTRA (Semester 7 & 8 Final Year Project)
- **Team Members:** Mehreen, Eesha, Subaina
- **Academic Supervisor:** Dr. Tahir Ejaz
- **Date:** October 2026

---

## 🚀 Key System Capabilities

1. **Common Schema Ingestion:** Unifies disparate logs (Wazuh SIEM alerts, Suricata NIDS flows, Linux `auth.log`, `syslog`, `auditd`, and Apache access logs) into a standardized schema.
2. **Dual Detection Engine:**
   - **Isolation Forest:** Trained strictly on clean benign traffic to capture novel and zero-day anomalies.
   - **5-Class XGBoost:** Classifies network intrusions into `BENIGN`, `BRUTE_FORCE`, `DOS`, `PORT_SCAN`, and `WEB_ATTACK`.
   - **SHAP Explainability:** Pinpoints top contributing flow features for every generated alert.
3. **Temporal Graph Correlation (NetworkX):** Correlates alerts across sliding windows ($W \in \{1, 5, 15, 30, 60\}\text{ min}$) by shared host, user identity, or IP address, while ignoring noise/gateway infrastructure.
4. **MITRE ATT&CK Attribution:** Maps incident events to standardized MITRE ATT&CK techniques and tactical stages.
5. **Evidence-Grounded RAG Reporting:** Generates human-readable incident summaries citing exact telemetry IDs, coupled with an automated entity hallucination verifier.
6. **Human-in-the-Loop Governance:** SENTRA acts strictly as an advisory analyst. Intrusive mitigation decisions (e.g. account lockout, IP blocking) require explicit analyst approval.

---

## 📊 Dual Dataset Strategy

| Dataset | Nature & Telemetry | Role in SENTRA | Why Not Used For Other Tasks? |
| :--- | :--- | :--- | :--- |
| **CICIDS2017 (Cleaned)** | Tabular network connection flows with labels | Train & evaluate Isolation Forest, XGBoost, and SHAP. Powers the DoS demo and dashboard sample dataset. | Cleaned flows lack real network topology and multi-stage attack chains; **correlation is NOT done on CICIDS**. |
| **CAM-LDS** | Real Linux server telemetry, Wazuh alerts, Suricata `eve.json`, netflows, attack orchestrator logs (6 Scenarios) | Heterogeneous log parsing, multi-stage alert correlation, ATT&CK mapping, and RAG evidence. | CAM-LDS contains predominantly attack traffic; **Isolation Forest is NOT trained on CAM-LDS** to prevent contaminated normal baselines. |

---

## 📁 Repository Structure

```
sentra/
├── .gitignore                          # Clean git ignore for datasets & models
├── README.md                           # Comprehensive project documentation
├── decisions.md                        # Architecture decisions for supervisor review
├── requirements.txt                    # Python dependencies
├── docker-compose.yml                  # PostgreSQL database service
├── data/
│   ├── cicids/
│   │   ├── __init__.py
│   │   ├── eda.py                      # Data integrity & feature distribution checks
│   │   └── preprocess.py               # 5-class mapping, deduplication & 70/15/15 split
│   └── cam_lds/
│       ├── __init__.py
│       ├── inventory.py                # Telemetry auditor across all 6 scenarios & hosts
│       ├── ground_truth.py             # MITRE ground truth table from labels.json & attackmate
│       ├── parsers.py                  # Common schema parsers (Wazuh, Suricata, Syslog, Auth)
│       ├── preprocess.py               # Normalizes all scenarios to Parquet datasets
│       └── eda.py                      # MITRE distributions, alert audits & duplicate logic
├── src/                                # Core future phase modules
│   ├── detection/                      # Phase 2: Isolation Forest & XGBoost engine
│   ├── correlation/                    # Phase 5: NetworkX temporal graph correlation
│   ├── reporting/                      # Phase 6: RAG evidence & hallucination verifier
│   └── api/                            # Phase 4 & 7: FastAPI endpoints
├── scripts/
│   ├── run_cicids_pipeline.py          # Turnkey CLI runner for CICIDS2017
│   └── run_camlds_pipeline.py          # Turnkey CLI runner for CAM-LDS
└── docs/
    ├── cam_lds_inventory.md            # Detailed file & line counts per scenario/host
    ├── cam_lds_inventory.json          # Machine-readable inventory metadata
    └── plots/                          # Generated high-resolution EDA figures
```

---

## ⚙️ Installation & Quickstart

### 1. Clone & Set Up Virtual Environment

```bash
git clone https://github.com/<your-username>/sentra.git
cd sentra

python -m venv venv
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Run the Turnkey CAM-LDS Pipeline
Audits 583+ log files, extracts 1,320+ ground truth technique annotations, normalizes heterogeneous telemetry to Parquet, and generates publication-ready EDA plots:

```bash
python scripts/run_camlds_pipeline.py
```

### 3. Run the CICIDS2017 Pipeline
Performs the core data integrity checks (shape, missing cells, duplicates, infinite values), maps to the 5 target classes, and produces 70/15/15 stratified train/val/test splits and fitted standard scalers:

```bash
python scripts/run_cicids_pipeline.py --file path/to/cicids2017_cleaned.csv
```

---

## 📈 Summary of EDA Findings

### CAM-LDS Dataset (6 Scenarios Audited)
- **Scenarios Evaluated:**
  1. `scenario_1_pwnkit_sshkey` (Privilege Escalation via PwnKit)
  2. `scenario_1_racecondition_pam` (Privilege Escalation via PAM race condition)
  3. `scenario_2_rootkit` (Kernel rootkit deployment)
  4. `scenario_3_ssh_apt` (Hydra brute force & malicious APT repository injection)
  5. `scenario_3_vnc_puppet` (Puppet server compromise & VNC session hijacking)
  6. `scenario_7` (Multi-stage external exploit)
- **Total Files Audited:** 583 log files across 7 virtual host roles (`attacker`, `inetfw`, `wazuh`, `corpdns`, `linuxshare`, `reposerver`, `videoserver`).
- **Telemetry Volume:** 3,820,860 raw lines audited.
- **Ground Truth MITRE Coverage:** 1,321 technique occurrences across **97 unique MITRE techniques** spanning Discovery, Execution, Persistence, Defense Evasion, and Command & Control.
- **SIEM & NIDS Signals:** 100% of Wazuh alerts carry native MITRE rule attributes, and Suricata `eve.json` successfully captures network flow indicators.

---

## 📅 Roadmap (Semester 7 & 8 Implementation Plan)

- [x] **Phase 1 (S7 W1-3):** Data collection, preprocessing, and EDA for both CICIDS2017 & CAM-LDS.
- [ ] **Phase 2 (S7 W3-6):** Isolation Forest, 5-Class XGBoost, and SHAP explainability.
- [ ] **Phase 3 (S7 W4-8):** Production log parsers & real-time normalization adapters.
- [ ] **Phase 4 (S7 W6-8):** FastAPI backend, PostgreSQL database, and FYP-I live demo.
- [ ] **Phase 5 (S8 W1-5):** Alert correlation, NetworkX incident attack graph, and ATT&CK mapper.
- [ ] **Phase 6 (S8 W5-9):** Evidence-grounded RAG report generation and hallucination verifier.
- [ ] **Phase 7 (S8 W7-11):** Interactive Analyst Dashboard (timeline, graph view, approval audit).
- [ ] **Phase 8 (S8 W10-16):** Evaluation experiments, user study (manual vs SENTRA), Docker, and final defense.

---

## 📚 Citations & References

1. **CICIDS2017:** Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). *Toward generating a new intrusion detection dataset and intrusion traffic characterization*. ICISSP.
2. **CAM-LDS:** Landauer, M., Hotwagner, M., Boenke, A., Skopik, F., & Wurzenberger, M. (2026). *CAM-LDS: A comprehensive cybersecurity dataset for multi-stage attack detection and evaluation*. International Journal of Information Security, 25(5), DOI: 10.1007/s10207-026-01318-x.
3. **CAM-LDS Repository:** Zenodo, DOI: 10.5281/zenodo.18861762, Version v2, License CC BY 4.0.
