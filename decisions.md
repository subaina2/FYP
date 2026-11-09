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

### Decision 4: Target Classification Classes (5 Classes) & Zero-Day Bot Isolation
For supervised attack classification on network flows, labels are mapped to 5 core target classes:
1. `BENIGN`
2. `BRUTE_FORCE`
3. `DOS` (consolidating DoS and DDoS variants)
4. `PORT_SCAN`
5. `WEB_ATTACK`

* **Handling Rare & Unseen Classes (The 'Bot' Attack Isolation Strategy):**
  - **Action:** All 1,948 records of the `Bots` attack category in CICIDS2017 are deliberately excluded from supervised XGBoost training and isolated into `data/processed/cicids_unseen_attacks.parquet`.
  - **Scientific & Research Rationale:** In real-world enterprise defense, the primary challenge is detecting **novel / zero-day attacks** that have never been seen during model training. If a model is trained on every known attack in a benchmark dataset, it is methodologically impossible to prove its zero-day detection efficacy. Holding out the entire `Bots` family creates an untainted, realistic zero-day benchmark.
  - **Defense Mechanism (How Bots Are Caught in Future/Production):**
    - Even though supervised XGBoost only knows the 5 defined classes, the **Dual Detection Engine** ensures botnet traffic is never ignored.
    - When bot traffic arrives, it exhibits non-human, machine-driven flow properties (e.g., periodic C2 beaconing, distinct inter-arrival times `Flow IAT Mean`, and anomalous packet lengths).
    - **Isolation Forest** (which is trained strictly on clean `BENIGN` baselines) detects these statistical deviations and raises a high-priority alert:
      $$\text{Alert Triggered} = (\text{Isolation Forest Anomaly Score} > \theta)$$
    - The alert is labeled as a **"Novel Anomaly / Potential Zero-Day"**, accompanied by SHAP explainability highlighting the exact flow timing anomalies, and correlated in the incident graph.
  - **FYP Defense Justification:** This deliberate isolation serves as verifiable academic proof that SENTRA is not a mere static signature classifier, but an adaptive analyst capable of flagging novel, unmodeled cyber threats.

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

### Decision 8: Full-Stack Tech Stack Architecture (React Frontend & FastAPI Backend)
* **Frontend Tech Stack: React (Vite)**
  - **Folder:** `frontend/`
  - **Aasan Lafzon Mein (Easy Words):** Yeh SOC Analyst ke liye visual dashboard hai. Isme analyst ko real-time network alerts, attack timeline, interactive incident graph (NetworkX visualization), aur RAG incident summary dikhayi degi jahan se analyst mitigation actions ko "Approve" ya "Reject" kar sakega.
  - **UI/UX Design Fidelity (Reflected from System Prototype Designs):**
    1. **Landing / Home Page (Dark Cyber Theme):**
       - Header: Logo (`sentra`), Navigation links (`Attack chain`, `How it works`, `Security`), buttons (`Log in`, `Start free ->`).
       - Hero: *"Turn network noise into defensible decisions"* with CTA buttons (`Explore demo dashboard ->`, `See how it works +`) and social proof badge (*"Built for analysts, not algorithms"*).
       - Attack Chain Showcase: *"See the story, not the alerts"* card detailing `INC-2026-041` through 4 horizontal stages (`Recon`, `Access`, `Exploit`, `Exfil`) with 13-minute sequence insight.
       - Architecture Walkthrough: *"Six steps. One complete picture"* (Ingest, Detect, Classify, Correlate, Explain, Decide).
       - Human Governance Callout: *"Your judgment stays in control."*
    2. **Authentication Flow (Login & Signup Modal):**
       - Unified auth modal allowing analysts to toggle between signing in and creating an analyst account.
    3. **Post-Login SOC Console (4 Workspace Panels):**
       - **Dark Navy Sidebar (`#090d16`):** Sentra logo, section header `WORKSPACE`, and 4 main panels:
         1. `Dashboard` (Grid icon)
         2. `Upload logs` (Upload tray icon)
         3. `Incidents` (Triangle alert icon)
         4. `Approvals & audit` (Shield checkmark icon)
         - Bottom: User profile pill (`Alex Morgan - Security analyst`) with quick Logout action.
       - **Top Navbar:** Breadcrumb (`Sentra > [Active Page]`), Systems operational status indicator (green badge), theme toggle, and analyst avatar initials.
       - **Workspace Views:**
         - **Dashboard View (Light Theme):** Metric cards (`Events ingested`, `Anomalies flagged`, `Open incidents`, `Awaiting approval`), horizontal attack category progress bars, and circular security posture gauge (with 0 / clean empty state).
         - **Upload Logs View:** Card with inner dashed dropzone (`Drop your CSV file here`, `Choose CSV`, and `Use sample dataset` link).
         - **Approvals & Audit View:** Governance banner (*"Human-in-the-loop by design"*) with decision log table (`TIME`, `INCIDENT`, `RECOMMENDED ACTION`, `DECISION`, `ANALYST`) and `Export log` action.
         - **Incidents View:** NetworkX attack graph canvas with sliding window telemetry correlation.
    4. **Strict "Zero Fake/Demo Data" Rule:**
       - As per project specifications, all operational metrics, charts, and table rows default to clean empty states (`0` counts, awaiting telemetry) until real data is uploaded and processed.

