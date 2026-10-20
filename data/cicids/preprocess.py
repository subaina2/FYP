"""
=============================================================================
SENTRA: CICIDS2017 Preprocessing & Split Pipeline
=============================================================================
Implementation following Section 5.1 of SENTRA Implementation Plan:
  1. Map labels to 5 target classes:
       - BENIGN
       - BRUTE_FORCE
       - DOS (DoS + DDoS consolidated)
       - PORT_SCAN
       - WEB_ATTACK
     (Rare classes like 'Bot' are set aside for 'unseen attack' anomaly testing).
  2. Drop duplicates BEFORE train/test split to prevent data leakage.
  3. Stratified split: 70% Train, 15% Validation, 15% Test (seed=42).
  4. Fit scaler strictly on Train data only, and export via joblib.
  5. Generate lightweight 30k sample for Dashboard demo.
=============================================================================
"""

import os
import sys
import argparse
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Mapping table to consolidate raw attack names into the 5 target classes
LABEL_MAPPING = {
    # Benign
    "BENIGN": "BENIGN",
    "Benign": "BENIGN",
    
    # Brute Force
    "FTP-Patator": "BRUTE_FORCE",
    "SSH-Patator": "BRUTE_FORCE",
    "Brute Force": "BRUTE_FORCE",
    
    # DoS & DDoS
    "DoS slowloris": "DOS",
    "DoS Slowhttptest": "DOS",
    "DoS Hulk": "DOS",
    "DoS GoldenEye": "DOS",
    "Heartbleed": "DOS",
    "DDoS": "DOS",
    "DOS": "DOS",
    
    # Port Scan
    "PortScan": "PORT_SCAN",
    "Port Scan": "PORT_SCAN",
    
    # Web Attacks
    "Web Attack - Brute Force": "WEB_ATTACK",
    "Web Attack - XSS": "WEB_ATTACK",
    "Web Attack - Sql Injection": "WEB_ATTACK",
    "Web Attack": "WEB_ATTACK"
}

# Rare classes excluded from primary training and reserved for zero-day / unseen testing
UNSEEN_CLASSES = ["Bot", "Infiltration"]


