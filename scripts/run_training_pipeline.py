"""
=============================================================================
SENTRA: Complete Model Training Pipeline Runner (Phase 2)
=============================================================================
Runs:
  1. Isolation Forest (Unsupervised Zero-Day Anomaly Detection on Benign flows).
  2. 5-Class XGBoost (Intrusion Classification with Class Weights).
  3. Evaluates both models and verifies SHAP explainability.
Usage:
    python scripts/run_training_pipeline.py
=============================================================================
"""

import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.detection.train_isolation_forest import train_isolation_forest
from src.detection.train_xgboost import train_xgboost
from src.detection.explainability import FeatureExplainer
import pandas as pd


def main():
    print("=" * 80)
    print("🚀 LAUNCHING SENTRA COMPLETE DUAL DETECTION MODEL TRAINING PIPELINE")
    print("=" * 80)
    start_total = time.time()

    # Step 1: Train Isolation Forest
    print("\n>>> STEP 1: Training Isolation Forest on Pure BENIGN Baseline Traffic...")
    train_isolation_forest(
        train_path="data/processed/cicids_train.parquet",
        test_path="data/processed/cicids_test.parquet",
        unseen_path="data/processed/cicids_unseen_attacks.parquet",
        output_dir="models",
        n_estimators=100,
        contamination=0.01
    )

    # Step 2: Train 5-Class XGBoost with Balanced Sample Weights
    print("\n>>> STEP 2: Training 5-Class XGBoost Intrusion Classifier with Balanced Weights...")
    train_xgboost(
        train_path="data/processed/cicids_train.parquet",
        val_path="data/processed/cicids_val.parquet",
        test_path="data/processed/cicids_test.parquet",
        output_dir="models",
        plots_dir="docs/plots",
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1
    )

    # Step 3: Verify Feature Explainability Engine
    print("\n>>> STEP 3: Initializing & Verifying Feature Explainability Engine...")
    explainer = FeatureExplainer(model_path="models/xgboost_5class.joblib")
    df_sample = pd.read_parquet("data/processed/dashboard_sample_cicids.parquet")
    sample_row = df_sample.iloc[0]
    explanation = explainer.explain_instance(sample_row, top_k=5)

    print("\n[✓] Feature Attribution Verification for Sample Flow:")
    print(f"    Predicted Class: {explanation['predicted_class']} (Confidence: {explanation['confidence'] * 100:.1f}%)")
    print("    Top Influential Network Features:")
    for f in explanation["top_factors"]:
        print(f"      • {f['feature']:<30}: value={f['value']:<8} (Impact: {f['impact']:+.4f} -> {f['direction']})")

    total_time = time.time() - start_total
    print("\n" + "=" * 80)
    print(f"🎉 SENTRA PHASE 2 DUAL DETECTION PIPELINE COMPLETED IN {total_time:.2f} SECONDS!")
    print("Artifacts saved:")
    print("  - models/isolation_forest.joblib & metadata")
    print("  - models/xgboost_5class.joblib & metadata")
    print("  - docs/plots/xgboost_confusion_matrix.png")
    print("=" * 80)


if __name__ == "__main__":
    main()
