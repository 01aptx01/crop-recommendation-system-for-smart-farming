"""Unit tests for shared modeling evaluation and preprocessing helpers."""

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder

from src.modeling import (
    analyze_top_confusions,
    evaluate_model,
    expected_calibration_error,
    get_preprocessing_pipeline,
)


def test_expected_calibration_error_perfect_predictions():
    y_true = np.array([0, 1, 2])
    y_proba = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]
    )
    assert expected_calibration_error(y_true, y_proba) == 0.0


def test_evaluate_model_returns_expected_keys():
    y_true = np.array([0, 1, 2, 0, 1, 2])
    y_pred = np.array([0, 1, 2, 0, 2, 2])
    y_proba = np.array(
        [
            [0.8, 0.1, 0.1],
            [0.1, 0.8, 0.1],
            [0.1, 0.1, 0.8],
            [0.7, 0.2, 0.1],
            [0.1, 0.4, 0.5],
            [0.1, 0.2, 0.7],
        ]
    )
    metrics = evaluate_model(y_true, y_pred, y_proba, inference_time_ms=12.0)
    assert 0.0 <= metrics["f1_macro"] <= 1.0
    assert metrics["top_3_accuracy"] == 1.0
    assert 0.0 <= metrics["calibration_error"] <= 1.0
    assert 0.0 <= metrics["roc_auc_ovr"] <= 1.0
    assert metrics["inference_time_ms_per_sample"] == 2.0


def test_analyze_top_confusions_orders_by_count():
    encoder = LabelEncoder().fit(["cotton", "maize", "rice"])
    y_true = encoder.transform(["rice", "rice", "maize", "cotton"])
    y_pred = encoder.transform(["maize", "maize", "rice", "cotton"])
    confusions = analyze_top_confusions(y_true, y_pred, encoder, top_k=2)
    assert confusions[0] == {"true_label": "rice", "predicted_label": "maize", "count": 2}
    assert len(confusions) == 2


def test_preprocessing_pipeline_standardizes_features():
    features = ["n", "p", "k"]
    df = pd.DataFrame({"n": [10.0, 20.0, 30.0], "p": [1.0, 2.0, 3.0], "k": [5.0, 5.0, 5.0]})
    pipeline = get_preprocessing_pipeline(features)
    transformed = pipeline.fit_transform(df)
    assert transformed.shape == (3, 3)
    assert np.allclose(transformed[:, 0].mean(), 0.0)