def clean_and_map_labels(df: pd.DataFrame, target_col: str = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Cleans infinite values, maps attack categories to 5 target classes,
    and isolates unseen attack classes (e.g., Bot).
    """
    df_clean = df.copy()

    # Identify target label column
    if target_col is None:
        if "Attack Type" in df_clean.columns:
            target_col = "Attack Type"
        elif "Label" in df_clean.columns:
            target_col = "Label"
        else:
            raise ValueError("Target column ('Attack Type' or 'Label') not found.")

    # 1. Clean infinite values in numeric columns -> NaN -> drop
    numeric_cols = df_clean.select_dtypes(include=np.number).columns
    df_clean[numeric_cols] = df_clean[numeric_cols].replace([np.inf, -np.inf], np.nan)
    df_clean = df_clean.dropna().copy()

    # 2. Drop duplicates before splitting (prevents train-to-test leakage)
    initial_len = len(df_clean)
    df_clean = df_clean.drop_duplicates().copy()
    print(f"[+] Dropped {initial_len - len(df_clean)} duplicate rows. Remaining: {len(df_clean)}")

    # 3. Filter out unseen attack classes for zero-day evaluation
    unseen_mask = df_clean[target_col].isin(UNSEEN_CLASSES)
    unseen_df = df_clean[unseen_mask].copy()
    df_clean = df_clean[~unseen_mask].copy()

    if len(unseen_df) > 0:
        print(f"[+] Isolated {len(unseen_df)} unseen attack samples (e.g. Bot) for novelty testing.")

    # 4. Apply 5-class target mapping
    df_clean["Target_Class"] = df_clean[target_col].map(LABEL_MAPPING)

    # If any unmapped attack remains, either inspect or drop
    unmapped = df_clean["Target_Class"].isna()
    if unmapped.sum() > 0:
        print(f"[!] Warning: {unmapped.sum()} rows had unmapped labels. Dropping these rare records.")
        df_clean = df_clean[~unmapped].copy()

    print("\n[+] Target Class Distribution after 5-class mapping:")
    print(df_clean["Target_Class"].value_counts())

    return df_clean, unseen_df


def split_and_scale_data(df: pd.DataFrame, output_dir: str = "data/processed", random_state: int = 42):
    """
    Performs 70% Train, 15% Validation, 15% Test stratified split.
    Fits StandardScaler strictly on Train split, saves scaler and datasets.
    """
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs("models", exist_ok=True)

    # Separate features and target
    X = df.select_dtypes(include=np.number).copy()
    y = df["Target_Class"].copy()

    # Stratified split: First 70% Train vs 30% Temp (Val + Test)
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, random_state=random_state, stratify=y
    )

    # Split the 30% temp into 15% Val and 15% Test
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=random_state, stratify=y_temp
    )

    print("\n--- DATASET SPLIT SUMMARY ---")
    print(f"Train samples (70%): {len(X_train)} rows")
    print(f"Validation samples (15%): {len(X_val)} rows")
    print(f"Test samples (15%): {len(X_test)} rows")

    # Fit scaler strictly on Train data to avoid data leakage
    print("\n[+] Fitting StandardScaler on Train split only...")
    scaler = StandardScaler()
    X_train_scaled = pd.DataFrame(scaler.fit_transform(X_train), columns=X.columns, index=X_train.index)
    X_val_scaled = pd.DataFrame(scaler.transform(X_val), columns=X.columns, index=X_val.index)
    X_test_scaled = pd.DataFrame(scaler.transform(X_test), columns=X.columns, index=X_test.index)

    # Save scaler for backend inference
    scaler_path = os.path.join("models", "cicids_scaler.joblib")
    joblib.dump(scaler, scaler_path)
    print(f"[+] Saved preprocessing scaler: {scaler_path}")

    # Recombine with labels and save as parquet for fast, compact I/O
    train_df = X_train_scaled.copy()
    train_df["Target_Class"] = y_train

    val_df = X_val_scaled.copy()
    val_df["Target_Class"] = y_val

    test_df = X_test_scaled.copy()
    test_df["Target_Class"] = y_test

    train_path = os.path.join(output_dir, "cicids_train.parquet")
    val_path = os.path.join(output_dir, "cicids_val.parquet")
    test_path = os.path.join(output_dir, "cicids_test.parquet")

    train_df.to_parquet(train_path, index=False)
    val_df.to_parquet(val_path, index=False)
    test_df.to_parquet(test_path, index=False)
    print(f"[+] Saved Parquet splits: {train_path}, {val_path}, {test_path}")

    # Create dashboard lightweight sample (30,000 rows)
    dashboard_sample = test_df.sample(n=min(30000, len(test_df)), random_state=random_state)
    sample_path = os.path.join(output_dir, "dashboard_sample_cicids.parquet")
    dashboard_sample.to_parquet(sample_path, index=False)
    print(f"[+] Saved Dashboard Demo Sample: {sample_path} ({len(dashboard_sample)} rows)")


def main():
    parser = argparse.ArgumentParser(description="Preprocess and split CICIDS2017.")
    parser.add_argument("--file", type=str, default="cicids2017_cleaned.csv")
    parser.add_argument("--out-dir", type=str, default="data/processed")
    args = parser.parse_args()

    file_path = args.file
    if not os.path.exists(file_path):
        alt_paths = [
            os.path.join("data", "cicids", "cicids2017_cleaned.csv"),
            os.path.join(os.path.expanduser("~"), "Downloads", "cicids2017_cleaned.csv"),
            os.path.join(os.path.expanduser("~"), "Downloads", "CICIDS2017_eda_cleaned.csv")
        ]
        for p in alt_paths:
            if os.path.exists(p):
                file_path = p
                break

    if not os.path.exists(file_path):
        print(f"[!] File '{args.file}' not found.")
        print("[i] Please place 'cicids2017_cleaned.csv' in 'data/cicids/' or provide path.")
        sys.exit(0)

    print(f"[+] Loading raw dataset from: {file_path}")
    df = pd.read_csv(file_path, low_memory=False)

    df_clean, unseen_df = clean_and_map_labels(df)
    split_and_scale_data(df_clean, output_dir=args.out_dir)

    if len(unseen_df) > 0:
        unseen_path = os.path.join(args.out_dir, "cicids_unseen_attacks.parquet")
        unseen_df.to_parquet(unseen_path, index=False)
        print(f"[+] Saved unseen attacks: {unseen_path}")


if __name__ == "__main__":
    main()