* **Backend Tech Stack: FastAPI (Python)**
  - **Folders:** `src/api/` (Modular Core) aur `backend/` (App Entrypoint)
  - **Aasan Lafzon Mein (Easy Words):** FastAPI hamara high-performance Python server hai. Iska kaam AI models (XGBoost, Isolation Forest) ko serve karna, CAM-LDS correlation graph banana, RAG reports generate karna, aur React frontend ko clean REST API endpoints (`/api/detection`, `/api/incidents`, `/api/reports`, `/api/actions`) provide karna hai.
  - **Why FastAPI?** Chunkay hamari saari ML libraries (PyTorch, scikit-learn, XGBoost, NetworkX, SHAP) Python mein hain, FastAPI asynchronous high speed provide karta hai aur automatic interactive documentation (`/docs` Swagger UI) banata hai.
  - **CORS Setup:** Frontend (`http://localhost:5173`) aur backend ke darmian cross-origin requests ko enable karne ke liye CORS middleware configured hai.

### Decision 9: Phase 2 Dual Detection Models Implementation & Empirical Results
* **1. Baseline Model Comparison (Random Forest Baseline):**
  - **Implementation (`src/detection/train_rf_baseline.py`):** Model training shuru karne se pehle standard Random Forest baseline model train kiya gaya taake benchmark accuracy ka pata chal sake.
  - **Results:** Random Forest ne 99.79% overall accuracy aur 0.9675 Macro F1-score diya, lekin minority class (`WEB_ATTACK`) ka recall sirf **77.26%** tha. Is muqablay se prove hua ke XGBoost ka cost-sensitive approach minority attacks ke liye far superior hai.
  - **Artifacts:** `models/rf_baseline.joblib` aur `models/rf_baseline_meta.json`.

* **2. Isolation Forest (Unsupervised Zero-Day Anomaly Detector):**
  - **Implementation (`src/detection/train_isolation_forest.py`):** Model ko kisi attack ke baghair, sirf 100% clean `BENIGN` network flows par train kiya gaya.
  - **Threshold Calibration on Validation Data:** Anomaly cutoff threshold validation dataset (`cicids_val.parquet`) se optimize karke $\theta^* = 0.044595$ chuna gaya.
  - **Zero-Day Benchmark Proof:** Jab model ko held-out `cicids_unseen_attacks.parquet` (1,948 samples of `Bot` attacks jo training mein kabhi nahi dikhaye gaye thay) par test kiya gaya, toh model ne **100.00% (1,948 / 1,948)** attacks ko novel anomaly ke tor par flag kiya!
  - **Artifacts:** `models/isolation_forest.joblib` aur `models/isolation_forest_meta.json`.

