import json
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
CONTRACT_PATH = ROOT_DIR / "data" / "metadata" / "data_contract.json"


def load_contract():
    with open(CONTRACT_PATH) as f:
        return json.load(f)


def validate_pipeline():
    print("Starting Pipeline Validation...")
    contract = load_contract()
    required_features = [f["name"] for f in contract["features"]]
    target = contract["target"]["name"]

    files = ["train.csv", "val.csv", "test.csv"]
    for filename in files:
        if not (PROCESSED_DIR / filename).exists():
            raise FileNotFoundError(f"Missing file: {PROCESSED_DIR / filename}")

    print("All processed datasets found.")

    train_df = pd.read_csv(PROCESSED_DIR / "train.csv")
    val_df = pd.read_csv(PROCESSED_DIR / "val.csv")
    test_df = pd.read_csv(PROCESSED_DIR / "test.csv")

    datasets = {"train": train_df, "val": val_df, "test": test_df}

    for name, df in datasets.items():
        expected_cols = [*required_features, target, "feature_fingerprint"]
        missing = [col for col in expected_cols if col not in df.columns]
        assert not missing, f"[{name}] Missing columns: {missing}"

        nan_count = df[[*required_features, target]].isna().sum().sum()
        assert nan_count == 0, f"[{name}] Contains NaN values, violating no_imputation rule."

    train_fps = set(train_df["feature_fingerprint"])
    val_fps = set(val_df["feature_fingerprint"])
    test_fps = set(test_df["feature_fingerprint"])

    train_val_overlap = train_fps.intersection(val_fps)
    train_test_overlap = train_fps.intersection(test_fps)
    val_test_overlap = val_fps.intersection(test_fps)

    assert not train_val_overlap, (
        f"Leakage detected! {len(train_val_overlap)} fingerprints overlap between train and val."
    )
    assert not train_test_overlap, (
        f"Leakage detected! {len(train_test_overlap)} fingerprints overlap between train and test."
    )
    assert not val_test_overlap, (
        f"Leakage detected! {len(val_test_overlap)} fingerprints overlap between val and test."
    )

    print("SUCCESS: Pipeline validation passed. No data leakage detected. Contract satisfied.")


if __name__ == "__main__":
    validate_pipeline()
