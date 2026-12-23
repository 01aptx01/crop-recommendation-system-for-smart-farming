"""Reproducible training pipeline for serving artifacts with lineage manifest."""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
import xgboost
from sklearn.compose import ColumnTransformer
from sklearn.metrics import (
    accuracy_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler
from xgboost import XGBClassifier, XGBRegressor

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from scripts.validate_pipeline import validate_pipeline  # noqa: E402
from src.modeling import evaluate_model, get_preprocessing_pipeline  # noqa: E402

PROCESSED_DIR = ROOT_DIR / "data" / "processed"
RAW_YIELD_PATH = (
    ROOT_DIR
    / "data"
    / "raw"
    / "candidate_sources"
    / "246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv"
)
MODEL_DIR = ROOT_DIR / "models"
MANIFEST_PATH = MODEL_DIR / "manifest.json"

CLASSIFIER_FEATURES = ["n", "p", "k", "ph", "temperature", "rainfall", "humidity"]
CLASSIFIER_TARGET = "label"
REGRESSOR_CAT_FEATURES = ["crop_names", "season_names", "soil_type", "state_names"]
REGRESSOR_NUM_FEATURES = [
    "N",
    "P",
    "K",
    "temperature",
    "precipitation",
    "humidity",
    "area",
    "wind_speed",
]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def get_git_commit() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip() or None
    except (OSError, subprocess.CalledProcessError):
        return None


def train_classifier() -> tuple[dict, dict]:
    train_df = pd.read_csv(PROCESSED_DIR / "train.csv")
    val_df = pd.read_csv(PROCESSED_DIR / "val.csv")
    test_df = pd.read_csv(PROCESSED_DIR / "test.csv")

    encoder = LabelEncoder()
    y_train = encoder.fit_transform(train_df[CLASSIFIER_TARGET])
    y_val = encoder.transform(val_df[CLASSIFIER_TARGET])
    y_test = encoder.transform(test_df[CLASSIFIER_TARGET])

    pipeline = Pipeline(
        steps=[
            ("preprocessor", get_preprocessing_pipeline(CLASSIFIER_FEATURES)),
            (
                "classifier",
                XGBClassifier(
                    n_estimators=100,
                    max_depth=6,
                    learning_rate=0.1,
                    random_state=42,
                    n_jobs=-1,
                    eval_metric="mlogloss",
                ),
            ),
        ]
    )
    pipeline.fit(train_df[CLASSIFIER_FEATURES], y_train)

    val_pred = pipeline.predict(val_df[CLASSIFIER_FEATURES])
    test_pred = pipeline.predict(test_df[CLASSIFIER_FEATURES])
    test_proba = pipeline.predict_proba(test_df[CLASSIFIER_FEATURES])
    eval_metrics = evaluate_model(y_test, test_pred, test_proba)

    model_path = MODEL_DIR / "xgboost_classifier.pkl"
    encoder_path = MODEL_DIR / "label_encoder.pkl"
    joblib.dump(pipeline, model_path)
    joblib.dump(encoder, encoder_path)

    metrics = {
        "train_rows": len(train_df),
        "val_rows": len(val_df),
        "test_rows": len(test_df),
        "num_classes": len(encoder.classes_),
        "val_accuracy": round(float(accuracy_score(y_val, val_pred)), 4),
        "test_accuracy": round(float(accuracy_score(y_test, test_pred)), 4),
        "test_f1_macro": round(float(eval_metrics["f1_macro"]), 4),
        "test_top_3_accuracy": round(float(eval_metrics["top_3_accuracy"]), 4),
        "test_ece": round(float(eval_metrics["calibration_error"]), 4),
    }
    artifacts = {
        "classifier": {"path": "models/xgboost_classifier.pkl", "sha256": sha256_file(model_path)},
        "label_encoder": {"path": "models/label_encoder.pkl", "sha256": sha256_file(encoder_path)},
    }
    return metrics, artifacts


def train_regressor() -> tuple[dict, dict]:
    df = pd.read_csv(RAW_YIELD_PATH)
    df["production"] = pd.to_numeric(df["production"], errors="coerce")
    df["area"] = pd.to_numeric(df["area"], errors="coerce")
    df = df.dropna()
    df = df[df["area"] > 0]
    df["yield"] = df["production"] / df["area"]

    X = df[REGRESSOR_CAT_FEATURES + REGRESSOR_NUM_FEATURES]
    y = df["yield"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), REGRESSOR_NUM_FEATURES),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                REGRESSOR_CAT_FEATURES,
            ),
        ]
    )
    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "regressor",
                XGBRegressor(
                    n_estimators=100,
                    max_depth=8,
                    learning_rate=0.1,
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
    mae = float(mean_absolute_error(y_test, y_pred))
    r2 = float(r2_score(y_test, y_pred))

    model_path = MODEL_DIR / "yield_xgboost_regressor.pkl"
    joblib.dump(pipeline, model_path)

    metrics = {
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "test_rmse": round(rmse, 4),
        "test_mae": round(mae, 4),
        "test_r2": round(r2, 4),
    }
    artifacts = {
        "regressor": {
            "path": "models/yield_xgboost_regressor.pkl",
            "sha256": sha256_file(model_path),
        }
    }
    return metrics, artifacts


def main() -> None:
    print("[1/4] Validating data contract & split leakage...")
    validate_pipeline()

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    print("[2/4] Training Stage 1 XGBoost classifier...")
    cls_metrics, cls_artifacts = train_classifier()
    print(f"      Classifier metrics: {cls_metrics}")

    print("[3/4] Training Stage 2 XGBoost yield regressor...")
    reg_metrics, reg_artifacts = train_regressor()
    print(f"      Regressor metrics:  {reg_metrics}")

    print("[4/4] Writing lineage manifest to models/manifest.json...")
    manifest = {
        "schema_version": "1.0.0",
        "trained_at_utc": datetime.now(UTC).isoformat(),
        "git_commit": get_git_commit(),
        "environment": {
            "python": platform.python_version(),
            "scikit_learn": sklearn.__version__,
            "xgboost": xgboost.__version__,
            "pandas": pd.__version__,
            "numpy": np.__version__,
        },
        "datasets": {
            "train": {
                "path": "data/processed/train.csv",
                "sha256": sha256_file(PROCESSED_DIR / "train.csv"),
            },
            "val": {
                "path": "data/processed/val.csv",
                "sha256": sha256_file(PROCESSED_DIR / "val.csv"),
            },
            "test": {
                "path": "data/processed/test.csv",
                "sha256": sha256_file(PROCESSED_DIR / "test.csv"),
            },
            "yield_raw": {
                "path": str(RAW_YIELD_PATH.relative_to(ROOT_DIR)),
                "sha256": sha256_file(RAW_YIELD_PATH),
            },
        },
        "artifacts": {**cls_artifacts, **reg_artifacts},
        "metrics": {
            "classifier": cls_metrics,
            "regressor": reg_metrics,
        },
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"SUCCESS: Wrote {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
