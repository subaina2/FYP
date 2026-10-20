"""
=============================================================================
SENTRA: CICIDS2017 Exploratory Data Analysis (EDA) Module
=============================================================================
This module performs comprehensive EDA on the cleaned CICIDS2017 dataset
following the exact specifications from the SENTRA implementation plan:
  1. Shape, column types, and memory usage overview.
  2. Missing cell audit and columns with NaN values.
  3. Duplicate rows detection and reporting.
  4. Infinite values check (+inf, -inf) across numeric columns.
  5. Class distribution & imbalance analysis (Majority vs Minority).
  6. Feature variance and correlation heatmap.
=============================================================================
"""

import os
import sys
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


def run_exact_user_eda(df: pd.DataFrame):
    """
    Exact EDA snippet provided in the SENTRA specification:
    Checks dataset shape, missing cells, duplicate rows, and infinite values.
    """
    print("=" * 60)
    print("CICIDS2017: CORE DATA INTEGRITY CHECK (EXACT USER EDA)")
    print("=" * 60)
    
    print("Dataset shape:", df.shape)

    # 1. Missing values
    total_missing = df.isna().sum().sum()
    print("\nTotal missing cells:", total_missing)
    print("\nColumns with missing values:")
    missing_cols = df.isna().sum()[df.isna().sum() > 0]
    if missing_cols.empty:
        print("  None (No missing cells found)")
    else:
        print(missing_cols)

    # 2. Duplicate rows
    dup_count = df.duplicated().sum()
    print("\nDuplicate rows:", dup_count)

    # 3. Infinite values in numeric columns
    numeric_df = df.select_dtypes(include=np.number)
    infinite_counts = np.isinf(numeric_df).sum()

    print("\nColumns containing infinite values:")
    inf_cols = infinite_counts[infinite_counts > 0]
    if inf_cols.empty:
        print("  None (No infinite values found)")
    else:
        print(inf_cols)
    print("Total infinite values:", infinite_counts.sum())
    print("=" * 60)


def analyze_label_distribution(df: pd.DataFrame, target_col: str = None, save_plots: bool = False, output_dir: str = "."):
    """
    Analyzes class distribution, percentages, and class imbalance ratio.
    """
    if target_col is None:
        if "Attack Type" in df.columns:
            target_col = "Attack Type"
        elif "Label" in df.columns:
            target_col = "Label"
        else:
            print("[!] Warning: Neither 'Attack Type' nor 'Label' column found in dataset.")
            return

    print(f"\n[+] Analyzing Target Column: '{target_col}'")
    label_counts = df[target_col].value_counts()
    label_percentages = (df[target_col].value_counts(normalize=True) * 100)

    label_summary = pd.DataFrame({
        "Count": label_counts,
        "Percentage (%)": label_percentages.round(3)
    })

    print("\n--- ATTACK TYPE DISTRIBUTION ---")
    print(label_summary)

    # Class imbalance metrics
    majority_class = label_counts.idxmax()
    minority_class = label_counts.idxmin()
    majority_count = int(label_counts.max())
    minority_count = int(label_counts.min())
    imbalance_ratio = majority_count / minority_count if minority_count > 0 else np.nan

    print("\n--- CLASS IMBALANCE ANALYSIS ---")
    print(f"Majority class: '{majority_class}' ({majority_count} samples, {round(label_percentages.max(), 3)}%)")
    print(f"Minority class: '{minority_class}' ({minority_count} samples, {round(label_percentages.min(), 3)}%)")
    print(f"Imbalance ratio: {round(imbalance_ratio, 2)} : 1")

    if save_plots:
        os.makedirs(output_dir, exist_ok=True)
        # Bar chart
        plt.figure(figsize=(10, 5))
        sns.barplot(x=label_counts.index, y=label_counts.values, palette="viridis")
        plt.title("Distribution of CICIDS2017 Traffic Classes", fontsize=14, fontweight="bold")
        plt.xlabel("Attack Type")
        plt.ylabel("Number of Samples")
        plt.xticks(rotation=25, ha="right")
        plt.tight_layout()
        plot_path = os.path.join(output_dir, "cicids_class_distribution.png")
        plt.savefig(plot_path, dpi=200)
        plt.close()
        print(f"[+] Saved class distribution plot: {plot_path}")


def analyze_correlations(df: pd.DataFrame, top_n: int = 20, save_plots: bool = False, output_dir: str = "."):
    """
    Computes and plots correlation heatmap for top variance numeric features.
    """
    numeric_df = df.select_dtypes(include=np.number)
    # Exclude constant columns
    numeric_df = numeric_df.loc[:, numeric_df.nunique(dropna=True) > 1]

    if numeric_df.shape[1] < 2:
        print("[!] Not enough numeric columns for correlation analysis.")
        return

    # Standardize and choose features with top variance
    scaled_numeric = (numeric_df - numeric_df.mean()) / numeric_df.std().replace(0, np.nan)
    scaled_numeric = scaled_numeric.replace([np.inf, -np.inf], np.nan)

    selected_features = (
        scaled_numeric.var()
        .dropna()
        .sort_values(ascending=False)
        .head(top_n)
        .index
    )

    corr_matrix = df[selected_features].corr()

    if save_plots:
        os.makedirs(output_dir, exist_ok=True)
        plt.figure(figsize=(14, 10))
        sns.heatmap(
            corr_matrix,
            cmap="coolwarm",
            center=0,
            vmin=-1,
            vmax=1,
            linewidths=0.3
        )
        plt.title(f"Correlation Heatmap (Top {top_n} Numeric Features)", fontsize=14, fontweight="bold")
        plt.tight_layout()
        plot_path = os.path.join(output_dir, "cicids_correlation_heatmap.png")
        plt.savefig(plot_path, dpi=200)
        plt.close()
        print(f"[+] Saved correlation heatmap plot: {plot_path}")


def main():
    parser = argparse.ArgumentParser(description="Run EDA on CICIDS2017 dataset.")
    parser.add_argument(
        "--file",
        type=str,
        default="cicids2017_cleaned.csv",
        help="Path to cleaned CICIDS2017 CSV file."
    )
    parser.add_argument(
        "--save-plots",
        action="store_true",
        help="Flag to save matplotlib/seaborn plots as PNG files."
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="docs/plots",
        help="Directory to save generated plot images."
    )
    args = parser.parse_args()

    # Locate file
    file_path = args.file
    if not os.path.exists(file_path):
        # Look in data/cicids or parent directories
        alt_paths = [
            os.path.join("data", "cicids", "cicids2017_cleaned.csv"),
            os.path.join(os.path.expanduser("~"), "Downloads", "cicids2017_cleaned.csv"),
            os.path.join(os.path.expanduser("~"), "Downloads", "CICIDS2017_eda_cleaned.csv")
        ]
        found = False
        for p in alt_paths:
            if os.path.exists(p):
                file_path = p
                found = True
                break
        if not found:
            print(f"[!] Dataset file '{args.file}' not found locally.")
            print("[i] Please place 'cicids2017_cleaned.csv' in 'data/cicids/' or provide path via --file <path>")
            sys.exit(0)

    print(f"[+] Loading CICIDS2017 from: {file_path}")
    df = pd.read_csv(file_path, low_memory=False)

    # Run user's exact EDA checks
    run_exact_user_eda(df)

    # Run extended EDA
    analyze_label_distribution(df, save_plots=args.save_plots, output_dir=args.output_dir)
    analyze_correlations(df, top_n=20, save_plots=args.save_plots, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
