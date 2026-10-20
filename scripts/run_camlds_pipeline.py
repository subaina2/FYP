"""
=============================================================================
SENTRA: Complete CAM-LDS Pipeline Runner
=============================================================================
Runs Inventory, Ground Truth Extraction, Preprocessing, and EDA in one command.
Usage:
    python scripts/run_camlds_pipeline.py
=============================================================================
"""

import sys
import os

# Add project root to python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data.cam_lds.inventory import run_inventory, DEFAULT_CAM_LDS_PATH
from data.cam_lds.ground_truth import build_unified_ground_truth
from data.cam_lds.preprocess import run_cam_lds_preprocessing
from data.cam_lds.eda import (
    analyze_mitre_techniques,
    analyze_alerts_and_sources,
    explain_duplicate_manifestations
)
import pandas as pd


def main():
    print("=" * 80)
    print("LAUNCHING SENTRA CAM-LDS COMPLETE PIPELINE")
    print("=" * 80)

    # 1. Run Inventory
    print("\n>>> STEP 1: Running Log Inventory Audit...")
    run_inventory(DEFAULT_CAM_LDS_PATH, output_dir="docs")

    # 2. Extract Ground Truth
    print("\n>>> STEP 2: Extracting Ground Truth from labels.json...")
    df_gt = build_unified_ground_truth(DEFAULT_CAM_LDS_PATH, output_dir="data/processed")

    # 3. Preprocess & Schema Normalization
    print("\n>>> STEP 3: Preprocessing 6 Scenarios to Common Schema Parquet...")
    df_events = run_cam_lds_preprocessing(DEFAULT_CAM_LDS_PATH, out_dir="data/processed")

    # 4. Exploratory Data Analysis
    print("\n>>> STEP 4: Executing CAM-LDS Exploratory Data Analysis & Plots...")
    os.makedirs("docs/plots", exist_ok=True)
    analyze_mitre_techniques(df_gt, output_dir="docs/plots", save_plots=True)
    if not df_events.empty:
        analyze_alerts_and_sources(df_events, output_dir="docs/plots", save_plots=True)
    explain_duplicate_manifestations()

    print("\n" + "=" * 80)
    print("CAM-LDS PIPELINE COMPLETED SUCCESSFULLY!")
    print("Artifacts generated in:")
    print("  - docs/cam_lds_inventory.md & json")
    print("  - docs/plots/ (visualizations)")
    print("  - data/processed/ (normalized Parquet tables)")
    print("=" * 80)


if __name__ == "__main__":
    main()
