from __future__ import annotations

import json
import logging
import os
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

CLASSIFIER_FEATURES = ["n", "p", "k", "ph", "temperature", "rainfall", "humidity"]
REGRESSOR_FEATURES = [
    "crop_names",
    "season_names",
    "soil_type",
    "state_names",
    "N",
    "P",
    "K",
    "temperature",
    "precipitation",
    "humidity",
    "area",
    "wind_speed",
]

MODEL_DIR = ROOT_DIR / "models"
MANIFEST_PATH = MODEL_DIR / "manifest.json"

logger = logging.getLogger("crop_recommendation_api")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
logger.setLevel(logging.INFO)
logger.propagate = False

classifier_model: Any = None
label_encoder: Any = None
regressor_model: Any = None
model_manifest: dict[str, Any] | None = None
models_loaded: bool = False


def load_models(model_dir: Path | None = None) -> bool:
    """Load Stage 1 & Stage 2 model artifacts and optional lineage manifest."""
    global classifier_model, label_encoder, regressor_model, model_manifest, models_loaded

    target_dir = model_dir or MODEL_DIR
    manifest_file = target_dir / "manifest.json"
    if manifest_file.exists():
        try:
            model_manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            logger.warning(json.dumps({"event": "manifest_load_failed", "error": str(exc)}))
            model_manifest = None
    else:
        model_manifest = None

    try:
        classifier_model = joblib.load(target_dir / "xgboost_classifier.pkl")
        label_encoder = joblib.load(target_dir / "label_encoder.pkl")
        regressor_model = joblib.load(target_dir / "yield_xgboost_regressor.pkl")
        models_loaded = True
        logger.info(json.dumps({"event": "models_loaded", "model_dir": str(target_dir)}))
    except (OSError, ValueError, TypeError, EOFError) as exc:
        classifier_model = None
        label_encoder = None
        regressor_model = None
        models_loaded = False
        logger.warning(json.dumps({"event": "models_load_failed", "error": str(exc)}))

    return models_loaded


@asynccontextmanager
async def lifespan(_app: FastAPI):
    load_models()
    yield


app = FastAPI(
    title="Crop Recommendation API",
    version="1.1.0",
    description="Two-stage ML inference service for crop recommendation and yield estimation.",
    lifespan=lifespan,
)

raw_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials="*" not in allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_latency_logging(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    response.headers["X-Process-Time-Ms"] = str(latency_ms)
    logger.info(
        json.dumps(
            {
                "event": "http_request",
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "latency_ms": latency_ms,
            }
        )
    )
    return response


class PredictionRequest(BaseModel):
    N: float = Field(..., ge=0, le=500, description="Nitrogen ratio")
    P: float = Field(..., ge=0, le=500, description="Phosphorous ratio")
    K: float = Field(..., ge=0, le=500, description="Potassium ratio")
    temperature: float = Field(..., ge=-20, le=65, description="Temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100, description="Humidity percentage")
    ph: float = Field(..., ge=0, le=14, description="Soil pH value")
    rainfall: float = Field(..., ge=0, le=5000, description="Rainfall in mm")
    area: float = Field(..., gt=0, le=1_000_000, description="Planting Area Size in Hectares")
    season_names: str = Field("Kharif", min_length=1, description="Crop Season")
    soil_type: str = Field("Loamy", min_length=1, description="Soil Type")
    state_names: str = Field("Maharashtra", min_length=1, description="State Name")
    wind_speed: float = Field(2.0, ge=0, le=150, description="Wind Speed")


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "crop-recommendation-api"}


@app.get("/ready")
async def readiness_check():
    if not models_loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded.")
    return {"status": "ready", "models_loaded": True}


@app.get("/api/model-info")
async def model_info():
    return {
        "models_loaded": models_loaded,
        "classifier_features": CLASSIFIER_FEATURES,
        "regressor_features": REGRESSOR_FEATURES,
        "manifest": model_manifest,
    }


@app.post("/api/predict")
async def predict_crop(req: PredictionRequest):
    if not models_loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded on the server.")

    try:
        classifier_features = pd.DataFrame(
            [
                {
                    "n": req.N,
                    "p": req.P,
                    "k": req.K,
                    "ph": req.ph,
                    "temperature": req.temperature,
                    "rainfall": req.rainfall,
                    "humidity": req.humidity,
                }
            ]
        )

        proba = classifier_model.predict_proba(classifier_features)[0]
        top_k_indices = np.argsort(proba)[::-1][:3]
        top_crops = label_encoder.inverse_transform(top_k_indices)
        top_probs = proba[top_k_indices]

        results = []
        for crop, prob in zip(top_crops, top_probs, strict=True):
            regressor_features = pd.DataFrame(
                [
                    {
                        "crop_names": str(crop).capitalize(),
                        "season_names": req.season_names,
                        "soil_type": req.soil_type,
                        "state_names": req.state_names,
                        "N": req.N,
                        "P": req.P,
                        "K": req.K,
                        "temperature": req.temperature,
                        "precipitation": req.rainfall,
                        "humidity": req.humidity,
                        "area": req.area,
                        "wind_speed": req.wind_speed,
                    }
                ]
            )

            try:
                predicted_yield_per_ha = regressor_model.predict(regressor_features)[0]
                total_production = predicted_yield_per_ha * req.area
            except Exception as exc:
                raise HTTPException(
                    status_code=503, detail="Yield prediction is unavailable."
                ) from exc

            results.append(
                {
                    "crop": str(crop).capitalize(),
                    "confidence": round(float(prob) * 100, 1),
                    "estimated_yield_per_ha": round(float(predicted_yield_per_ha), 2),
                    "total_production": round(float(total_production), 2),
                }
            )

        return {"status": "success", "recommendations": results}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(json.dumps({"event": "prediction_failed", "error": str(exc)}))
        raise HTTPException(status_code=500, detail="Prediction failed.") from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
