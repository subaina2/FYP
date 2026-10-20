"""
=============================================================================
SENTRA: Complete CICIDS2017 Pipeline Runner
=============================================================================
Runs EDA (with exact integrity checks) and Preprocessing/Split in one command.
Usage:
    python scripts/run_cicids_pipeline.py [--file path/to/cicids2017_cleaned.csv]
=============================================================================
"""

import sys
import os
import argparse

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data.cicids.eda import run_exact_user_eda, analyze_label_distribution, analyze_correlations
from data.cicids.preprocess import clean_and_map_labels, split_and_scale_data
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description="Run complete CICIDS2017 EDA and preprocessing pipeline.")
    parser.add_argument("--file", type=str, default="cicids2017_cleaned.csv")
    parser.add_argument("--save-plots", action="store_true", default=True)
    args = parser.parse_args()

    # Locate file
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
        print("=" * 80)
        print("CICIDS2017 PIPELINE RUNNER")
        print("=" * 80)
        print(f"[!] Target file '{args.file}' was not found in working directory or Downloads.")
        print("[i] Please place 'cicids2017_cleaned.csv' in 'data/cicids/' or provide its path:")
        print("    python scripts/run_cicids_pipeline.py --file <path/to/cicids2017_cleaned.csv>")
        sys.exit(0)

    print("=" * 80)
    print(f"CICIDS2017 PIPELINE: Loading {file_path}")
    print("=" * 80)

    df = pd.read_csv(file_path, low_memory=False)

    # 1. Exact User EDA
    print("\n>>> STEP 1: Running Exact Data Integrity Checks...")
    run_exact_user_eda(df)

    # 2. Detailed Label & Correlation Analysis
    print("\n>>> STEP 2: Running Label Distribution & Correlation Analysis...")
    os.makedirs("docs/plots", exist_ok=True)
    analyze_label_distribution(df, save_plots=args.save_plots, output_dir="docs/plots")
    analyze_correlations(df, top_n=20, save_plots=args.save_plots, output_dir="docs/plots")

    # 3. Preprocessing, 5-Class Mapping, and 70/15/15 Stratified Split
    print("\n>>> STEP 3: Cleaning, 5-Class Mapping, and Stratified Split (70/15/15)...")
    df_clean, unseen_df = clean_and_map_labels(df)
    split_and_scale_data(df_clean, output_dir="data/processed")

    if len(unseen_df) > 0:
        unseen_path = os.path.join("data/processed", "cicids_unseen_attacks.parquet")
        unseen_df.to_parquet(unseen_path, index=False)
        print(f"[+] Saved unseen attacks: {unseen_path}")

    print("\n" + "=" * 80)
    print("CICIDS2017 PIPELINE COMPLETED SUCCESSFULLY!")
    print("Outputs generated in:")
    print("  - data/processed/ (train, val, test, sample Parquet splits)")
    print("  - models/cicids_scaler.joblib (fitted scaler)")
    print("  - docs/plots/ (visualizations)")
    print("=" * 80)


if __name__ == "__main__":
    main()
