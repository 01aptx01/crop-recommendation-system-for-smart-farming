"""API contract tests covering health, readiness, metadata, validation, and prediction."""

from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient

from app import main


class MockClassifier:
    def predict_proba(self, _features):
        return np.array([[0.15, 0.70, 0.10, 0.05]])


class MockEncoder:
    def inverse_transform(self, indices):
        return np.array(["maize", "rice", "jute", "cotton"])[indices]


class MockRegressor:
    def predict(self, _features):
        return np.array([3.5])


VALID_PAYLOAD = {
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 24.5,
    "humidity": 80,
    "ph": 6.5,
    "rainfall": 200,
    "area": 2.0,
}


def test_health_endpoint_includes_latency_header():
    with TestClient(main.app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "crop-recommendation-api"}
    assert "X-Process-Time-Ms" in response.headers


def test_ready_returns_503_when_models_not_loaded():
    with patch.object(main, "models_loaded", False):
        client = TestClient(main.app)
        response = client.get("/ready")
    assert response.status_code == 503


def test_ready_returns_200_when_models_loaded():
    with patch.object(main, "models_loaded", True):
        client = TestClient(main.app)
        response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "models_loaded": True}


def test_model_info_schema():
    fake_manifest = {"schema_version": "1.0.0", "git_commit": "abc1234"}
    with patch.multiple(main, models_loaded=True, model_manifest=fake_manifest):
        client = TestClient(main.app)
        response = client.get("/api/model-info")
    assert response.status_code == 200
    body = response.json()
    assert body["models_loaded"] is True
    assert body["classifier_features"] == main.CLASSIFIER_FEATURES
    assert body["regressor_features"] == main.REGRESSOR_FEATURES
    assert body["manifest"] == fake_manifest


def test_predict_happy_path_returns_top_3_sorted():
    with patch.multiple(
        main,
        models_loaded=True,
        classifier_model=MockClassifier(),
        label_encoder=MockEncoder(),
        regressor_model=MockRegressor(),
    ):
        client = TestClient(main.app)
        response = client.post("/api/predict", json=VALID_PAYLOAD)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    recs = body["recommendations"]
    assert len(recs) == 3
    assert [r["crop"] for r in recs] == ["Rice", "Maize", "Jute"]
    assert [r["confidence"] for r in recs] == [70.0, 15.0, 10.0]
    assert recs[0]["estimated_yield_per_ha"] == 3.5
    assert recs[0]["total_production"] == 7.0


def test_predict_returns_503_when_models_not_loaded():
    with patch.object(main, "models_loaded", False):
        client = TestClient(main.app)
        response = client.post("/api/predict", json=VALID_PAYLOAD)
    assert response.status_code == 503


def test_predict_rejects_out_of_range_inputs():
    client = TestClient(main.app)
    for bad_override in [{"ph": 25}, {"humidity": 150}, {"area": 0}, {"N": -5}]:
        payload = {**VALID_PAYLOAD, **bad_override}
        response = client.post("/api/predict", json=payload)
        assert response.status_code == 422, f"Expected 422 for {bad_override}"
