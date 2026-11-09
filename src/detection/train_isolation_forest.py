"""
=============================================================================
SENTRA: Isolation Forest Training Pipeline (Phase 2, Anomaly Detection)
=============================================================================
Follows Decision 1 & Decision 4 of SENTRA Architecture:
  1. Trained STRICTLY on clean 'BENIGN' network flows (Pure Normal Baseline).
  2. Evaluated on:
     a) Normal test set (False Positive Rate check).
     b) 'cicids_unseen_attacks.parquet' (1,948 isolated Bot samples) to
        rigorously benchmark Zero-Day Anomaly Detection capability!
  3. Exports trained model to models/isolation_forest.joblib and metadata.
=============================================================================
"""

import os
import sys
import json
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, roc_auc_score

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


def train_isolation_forest(
    train_path: str = "data/processed/cicids_train.parquet",
    test_path: str = "data/processed/cicids_test.parquet",
    unseen_path: str = "data/processed/cicids_unseen_attacks.parquet",
    output_dir: str = "models",
    n_estimators: int = 100,
    contamination: float = 0.01,
    subsample_size: int = 300000,
    random_state: int = 42
):
    print("=" * 80)
    print("SENTRA: ISOLATION FOREST ANOMALY DETECTION TRAINING")
    print("=" * 80)
    os.makedirs(output_dir, exist_ok=True)

    # 1. Load Training Data & Filter Strictly for Clean BENIGN flows
    print(f"\n[+] Loading training dataset: {train_path}")
    df_train = pd.read_parquet(train_path)
    feature_cols = [c for c in df_train.columns if c != "Target_Class"]

    # Strict Benign Filter
    benign_mask = df_train["Target_Class"] == "BENIGN"
    X_benign = df_train.loc[benign_mask, feature_cols]
    print(f"[+] Total training records: {len(df_train):,}")
    print(f"[+] Clean BENIGN baseline records: {len(X_benign):,} (100% pure normal traffic)")

    # If dataset is very large, sub-sample for memory & tree diversity
    if subsample_size and len(X_benign) > subsample_size:
        print(f"[i] Sampling {subsample_size:,} clean benign flows for optimal tree depth & diversity...")
        X_train_fit = X_benign.sample(n=subsample_size, random_state=random_state)
    else:
        X_train_fit = X_benign

    # 2. Train Isolation Forest
    print(f"\n[+] Initializing IsolationForest (n_estimators={n_estimators}, contamination={contamination})...")
    start_time = time.time()
    iso_forest = IsolationForest(
        n_estimators=n_estimators,
        max_samples="auto",
        contamination=contamination,
        random_state=random_state,
        n_jobs=-1,
        verbose=0
    )
    iso_forest.fit(X_train_fit)
    train_duration = time.time() - start_time
    print(f"[✓] Isolation Forest trained successfully in {train_duration:.2f} seconds!")

    # Compute baseline score threshold (where score < 0 indicates anomaly)
    train_scores = iso_forest.decision_function(X_train_fit)
    threshold = float(np.percentile(train_scores, contamination * 100))
    print(f"[+] Computed Anomaly Decision Threshold (theta): {threshold:.4f}")

    # 3. Evaluate on Standard Test Set
    print(f"\n[+] Evaluating on Standard Test Set: {test_path}")
    df_test = pd.read_parquet(test_path)
    X_test = df_test[feature_cols]
    y_test_binary = (df_test["Target_Class"] != "BENIGN").astype(int)  # 1 = Attack, 0 = Normal

    test_scores = iso_forest.decision_function(X_test)
    y_pred_anomaly = (test_scores < threshold).astype(int)

    test_auc = roc_auc_score(y_test_binary, -test_scores)
    print(f"[✓] Standard Test Set ROC-AUC Score: {test_auc:.4f}")
    print("\nAnomaly Detection Report on Standard Test Set (0=Benign, 1=Anomaly):")
    print(classification_report(y_test_binary, y_pred_anomaly, target_names=["Benign", "Attack"], digits=4))

    # 4. Critical Scientific Benchmark: Evaluate on Held-Out UNSEEN Bot Attacks!
    zero_day_detected_rate = None
    if os.path.exists(unseen_path):
        print("\n" + "=" * 80)
        print("SCIENTIFIC BENCHMARK: ZERO-DAY / UNSEEN BOT ATTACK EVALUATION")
        print("=" * 80)
        df_unseen = pd.read_parquet(unseen_path)
        X_unseen = df_unseen[feature_cols]

        unseen_scores = iso_forest.decision_function(X_unseen)
        unseen_detected = (unseen_scores < threshold).sum()
        zero_day_detected_rate = (unseen_detected / len(df_unseen)) * 100

        print(f"[+] Total Unseen Bot Samples Tested: {len(df_unseen):,}")
        print(f"[+] Flagged as Novel Anomaly:        {unseen_detected:,}")
        print(f"[✓] Zero-Day Novel Anomaly Detection Rate: {zero_day_detected_rate:.2f}%")
        print("=" * 80)

    # 5. Save Artifacts
    model_path = os.path.join(output_dir, "isolation_forest.joblib")
    meta_path = os.path.join(output_dir, "isolation_forest_meta.json")
    joblib.dump(iso_forest, model_path)
    print(f"\n[+] Saved model artifact: {model_path}")

    metadata = {
        "model_type": "IsolationForest",
        "n_estimators": n_estimators,
        "contamination": contamination,
        "features": feature_cols,
        "anomaly_threshold_theta": threshold,
        "training_time_seconds": round(train_duration, 2),
        "test_roc_auc": round(float(test_auc), 4),
        "zero_day_bot_detection_rate_pct": round(float(zero_day_detected_rate), 2) if zero_day_detected_rate else None
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"[+] Saved metadata: {meta_path}")

    return iso_forest, metadata


if __name__ == "__main__":
    train_isolation_forest()