* **3. 5-Class XGBoost Classifier (Cost-Sensitive Intrusion Classifier):**
  - **Implementation (`src/detection/train_xgboost.py`):** Multi-class classifier jisme extreme class imbalance (83% Benign vs 0.09% Web Attack) ko resolve karne ke liye `sample_weight='balanced'` diya gaya (Web Attack ko 235x aur Brute Force ko 55x heavy penalty di gayi).
  - **Empirical Test Set Results (377,797 Samples):**
    - **Overall Accuracy:** `99.92%`
    - **Macro F1-Score:** `0.9896` (Equal importance to all 5 classes)
    - **Weighted F1-Score:** `0.9992`
    - **Per-Class Breakdown:**
      - `BENIGN`: Precision 99.99%, Recall 99.91%, F1 0.9995
      - `BRUTE_FORCE`: Precision 99.71%, Recall **100.00%**, F1 0.9985
      - `DOS`: Precision 99.78%, Recall 99.95%, F1 0.9987
      - `PORT_SCAN`: Precision 98.96%, Recall 99.93%, F1 0.9944
      - `WEB_ATTACK`: Precision 91.71%, Recall **100.00%**, F1 **0.9568** (Recall 77% RF baseline se barh kar 100% ho gaya!).
  - **Artifacts:** `models/xgboost_5class.joblib`, `models/xgboost_meta.json`, aur `docs/plots/xgboost_confusion_matrix.png`.

* **4. Dual Detection Engine Integration (`src/detection/dual_engine.py`):**
  - Dono models ko integrate karke unified engine banaya gaya:
    $$\text{Alert Triggered} = (\text{Isolation Forest Score} < \theta^*) \lor (\text{XGBoost Prediction} \neq \text{"BENIGN"})$$
  - Model versioning catalog `models/model_version.json` (Pipeline Version `1.0.0`) ke sath release kiya gaya.

* **5. Feature Attribution Engine (`src/detection/explainability.py`):**
  - Tree-based feature importance engine jo har trigger hone walay alert ke top influential network features (jaise `Min Packet Length`, `Bwd Packet Length Std`, `Flow Duration`, `PSH Flag Count`) extract karta hai taake analyst ko pata chal sake ke AI ne yeh alert kyun diya.

### Decision 10: Phase 3 CAM-LDS Heterogeneous Log Parsers & Alerts Pipeline (Tarteeb-waar)
* **Maqsad (Purpose):** CAM-LDS ke 583 raw log files aur 3.8 million messy lines ko filter karke standardized security alerts mein tabdeel karna, taake Phase 5 mein NetworkX multi-stage attack incident graph banaya ja sake.
* **Tarteeb-waar Parser Hierarchy (`data/cam_lds/parsers.py`):**
  1. **Stage 1 (Structured JSON):**
     - `parse_wazuh_alerts`: Wazuh `alerts.json` se alert rule name, severity, aur embedded **MITRE ATT&CK IDs** (jaise `T1110`, `T1059`) extract karta hai.
     - `parse_suricata_eve`: Suricata `eve.json` se NIDS packet signatures aur network alerts filter karta hai.
  2. **Stage 2 (Semi-Structured Logs):**
     - `parse_auth_log`: Linux `auth.log` se SSH login attempts (failed passwords, invalid users, attacker IP, compromised account).
     - `parse_apache_log`: Apache `access.log` aur `error.log` se HTTP requests, web exploits (SQL Injection, Directory Traversal, Web Shells) extract karta hai.
  3. **Stage 3 (System, Scheduler & Network Telemetry):**
     - `parse_audit_log`: Linux auditd logs se low-level kernel syscalls, privilege escalation (`sudo`), aur binary executions extract karta hai.
     - `parse_syslog`: System services aur daemon status messages.
     - `parse_cron_log`: Periodic cron executions aur persistence mechanisms.
     - `parse_netflow_log`: Connection summaries aur data transfer volumes.
* **Extraction & Synchronization Rules:**
  - **Har event se:** `src_ip` (Attacker IP), `dst_ip` (Target IP), `user` (Compromised / Attacked account), aur `host` (Machine name).
  - **Time Synchronization:** Tamam alag alag timestamp formats (syslog bina saal ke, Apache timezone offsets, Unix epoch floats) ko single **ISO-8601 UTC** standard par normalize kiya gaya hai taake multi-stage attack timeline bilkul accurate ho.

