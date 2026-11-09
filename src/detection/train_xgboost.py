"""
=============================================================================
SENTRA: 5-Class XGBoost Intrusion Classifier Pipeline (Phase 2)
=============================================================================
Follows Decision 4 of SENTRA Architecture:
  1. Classifies network flows into 5 Target Classes:
       0: BENIGN
       1: BRUTE_FORCE
       2: DOS (consolidating DoS + DDoS)
       3: PORT_SCAN
       4: WEB_ATTACK
  2. Resolves Severe Class Imbalance (83% vs 0.09%) via Cost-Sensitive
     Learning using `compute_sample_weight('balanced', y_train)`.
  3. Evaluates with Precision, Recall, Macro/Weighted F1-score and Confusion Matrix.
  4. Exports trained model to models/xgboost_5class.joblib and metadata.
=============================================================================
"""

import os
import sys
import json
import time
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from xgboost import XGBClassifier

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

TARGET_CLASSES = ["BENIGN", "BRUTE_FORCE", "DOS", "PORT_SCAN", "WEB_ATTACK"]
CLASS_TO_INT = {name: i for i, name in enumerate(TARGET_CLASSES)}
INT_TO_CLASS = {i: name for i, name in enumerate(TARGET_CLASSES)}


def train_xgboost(
    train_path: str = "data/processed/cicids_train.parquet",
    val_path: str = "data/processed/cicids_val.parquet",
    test_path: str = "data/processed/cicids_test.parquet",
    output_dir: str = "models",
    plots_dir: str = "docs/plots",
    n_estimators: int = 100,
    max_depth: int = 6,
    learning_rate: float = 0.1,
    random_state: int = 42
):
    print("=" * 80)
    print("SENTRA: 5-CLASS XGBOOST INTRUSION CLASSIFIER TRAINING")
    print("=" * 80)
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(plots_dir, exist_ok=True)

    # 1. Load Preprocessed Datasets
    print(f"\n[+] Loading datasets:\n    Train: {train_path}\n    Val:   {val_path}\n    Test:  {test_path}")
    df_train = pd.read_parquet(train_path)
    df_val = pd.read_parquet(val_path)
    df_test = pd.read_parquet(test_path)

    feature_cols = [c for c in df_train.columns if c != "Target_Class"]

    X_train = df_train[feature_cols]
    y_train = df_train["Target_Class"].map(CLASS_TO_INT).values

    X_val = df_val[feature_cols]
    y_val = df_val["Target_Class"].map(CLASS_TO_INT).values

    X_test = df_test[feature_cols]
    y_test = df_test["Target_Class"].map(CLASS_TO_INT).values

    print(f"[+] Features count: {len(feature_cols)}")
    print(f"[+] Train rows: {len(X_train):,}, Val rows: {len(X_val):,}, Test rows: {len(X_test):,}")

    # 2. Compute Balanced Sample Weights to Resolve Extreme Class Imbalance
    print("\n[+] Computing balanced sample weights (Cost-Sensitive Learning)...")
    sample_weights = compute_sample_weight(class_weight="balanced", y=y_train)

    # Display weights per class for clarity
    unique_classes, counts = np.unique(y_train, return_counts=True)
    print("\nTarget Class Distribution & Computed Weights:")
    for cls_idx, count in zip(unique_classes, counts):
        cls_name = INT_TO_CLASS[cls_idx]
        weight_example = sample_weights[y_train == cls_idx][0]
        pct = (count / len(y_train)) * 100
        print(f"  [{cls_idx}] {cls_name:<12}: {count:>10,} rows ({pct:>5.2f}%) -> Penalty Weight: {weight_example:.4f}")

    # 3. Train XGBoost Multi-Class Classifier
    print(f"\n[+] Initializing XGBClassifier (n_estimators={n_estimators}, max_depth={max_depth}, lr={learning_rate})...")
    xgb_model = XGBClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=learning_rate,
        objective="multi:softprob",
        num_class=5,
        tree_method="hist",
        random_state=random_state,
        n_jobs=-1,
        eval_metric="mlogloss"
    )

    start_time = time.time()
    xgb_model.fit(
        X_train, y_train,
        sample_weight=sample_weights,
        eval_set=[(X_val, y_val)],
        verbose=10
    )
    train_duration = time.time() - start_time
    print(f"\n[✓] XGBoost model trained successfully in {train_duration:.2f} seconds!")

    # 4. Evaluation on Independent Test Set
    print("\n" + "=" * 80)
    print("EVALUATION ON HELD-OUT TEST SET (377,797 SAMPLES)")
    print("=" * 80)
    y_pred = xgb_model.predict(X_test)

    macro_f1 = f1_score(y_test, y_pred, average="macro")
    weighted_f1 = f1_score(y_test, y_pred, average="weighted")
    print(f"[✓] Overall Macro F1-Score:    {macro_f1:.4f}  (Equal weight to all 5 classes)")
    print(f"[✓] Overall Weighted F1-Score: {weighted_f1:.4f}\n")

    report_dict = classification_report(y_test, y_pred, target_names=TARGET_CLASSES, output_dict=True, digits=4)
    print(classification_report(y_test, y_pred, target_names=TARGET_CLASSES, digits=4))

    # 5. Generate & Save High-Resolution Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    cm_norm = cm.astype("float") / cm.sum(axis=1)[:, np.newaxis]

    plt.figure(figsize=(9, 7))
    sns.heatmap(
        cm_norm,
        annot=True,
        fmt=".3f",
        cmap="Blues",
        xticklabels=TARGET_CLASSES,
        yticklabels=TARGET_CLASSES
    )
    plt.title("SENTRA: 5-Class XGBoost Normalized Confusion Matrix", fontsize=13, fontweight="bold")
    plt.xlabel("Predicted Class", fontsize=11)
    plt.ylabel("True Class", fontsize=11)
    plt.tight_layout()

    cm_path = os.path.join(plots_dir, "xgboost_confusion_matrix.png")
    plt.savefig(cm_path, dpi=200)
    plt.close()
    print(f"[+] Saved confusion matrix visualization: {cm_path}")

    # 6. Save Model and Metadata Artifacts
    model_path = os.path.join(output_dir, "xgboost_5class.joblib")
    meta_path = os.path.join(output_dir, "xgboost_meta.json")

    joblib.dump(xgb_model, model_path)
    print(f"[+] Saved model artifact: {model_path}")

    metadata = {
        "model_type": "XGBClassifier",
        "n_classes": 5,
        "classes": TARGET_CLASSES,
        "class_to_int": CLASS_TO_INT,
        "features": feature_cols,
        "training_time_seconds": round(train_duration, 2),
        "macro_f1_score": round(float(macro_f1), 4),
        "weighted_f1_score": round(float(weighted_f1), 4),
        "per_class_metrics": {
            cls: {
                "precision": round(report_dict[cls]["precision"], 4),
                "recall": round(report_dict[cls]["recall"], 4),
                "f1-score": round(report_dict[cls]["f1-score"], 4),
                "support": int(report_dict[cls]["support"])
            }
            for cls in TARGET_CLASSES
        }
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"[+] Saved metadata: {meta_path}")

    return xgb_model, metadata


if __name__ == "__main__":
    train_xgboost()

