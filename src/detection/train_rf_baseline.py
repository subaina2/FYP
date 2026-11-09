"""
=============================================================================
SENTRA: Random Forest Baseline Classifier (Phase 2, Step 1)
=============================================================================
Establishes an empirical baseline model to determine expected classification
accuracy prior to deploying the final cost-sensitive XGBoost model.
Evaluates on the held-out test set (377,797 samples).
=============================================================================
"""

import os
import sys
import json
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, f1_score

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

TARGET_CLASSES = ["BENIGN", "BRUTE_FORCE", "DOS", "PORT_SCAN", "WEB_ATTACK"]
CLASS_TO_INT = {name: i for i, name in enumerate(TARGET_CLASSES)}


def train_rf_baseline(
    train_path: str = "data/processed/cicids_train.parquet",
    test_path: str = "data/processed/cicids_test.parquet",
    output_dir: str = "models",
    n_estimators: int = 50,
    max_depth: int = 12,
    subsample_size: int = 400000,
    random_state: int = 42
):
    print("=" * 80)
    print("STEP 1: TRAINING RANDOM FOREST BASELINE MODEL")
    print("=" * 80)
    os.makedirs(output_dir, exist_ok=True)

    print(f"[+] Loading training set: {train_path}")
    df_train = pd.read_parquet(train_path)
    feature_cols = [c for c in df_train.columns if c != "Target_Class"]

    # Sample for quick, memory-efficient baseline comparison
    if subsample_size and len(df_train) > subsample_size:
        print(f"[i] Subsampling {subsample_size:,} rows for rapid baseline benchmark...")
        # Stratified sample
        df_fit = df_train.groupby("Target_Class", group_keys=False).apply(
            lambda x: x.sample(frac=subsample_size / len(df_train), random_state=random_state)
        )
    else:
        df_fit = df_train

    X_train = df_fit[feature_cols]
    y_train = df_fit["Target_Class"].map(CLASS_TO_INT).values

    print(f"\n[+] Fitting RandomForestClassifier (n_estimators={n_estimators}, max_depth={max_depth})...")
    rf = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        random_state=random_state,
        n_jobs=-1,
        verbose=0
    )

    start = time.time()
    rf.fit(X_train, y_train)
    fit_time = time.time() - start
    print(f"[✓] Random Forest baseline trained in {fit_time:.2f} seconds.")

    # Evaluate on full test set
    print(f"\n[+] Evaluating baseline on held-out test set: {test_path}...")
    df_test = pd.read_parquet(test_path)
    X_test = df_test[feature_cols]
    y_test = df_test["Target_Class"].map(CLASS_TO_INT).values

    y_pred = rf.predict(X_test)
    macro_f1 = f1_score(y_test, y_pred, average="macro")
    weighted_f1 = f1_score(y_test, y_pred, average="weighted")
    report = classification_report(y_test, y_pred, target_names=TARGET_CLASSES, digits=4, output_dict=True)

    print("\n--- RANDOM FOREST BASELINE RESULTS ---")
    print(f"Overall Accuracy:  {report['accuracy'] * 100:.2f}%")
    print(f"Macro F1-Score:    {macro_f1:.4f}")
    print(f"Weighted F1-Score: {weighted_f1:.4f}")
    print(classification_report(y_test, y_pred, target_names=TARGET_CLASSES, digits=4))

    # Save artifact
    model_path = os.path.join(output_dir, "rf_baseline.joblib")
    meta_path = os.path.join(output_dir, "rf_baseline_meta.json")
    joblib.dump(rf, model_path)
    print(f"[+] Saved baseline model: {model_path}")

    meta = {
        "model_type": "RandomForestClassifier (Baseline)",
        "version": "1.0.0",
        "n_estimators": n_estimators,
        "max_depth": max_depth,
        "fit_time_seconds": round(fit_time, 2),
        "test_accuracy": round(report['accuracy'], 4),
        "macro_f1": round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4)
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    return rf, meta


if __name__ == "__main__":
    train_rf_baseline()