### Decision 11: Production CSV Ingestion & Preprocessing Architecture (Frontend + Backend)
* **Frontend Validation (`frontend/src/pages/UploadLogsPage.jsx`):**
  - Drag-and-Drop + File Input.
  - Client-side File Format Check: Sirf `.csv` allow hai; non-CSV files foran polite error message se reject hoti hain.
  - Client-side File Size Check: Max 50 MB limit enforce ki gayi hai.
  - One-Click *"Use sample dataset"* support jo validated 30,000 flows seedha load karta hai.
  - Real-time animated spinner aur feedback alerts.
* **Backend Preprocessing & Validation Module (`src/ingestion/flow_adapter.py`):**
  - `FlowIngestionAdapter`:
    - Header Whitespace Stripping: Column names se leading/trailing spaces saaf karta hai.
    - Schema Validation: Verify karta hai ke 52 required network flow features maujood hain. Agar non-flow CSV upload ho (e.g. name, age, city), toh HTTP 400 Bad Request error deta hai.
    - Numeric Sanitization: `inf`, `-inf`, aur `NaN` values ko clean karta hai.
    - Standardized Scaling: Pre-fitted `models/cicids_scaler.joblib` se transform karta hai.
    - Batch Dual Engine Inference: 30,000 flows ko sirf **1.8 seconds** mein XGBoost aur Isolation Forest se pass karta hai.
* **Live Dashboard Integration (`frontend/src/pages/DashboardPage.jsx` & `App.jsx`):**
  - Backend summary seedha Dashboard ko live update karta hai:
    - *Events Ingested KPI:* e.g. `24,892` ya `30,000` flows.
    - *Anomalies Flagged KPI:* e.g. `774` anomalies (`2.58% of events`).
    - *Open Incidents & Awaiting Approval:* Live dynamic counts.
    - *Attacks by Category:* Live progress bars with dynamic widths (Brute force, Port scan, Web attack, DoS, Botnet).
    - *Security Posture Gauge:* Dynamic circular SVG gauge (e.g. `72 / 100` "Needs attention" ya `85 / 100` "Good standing").
  - Default clean empty states (`0`) jab tak data upload na ho.

### Decision 12: Controlled Ingestion UX, Dark Theme & Dataset Reset Architecture
* **1. Controlled Navigation & Success Confirmation Card (`UploadLogsPage.jsx`):**
  - User ko file upload ya sample select karne ke baad automatically Dashboard par nahi bheja jata.
  - Page par hi success card show hota hai:  
    *"Your CSV file has been uploaded successfully! You can now go to the Dashboard to view your analytics, summary, and security report."*
  - Neeche **"Go to Dashboard ->"** button diya gaya hai jis par click karne se hi user Dashboard par jata hai, sath mein *"Upload another file"* ka quick action bhi maujood hai.
* **2. Full Consistent Dark Theme (`ThemeContext.jsx`):**
  - Cyber dark mode (`#080c16` background, `#0d1527` cards, `#1e293b` borders, pure white `#f8fafc` text) tamamm pages (Upload Logs, Dashboard, Incidents, Approvals, TopHeader) par seamlessly enforce kiya gaya hai.
  - TopHeader par Moon/Sun toggle button se user dynamically Dark aur Light modes ke darmian switch kar sakta hai (preference `localStorage` mein persist hoti hai).
* **3. Dataset Removal & Reset Feature:**
  - Dashboard par active dataset hone ki soorat mein **"Remove dataset"** (`IconTrash`) button diya gaya hai.
  - Clicking this triggers `POST /api/detection/reset`, clears backend cached state, aur Dashboard ko clean zero state (`0`) par reset karta hai taake analyst naya file upload karke nayi analytics dekh sake.

---

## 3. Citations & References

1. **CICIDS2017 Dataset:**  
   Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). *Toward generating a new intrusion detection dataset and intrusion traffic characterization*. In Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP).
2. **CAM-LDS Dataset & Paper:**  
   Landauer, M., Hotwagner, M., Boenke, A., Skopik, F., & Wurzenberger, M. (2026). *CAM-LDS: A comprehensive cybersecurity dataset for multi-stage attack detection and evaluation*. International Journal of Information Security, 25(5), DOI: `10.1007/s10207-026-01318-x`.
3. **CAM-LDS Data Repository:**  
   Zenodo, DOI: `10.5281/zenodo.18861762`, Version v2, License CC BY 4.0.
