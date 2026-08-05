<div align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/FastAPI-0.103.0-009688.svg?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/scikit--learn-1.3.0-F7931E.svg?logo=scikit-learn" alt="scikit-learn">
  <img src="https://img.shields.io/badge/MLOps-Ready-success.svg" alt="MLOps">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
</div>

<br />

<div align="center">
  <h1 align="center">🌾 Smart Farming Crop Recommendation System</h1>
  <p align="center">
    <strong>An intelligent, Two-Stage Hybrid Machine Learning pipeline for optimal crop selection and yield estimation.</strong>
  </p>
</div>

---

## 📖 Introduction
The **Crop Recommendation System for Smart Farming** is a state-of-the-art predictive engine designed to empower modern agriculture. By analyzing hyper-local environmental factors (NPK, pH, humidity, rainfall) and leveraging a robust MLOps workflow, the system not only recommends the absolute best crops to plant but also estimates potential yield and profit margins.

## 🚀 Key Features
*   **Two-Stage Hybrid Architecture:** 
    *   **Stage 1 (Classification):** Recommends the top 3 most suitable crops based on agronomic inputs (using Random Forest, LightGBM, CatBoost, XGBoost).
    *   **Stage 2 (Regression):** Predicts potential yield scaling based on massive historical datasets (246k+ rows).
*   **Data Contracts & Auditing:** Automated pipeline validation using `data_contract.json` to ensure zero data drift before training.
*   **Explainable AI (XAI):** Built-in SHAP integrations provide human-readable explanations for every ML prediction (See [`docs/evaluation_and_explainability.md`](docs/evaluation_and_explainability.md)).
*   **Production-Ready API:** High-performance RESTful API powered by FastAPI, featuring an interactive web interface.

## 🧠 System Architecture

```mermaid
graph TD
    %% Define styles for a modern look
    classDef default fill:#1E293B,stroke:#334155,stroke-width:2px,color:#E2E8F0;
    classDef highlight fill:#3B82F6,stroke:#2563EB,stroke-width:2px,color:#FFFFFF,font-weight:bold;
    classDef data fill:#059669,stroke:#047857,stroke-width:2px,color:#FFFFFF;
    classDef user fill:#8B5CF6,stroke:#7C3AED,stroke-width:2px,color:#FFFFFF;

    User([👤 User / Sensor Input]):::user
    
    subgraph Pipeline [Data Engineering & MLOps Pipeline]
        Raw[(Raw Datasets)]:::data
        Contract{Data Contract Validator}
        Cleaned[(Cleaned & Audited Data)]:::data
        
        Raw --> Contract
        Contract -->|Pass| Cleaned
        Contract -->|Fail| Alert[Pipeline Alert]
    end

    subgraph Stage1 [Stage 1: Crop Classifier]
        Ensemble[Ensemble Model<br/>RF / XGBoost / LightGBM]
        Top3[Top 3 Crop Recommendations]
        Cleaned --> Ensemble
        Ensemble --> Top3
    end

    subgraph Stage2 [Stage 2: Yield Regressor]
        BigData[(246k Historical Yield Data)]:::data
        Regressor[Yield Prediction Model]
        BigData --> Regressor
    end

    subgraph API [FastAPI Service Layer]
        Router[REST API Router]
        SHAP[SHAP Explainer]
    end

    User --> Router
    Router --> Ensemble
    Router --> Regressor
    Top3 --> Router
    Regressor --> Router
    Ensemble -.-> SHAP
    SHAP -.-> Router
    
    Router --> Output([Dashboard / JSON Response]):::highlight
```

## 🛠️ Tech Stack
*   **Core:** Python 3.10+
*   **Machine Learning:** `scikit-learn`, `XGBoost`, `LightGBM`, `CatBoost`, `SHAP`
*   **Data Engineering:** `pandas`, `numpy`, `ydata-profiling`
*   **Web / API:** `FastAPI`, `Uvicorn`, `Jinja2`

## 📂 Project Structure

```text
.
├── app/                              # FastAPI application & HTML interface
├── data/                             # Standardized data directory (raw, processed, metadata)
├── docs/                             # Project documentation (evaluation_and_explainability.md, data_quality_and_performance_analysis.md, etc.)
├── experiments/                      # Pipeline stages (Script-based MLOps experimentation)
│   ├── 01_eda_and_data_contract_audit/  
│   ├── 02_random_forest_crop_classifier/
│   ├── 03_xgboost_crop_classifier/      
│   ├── 04_lightgbm_crop_classifier/     
│   ├── 05_catboost_crop_classifier/     
│   └── 06_yield_prediction_regression/  
├── models/                           # Serialized trained model artifacts (.pkl, .joblib)
├── scripts/                          # CI/CD and Pipeline utility scripts
├── src/                              # Core library code (inference, recommenders, utils)
└── README.md                         # You are here!
```

## ⚙️ Getting Started

### 1. Installation
Clone the repository and install dependencies:
```bash
git clone https://github.com/your-username/crop-recommendation-system.git
cd crop-recommendation-system
pip install -r requirements.txt
```

### 2. Data Pipeline Execution
Ensure data integrity by running the audit against `data_contract.json`:
```bash
python scripts/audit_and_process.py
python scripts/validate_pipeline.py
```

### 3. Model Training (Experiments)
To train all models at once:
```bash
python scripts/train_all.py
```

Or you can train a specific model by running its training script:
```bash
# Random Forest Crop Classifier
python experiments/02_random_forest_crop_classifier/train.py

# XGBoost Crop Classifier
python experiments/03_xgboost_crop_classifier/train.py

# LightGBM Crop Classifier
python experiments/04_lightgbm_crop_classifier/train.py

# CatBoost Crop Classifier
python experiments/05_catboost_crop_classifier/train.py

# Yield Prediction Regression
python experiments/06_yield_prediction_regression/train.py
```

### 4. End-to-End Testing
Run a full test of the hybrid recommendation system (including SHAP generation):
```bash
python scripts/test_end_to_end.py
```

### 5. Running the API
Launch the FastAPI development server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
*   **Web Interface:** `http://localhost:8000`
*   **Interactive API Docs:** `http://localhost:8000/docs`

## 🤝 Contributing
Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License
Distributed under the MIT License. See `LICENSE` for more information.