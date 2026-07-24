from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from pydantic import BaseModel, Field
import os
import sys
from pathlib import Path

# Add src to path to import Recommender
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from src.recommender import HybridRecommender

app = FastAPI(title="Crop Recommendation API (Prototype V1)")

# Ensure templates directory exists
TEMPLATES_DIR = ROOT_DIR / "app" / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# Mock model for demonstration until actual models are trained and saved
class MockModel:
    def predict_proba(self, X):
        import numpy as np
        # Return random probabilities for 5 classes
        return np.random.dirichlet(np.ones(5), size=1)

class MockEncoder:
    def inverse_transform(self, indices):
        import numpy as np
        classes = np.array(["rice", "maize", "chickpea", "kidneybeans", "pigeonpeas"])
        return classes[indices]

# Initialize Recommender
recommender = HybridRecommender(model=MockModel(), label_encoder=MockEncoder())

class PredictionRequest(BaseModel):
    N: float = Field(..., description="Nitrogen ratio (kg/ha)")
    P: float = Field(..., description="Phosphorous ratio (kg/ha)")
    K: float = Field(..., description="Potassium ratio (kg/ha)")
    temperature: float = Field(..., description="Temperature in Celsius")
    ph: float = Field(..., description="pH value")
    rainfall: float = Field(..., description="Rainfall in mm")
    soil_type: str = Field(..., description="Categorical soil type")
    moisture: float = Field(..., description="Moisture percentage")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/predict")
async def predict_crop(req: PredictionRequest):
    try:
        # Prepare features array (1 row, 6 columns)
        import numpy as np
        features = np.array([[req.N, req.P, req.K, req.temperature, req.ph, req.rainfall]])
        
        result = recommender.predict(
            features=features,
            soil_type=req.soil_type,
            moisture=req.moisture
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
