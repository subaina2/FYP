"""
=============================================================================
SENTRA: Feature Attribution & Explainability Engine (Phase 2)
=============================================================================
Computes top contributing features for any incoming flow alert to explain
the detection rationale to the SOC analyst. Uses SHAP TreeExplainer when
available, with native XGBoost tree-gain feature attribution fallback.
=============================================================================
"""

import os
import sys
import joblib
import numpy as np
import pandas as pd

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

TARGET_CLASSES = ["BENIGN", "BRUTE_FORCE", "DOS", "PORT_SCAN", "WEB_ATTACK"]

try:
    import shap
    HAS_SHAP = True
except ImportError:
    HAS_SHAP = False


class FeatureExplainer:
    def __init__(self, model_path: str = "models/xgboost_5class.joblib"):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at {model_path}. Train XGBoost first.")

        print(f"[+] Loading XGBoost model from: {model_path}")
        self.model = joblib.load(model_path)
        self.feature_names = self.model.feature_names_in_

        if HAS_SHAP:
            print("[+] Initializing SHAP TreeExplainer...")
            self.explainer = shap.TreeExplainer(self.model)
        else:
            print("[i] SHAP library not found. Using native XGBoost feature attribution engine.")
            self.explainer = None

    def explain_instance(self, row_data: pd.DataFrame, top_k: int = 5) -> dict:
        """
        Computes feature importance for a single flow row.
        Returns top_k contributing features.
        """
        if isinstance(row_data, pd.Series):
            row_data = row_data.to_frame().T

        row_features = row_data[self.feature_names].astype(float)

        # Prediction & Probability
        probs = self.model.predict_proba(row_features)[0]
        pred_idx = int(np.argmax(probs))
        pred_label = TARGET_CLASSES[pred_idx]
        pred_prob = float(probs[pred_idx])

        if HAS_SHAP and self.explainer:
            shap_values = self.explainer(row_features)
            if len(shap_values.values.shape) == 3:
                impacts = shap_values.values[0, :, pred_idx]
            else:
                impacts = shap_values.values[0]
            top_indices = np.argsort(np.abs(impacts))[::-1][:top_k]
            top_factors = [
                {
                    "feature": self.feature_names[i],
                    "value": round(float(row_features.iloc[0, i]), 4),
                    "impact": round(float(impacts[i]), 4),
                    "direction": "Pushed towards attack" if impacts[i] > 0 else "Pushed towards benign"
                }
                for i in top_indices
            ]
        else:
            # Native XGBoost feature importance fallback
            importances = self.model.feature_importances_
            top_indices = np.argsort(importances)[::-1][:top_k]
            top_factors = [
                {
                    "feature": self.feature_names[i],
                    "value": round(float(row_features.iloc[0, i]), 4),
                    "impact": round(float(importances[i]), 4),
                    "direction": "Key decision tree discriminator"
                }
                for i in top_indices
            ]

        return {
            "predicted_class": pred_label,
            "confidence": round(pred_prob, 4),
            "top_factors": top_factors
        }
