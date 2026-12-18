from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import os
import sys
import pandas as pd
import joblib
from pathlib import Path

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

app = FastAPI(title="Crop Recommendation API (Production Standard V1)")

# Enable CORS for frontend (Next.js development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict to frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Models (Stage 1 and Stage 2)
MODEL_DIR = ROOT_DIR / "models"
try:
    classifier_model = joblib.load(MODEL_DIR / 'xgboost_classifier.pkl')
    label_encoder = joblib.load(MODEL_DIR / 'label_encoder.pkl')
    regressor_model = joblib.load(MODEL_DIR / 'yield_xgboost_regressor.pkl')
    models_loaded = True
except Exception as e:
    print(f"Warning: Models not fully loaded. {e}")
    models_loaded = False

class PredictionRequest(BaseModel):
    N: float = Field(..., description="Nitrogen ratio")
    P: float = Field(..., description="Phosphorous ratio")
    K: float = Field(..., description="Potassium ratio")
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., description="Humidity percentage")
    ph: float = Field(..., description="pH value")
    rainfall: float = Field(..., description="Rainfall in mm")
    area: float = Field(..., description="Planting Area Size in Hectares")
    season_names: Optional[str] = Field("Kharif", description="Crop Season")
    soil_type: Optional[str] = Field("Loamy", description="Soil Type")
    state_names: Optional[str] = Field("Maharashtra", description="State Name")
    wind_speed: Optional[float] = Field(2.0, description="Wind Speed")

@app.post("/api/predict")
async def predict_crop(req: PredictionRequest):
    if not models_loaded:
        raise HTTPException(status_code=500, detail="Models are not loaded on the server.")
        
    try:
        # Stage 1: Predict Crop (Classification)
        # Required columns for classifier: ['N', 'P', 'K', 'ph', 'temperature', 'rainfall', 'humidity']
        classifier_features = pd.DataFrame([{
            'n': req.N,
            'p': req.P,
            'k': req.K,
            'ph': req.ph,
            'temperature': req.temperature,
            'rainfall': req.rainfall,
            'humidity': req.humidity
        }])
        
        proba = classifier_model.predict_proba(classifier_features)[0]
        
        # Get top 3 crops
        import numpy as np
        top_k_indices = np.argsort(proba)[::-1][:3]
        top_crops = label_encoder.inverse_transform(top_k_indices)
        top_probs = proba[top_k_indices]

        results = []
        # Stage 2: Predict Yield for each top crop
        for crop, prob in zip(top_crops, top_probs):
            regressor_features = pd.DataFrame([{
                'crop_names': str(crop).capitalize(),
                'season_names': req.season_names,
                'soil_type': req.soil_type,
                'state_names': req.state_names,
                'N': req.N,
                'P': req.P,
                'K': req.K,
                'temperature': req.temperature,
                'precipitation': req.rainfall, 
                'humidity': req.humidity,
                'area': req.area,
                'wind_speed': req.wind_speed
            }])
            
            try:
                predicted_yield_per_ha = regressor_model.predict(regressor_features)[0]
                total_production = predicted_yield_per_ha * req.area
            except Exception as e:
                raise HTTPException(status_code=503, detail="Yield prediction is unavailable.") from e

            results.append({
                "crop": str(crop).capitalize(),
                "confidence": round(float(prob) * 100, 1),
                "estimated_yield_per_ha": round(float(predicted_yield_per_ha), 2),
                "total_production": round(float(total_production), 2)
            })

        return {
            "status": "success",
            "recommendations": results
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Prediction failed.") from e

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
