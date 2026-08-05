import os
import json
import hashlib
import pandas as pd
from sklearn.model_selection import train_test_split
from pathlib import Path

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT_DIR / "data" / "raw" / "candidate_sources"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
CONTRACT_PATH = ROOT_DIR / "data" / "metadata" / "data_contract.json"

def load_contract():
    with open(CONTRACT_PATH, "r") as f:
        return json.load(f)

def generate_fingerprint(row, features):
    # Create a string representation of the features to hash
    feature_string = "_".join([str(row[f]) for f in features])
    return hashlib.sha256(feature_string.encode('utf-8')).hexdigest()

def audit_and_process():
    print("Starting Audit and Process Pipeline...")
    contract = load_contract()
    required_features = [f["name"] for f in contract["features"]]
    target = contract["target"]["name"]
    
    # 1. Load the merged dataset from processed dir
    raw_file = PROCESSED_DIR / "12209r_merged_tiered_downsampled_with_humidity_59crops.csv"
    if not raw_file.exists():
        raise FileNotFoundError(f"Missing {raw_file}")
        
    print(f"Loading data from {raw_file}...")
    df = pd.read_csv(raw_file)
    
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    audit_log_path = PROCESSED_DIR / "audit_log.txt"
    
    with open(audit_log_path, "w") as audit_file:
        audit_file.write(f"Audit Log for {raw_file.name}\n")
        audit_file.write("="*50 + "\n")
        
        # 2. Audit: Check for required features
        missing_features = [f for f in required_features if f not in df.columns]
        if missing_features:
            raise ValueError(f"Data contract violation. Missing features: {missing_features}")
        
        # Check for target
        if target not in df.columns:
            raise ValueError(f"Data contract violation. Missing target column: {target}")

        # 3. Audit: Strictly NO IMPUTATION
        # If there are NaN values in required features, we must drop the row rather than impute
        initial_len = len(df)
        nan_rows = df[df[required_features + [target]].isna().any(axis=1)]
        df = df.dropna(subset=required_features + [target])
        dropped_nan = initial_len - len(df)
        if dropped_nan > 0:
            msg = f"Dropped {dropped_nan} rows due to missing values (No Imputation Rule)."
            print(msg)
            audit_file.write(msg + "\n")
            audit_file.write("Dropped NaN indices: " + str(nan_rows.index.tolist()) + "\n")
        
        # 4. Remove Duplicates & Generate Fingerprint
        # We only care about the features for duplicates to prevent leakage
        dup_rows = df[df.duplicated(subset=required_features, keep='first')]
        df = df.drop_duplicates(subset=required_features, keep='first')
        if len(dup_rows) > 0:
            msg = f"Dropped {len(dup_rows)} duplicate rows."
            print(msg)
            audit_file.write(msg + "\n")
            audit_file.write("Dropped duplicate indices: " + str(dup_rows.index.tolist()) + "\n")
            
        print(f"Remaining rows after cleaning duplicates: {len(df)}")
        
        # 4.5 Filter out crops with < 20 records so train_test_split stratify doesn't fail on second split
        crop_counts = df[target].value_counts()
        valid_crops = crop_counts[crop_counts >= 20].index
        initial_clean_len = len(df)
        df = df[df[target].isin(valid_crops)]
        msg = f"Filtered out {initial_clean_len - len(df)} rows from rare crops (< 20 records)."
        print(msg)
        audit_file.write(msg + "\n")

        print(f"Final valid rows for training: {len(df)}")
        audit_file.write(f"Final clean row count: {len(df)}\n")
        
        # Create feature fingerprint
        df['feature_fingerprint'] = df.apply(lambda row: generate_fingerprint(row, required_features), axis=1)
        
        # 5. Split Data securely (Train 70%, Val 15%, Test 15%)
        # Since we dropped duplicates on features, the fingerprints are unique.
        # We stratify by target to maintain distribution.
        train_df, temp_df = train_test_split(df, test_size=0.3, stratify=df[target], random_state=42)
        val_df, test_df = train_test_split(temp_df, test_size=0.5, stratify=temp_df[target], random_state=42)
        
        # 6. Save processed data
        train_df.to_csv(PROCESSED_DIR / "train.csv", index=False)
        val_df.to_csv(PROCESSED_DIR / "val.csv", index=False)
        test_df.to_csv(PROCESSED_DIR / "test.csv", index=False)
        
        print("Audit and processing complete.")
        print(f"Train size: {len(train_df)}")
        print(f"Validation size: {len(val_df)}")
        print(f"Test size: {len(test_df)}")
        print(f"Test set is sealed and saved to {PROCESSED_DIR / 'test.csv'}")

if __name__ == "__main__":
    audit_and_process()
