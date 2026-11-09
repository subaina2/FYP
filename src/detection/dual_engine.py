"""
=============================================================================
SENTRA: Dual Detection Engine (Phase 2, Step 4 & Integration)
=============================================================================
Integrates:
  1. Isolation Forest (Unsupervised Anomaly Detector calibrated on Val data)
  2. 5-Class Cost-Sensitive XGBoost Classifier
  3. Feature Attribution Engine

Formula (Decision 5):
    Alert = (Isolation_Forest_Score < Theta) OR (XGBoost_Class != "BENIGN")
=============================================================================
"""

import os
import sys
import json
import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.detection.explainability import FeatureExplainer

TARGET_CLASSES = ["BENIGN", "BRUTE_FORCE", "DOS", "PORT_SCAN", "WEB_ATTACK"]


class DualDetectionEngine:
    def __init__(
        self,
        xgb_path: str = "models/xgboost_5class.joblib",
        iso_path: str = "models/isolation_forest.joblib",
        iso_meta_path: str = "models/isolation_forest_meta.json",
        xgb_meta_path: str = "models/xgboost_meta.json"
    ):
        print("[+] Loading SENTRA Dual Detection Engine...")
        self.xgb_model = joblib.load(xgb_path)
        self.iso_model = joblib.load(iso_path)
        self.feature_names = self.xgb_model.feature_names_in_

        # Load calibrated validation threshold
        with open(iso_meta_path, "r", encoding="utf-8") as f:
            iso_meta = json.load(f)
        self.theta = float(iso_meta.get("anomaly_threshold_theta", 0.044595))

        with open(xgb_meta_path, "r", encoding="utf-8") as f:
            self.xgb_meta = json.load(f)

        self.explainer = FeatureExplainer(xgb_path)
        print(f"[✓] Dual Engine initialized with Anomaly Threshold (theta): {self.theta:.6f}")

    def evaluate_flow(self, flow_data: pd.Series | pd.DataFrame | dict) -> dict:
        """
        Evaluates a flow through both models and triggers alert if either fires.
        """
        if isinstance(flow_data, dict):
            row_df = pd.DataFrame([{f: float(flow_data.get(f, 0.0)) for f in self.feature_names}])
        elif isinstance(flow_data, pd.Series):
            row_df = flow_data[self.feature_names].to_frame().T.astype(float)
        else:
            row_df = flow_data[self.feature_names].astype(float)

        # 1. Isolation Forest Evaluation
        iso_score = float(self.iso_model.decision_function(row_df)[0])
        is_novel_anomaly = iso_score < self.theta

        # 2. XGBoost Evaluation
        probs = self.xgb_model.predict_proba(row_df)[0]
        pred_idx = int(np.argmax(probs))
        xgb_class = TARGET_CLASSES[pred_idx]
        xgb_conf = float(probs[pred_idx])
        is_signature_attack = xgb_class != "BENIGN"

        # 3. Dual Detection Logic (Step 4)
        alert_triggered = is_novel_anomaly or is_signature_attack

        # Determine Primary Alert Reason
        if is_signature_attack and is_novel_anomaly:
            alert_reason = f"Combined Alert: Signature Match ({xgb_class}) + Statistical Anomaly"
            severity = "CRITICAL"
        elif is_signature_attack:
            alert_reason = f"Signature Intrusion Detected ({xgb_class})"
            severity = "HIGH"
        elif is_novel_anomaly:
            alert_reason = "Novel / Potential Zero-Day Anomaly (Out of baseline bounds)"
            severity = "MEDIUM"
        else:
            alert_reason = "Normal Benign Traffic"
            severity = "NONE"

        # 4. Feature Explanation
        explanation = self.explainer.explain_instance(row_df, top_k=5)

        return {
            "alert_triggered": alert_triggered,
            "severity": severity,
            "alert_reason": alert_reason,
            "classification": xgb_class,
            "confidence": round(xgb_conf, 4),
            "anomaly_score": round(iso_score, 4),
            "anomaly_threshold": round(self.theta, 4),
            "is_novel_anomaly": is_novel_anomaly,
            "top_contributing_features": explanation["top_factors"]
        }

