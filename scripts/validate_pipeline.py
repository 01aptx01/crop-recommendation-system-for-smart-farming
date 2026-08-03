import os
import json
import pandas as pd
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
CONTRACT_PATH = ROOT_DIR / "data" / "metadata" / "data_contract.json"

def load_contract():
    with open(CONTRACT_PATH, "r") as f:
        return json.load(f)

def validate_pipeline():
    print("Starting Pipeline Validation...")
    contract = load_contract()
    required_features = [f["name"] for f in contract["features"]]
    target = contract["target"]["name"]
    
    # Check if files exist
    files = ["train.csv", "val.csv", "test.csv"]
    for f in files:
        if not (PROCESSED_DIR / f).exists():
            raise FileNotFoundError(f"Missing file: {PROCESSED_DIR / f}")
            
    print("All processed datasets found.")
    
    train_df = pd.read_csv(PROCESSED_DIR / "train.csv")
    val_df = pd.read_csv(PROCESSED_DIR / "val.csv")
    test_df = pd.read_csv(PROCESSED_DIR / "test.csv")
    
    datasets = {"train": train_df, "val": val_df, "test": test_df}
    
    for name, df in datasets.items():
        # 1. Validate required features and target
        missing = [col for col in required_features + [target, "feature_fingerprint"] if col not in df.columns]
        assert len(missing) == 0, f"[{name}] Missing columns: {missing}"
        
        # 2. Validate NO NaNs
        assert df[required_features + [target]].isna().sum().sum() == 0, f"[{name}] Contains NaN values, violating no_imputation rule."
        
    # 3. Validate NO Data Leakage via feature_fingerprint
    train_fps = set(train_df["feature_fingerprint"])
    val_fps = set(val_df["feature_fingerprint"])
    test_fps = set(test_df["feature_fingerprint"])
    
    train_val_overlap = train_fps.intersection(val_fps)
    train_test_overlap = train_fps.intersection(test_fps)
    val_test_overlap = val_fps.intersection(test_fps)
    
    assert len(train_val_overlap) == 0, f"Leakage detected! {len(train_val_overlap)} fingerprints overlap between train and val."
    assert len(train_test_overlap) == 0, f"Leakage detected! {len(train_test_overlap)} fingerprints overlap between train and test."
    assert len(val_test_overlap) == 0, f"Leakage detected! {len(val_test_overlap)} fingerprints overlap between val and test."
    
    print("SUCCESS: Pipeline validation passed. No data leakage detected. Data adheres to contract.")

if __name__ == "__main__":
    validate_pipeline()
