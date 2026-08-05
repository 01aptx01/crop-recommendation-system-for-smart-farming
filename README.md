<div align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/FastAPI-0.110.0-009688.svg?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/Next.js-16.x-black.svg?logo=next.js" alt="Next.js">
  <img src="https://img.shields.io/badge/scikit--learn-1.4.1-F7931E.svg?logo=scikit-learn" alt="scikit-learn">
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
The **Crop Recommendation System for Smart Farming** is a state-of-the-art predictive engine designed to empower modern agriculture. By analyzing hyper-local environmental factors (N, P, K, pH, humidity, rainfall, temperature) and leveraging a robust MLOps workflow, the system recommends the most suitable crops to plant and estimates potential yield.

The project includes a full-stack setup:
- **Backend:** Python-based ML pipeline with a FastAPI REST API.
- **Frontend:** A modern Next.js (React/TypeScript) dashboard for user interaction.

---

## 🚀 Key Features
*   **Two-Stage Hybrid Architecture:**
    *   **Stage 1 (Classification):** Recommends the top 3 most suitable crops based on agronomic inputs using an ensemble of Random Forest, XGBoost, LightGBM, and CatBoost.
    *   **Stage 2 (Regression):** Predicts potential yield (kg/ha) using a tuned XGBoost Regressor trained on historical yield data.
*   **Hyperparameter Tuning (Optuna):** All 4 classifiers and the yield regressor have been tuned using Bayesian Optimization (Optuna TPE) with Stratified 3-Fold CV. Tuned model artifacts are saved separately (e.g., `tuned_xgboost.pkl`).
*   **Robust Data Splits:** Dataset is stratified into `train.csv` / `val.csv` / `test.csv` to ensure fair evaluation across **56 crop classes** (11,949 records total).
*   **Data Contracts & Auditing:** Automated pipeline validation using `data/metadata/data_contract.json` to ensure zero data drift before training.
*   **Explainable AI (XAI):** Built-in SHAP integrations provide human-readable explanations for every ML prediction (see [`docs/evaluation_and_explainability.md`](docs/evaluation_and_explainability.md)).
*   **Production-Ready API:** High-performance RESTful API powered by FastAPI with Jinja2 templates, plus a separate Next.js frontend.

---

## 🧠 System Architecture

```mermaid
graph TD
    classDef default fill:#1E293B,stroke:#334155,stroke-width:2px,color:#E2E8F0;
    classDef highlight fill:#3B82F6,stroke:#2563EB,stroke-width:2px,color:#FFFFFF,font-weight:bold;
    classDef data fill:#059669,stroke:#047857,stroke-width:2px,color:#FFFFFF;
    classDef user fill:#8B5CF6,stroke:#7C3AED,stroke-width:2px,color:#FFFFFF;
    classDef frontend fill:#F59E0B,stroke:#D97706,stroke-width:2px,color:#FFFFFF;

    User([👤 User / Sensor Input]):::user

    subgraph Pipeline [Data Engineering & MLOps Pipeline]
        Raw[(Raw Datasets)]:::data
        Contract{Data Contract Validator}
        Splits[(train / val / test splits)]:::data
        Raw --> Contract
        Contract -->|Pass| Splits
        Contract -->|Fail| Alert[Pipeline Alert]
    end

    subgraph Stage1 [Stage 1: Crop Classifier - Tuned Ensemble]
        RF[Random Forest]
        XGB[XGBoost]
        LGBM[LightGBM]
        CAT[CatBoost]
        Top3[Top 3 Crop Recommendations]
        Splits --> RF & XGB & LGBM & CAT
        RF & XGB & LGBM & CAT --> Top3
    end

    subgraph Stage2 [Stage 2: Yield Regressor]
        YieldData[(Historical Yield Data)]:::data
        Regressor[XGBoost Yield Regressor]
        YieldData --> Regressor
    end

    subgraph API [FastAPI Backend]
        Router[REST API Router]
        SHAP[SHAP Explainer]
    end

    FE[Next.js Frontend]:::frontend

    User --> FE
    FE --> Router
    User --> Router
    Router --> RF & Regressor
    Top3 --> Router
    Regressor --> Router
    RF -.-> SHAP
    SHAP -.-> Router

    Router --> Output([Dashboard / JSON Response]):::highlight
```

---

## 📊 Model Performance (on Test Set)

> Metrics sourced from `reports/metrics/`. All classifiers trained on 3,129 records across **28 crop classes**.

| Model | F1-Macro | Top-3 Accuracy | ROC-AUC (OvR) | Calibration Error | Inference (ms/sample) |
|---|---|---|---|---|---|
| **Random Forest** | 0.7638 | **0.8468** | **0.9673** | 0.0655 | 0.135 |
| **XGBoost** | **0.7754** | 0.8298 | 0.9622 | 0.0766 | **0.034** |
| **CatBoost** | 0.7475 | 0.8404 | 0.9645 | 0.0725 | 0.018 |

> **Yield Regressor (XGBoost):** Test MAE = 61.29 kg/ha · RMSE = 384.94 · R² = 0.7685

> Full Optuna tuning details → [`reports/tuning_report.md`](reports/tuning_report.md)

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Language** | Python 3.10+ |
| **ML / Classifiers** | scikit-learn 1.4.1, XGBoost 2.0.3, LightGBM 4.3.0, CatBoost 1.2.3 |
| **Hyperparameter Tuning** | Optuna (TPE Sampler, Bayesian Optimization) |
| **Explainability** | SHAP 0.44.1 |
| **Data Engineering** | pandas 2.2.0, numpy, ydata-profiling |
| **Backend API** | FastAPI 0.110.0, Uvicorn 0.27.1, Jinja2 3.1.3 |
| **Frontend** | Next.js 16, React 19, TypeScript 5 |

---

## 📂 Project Structure

```text
.
├── app/                              # FastAPI backend application
│   ├── main.py                       # API routes & Uvicorn entrypoint
│   └── templates/                    # Jinja2 HTML templates
│
├── data/                             # Standardized data directory
│   ├── raw/                          # Raw source datasets (ecocrop, candidate_sources)
│   ├── interim/                      # Intermediate data (e.g., yield_test_data.csv)
│   ├── processed/                    # Final train/val/test splits + audit log
│   │   ├── train.csv
│   │   ├── val.csv
│   │   └── test.csv
│   └── metadata/                     # Data contracts & schema
│       ├── data_contract.json
│       ├── crop_mapping_dictionary.json
│       └── schema.dbml
│
├── docs/                             # Project documentation
│   ├── evaluation_and_explainability.md
│   ├── data_quality_and_performance_analysis.md
│   ├── dataset_summary.md
│   ├── data_expansion_strategy.md
│   ├── model_card.md
│   └── eda_reports/
│
├── experiments/                      # MLOps pipeline stages (script-based)
│   ├── 01_eda_and_data_contract_audit/   # run_eda.py
│   ├── 02_random_forest_crop_classifier/ # train.py, evaluate.py
│   ├── 03_xgboost_crop_classifier/       # train.py, evaluate.py
│   ├── 04_lightgbm_crop_classifier/      # train.py, evaluate.py
│   ├── 05_catboost_crop_classifier/      # train.py, evaluate.py
│   ├── 06_yield_prediction_regression/   # train.py, evaluate.py, compare_yield_datasets.py
│   └── 07_hyperparameter_tuning/         # run_tuning.py, evaluate_tuned.py
│
├── frontend/                         # Next.js dashboard (React 19 / TypeScript)
│   ├── src/app/                      # Next.js App Router pages
│   ├── public/
│   ├── package.json
│   └── next.config.ts
│
├── models/                           # Serialized model artifacts (.pkl)
│   ├── random_forest_classifier.pkl
│   ├── xgboost_classifier.pkl
│   ├── lightgbm_classifier.pkl
│   ├── catboost_classifier.pkl
│   ├── tuned_random_forest.pkl       # Post-tuning artifacts (Optuna)
│   ├── tuned_xgboost.pkl
│   ├── tuned_lightgbm.pkl
│   ├── tuned_catboost.pkl
│   ├── yield_xgboost_regressor.pkl
│   └── label_encoder.pkl
│
├── reports/                          # Experiment outputs & reports
│   ├── metrics/                      # JSON metric files per model
│   │   ├── rf_metrics.json
│   │   ├── xgb_metrics.json
│   │   └── catboost_metrics.json
│   ├── figures/                      # Calibration curves & plots
│   └── tuning_report.md              # Optuna tuning results summary
│
├── scripts/                          # CI/CD and pipeline utility scripts
│   ├── audit_and_process.py          # Data ingestion & contract validation
│   ├── validate_pipeline.py          # Post-processing pipeline checks
│   ├── generate_eda_reports.py       # ydata-profiling report generator
│   ├── train_all.py                  # Train all baseline models in sequence
│   └── test_end_to_end.py            # Full E2E system test (with SHAP)
│
├── src/                              # Core library (inference & utilities)
│   ├── modeling.py                   # Model training/evaluation helpers
│   └── recommender.py                # Hybrid recommendation logic
│
├── tests/                            # Unit & integration tests (WIP)
├── requirements.txt                  # Python dependencies
└── README.md                         # You are here!
```

---

## ⚙️ Getting Started

### 1. Clone & Install (Backend)
```bash
git clone https://github.com/your-username/crop-recommendation-system.git
cd crop-recommendation-system
pip install -r requirements.txt
```

### 2. Data Pipeline Execution
Run the audit and data validation to generate stratified `train.csv`, `val.csv`, and `test.csv` splits:
```bash
python scripts/audit_and_process.py
python scripts/validate_pipeline.py
```

### 3. Model Training (Experiments)

#### Option A — Train all baseline models at once:
```bash
python scripts/train_all.py
```

#### Option B — Train a specific model:
```bash
# Stage 1: Crop Classifiers
python experiments/02_random_forest_crop_classifier/train.py
python experiments/03_xgboost_crop_classifier/train.py
python experiments/04_lightgbm_crop_classifier/train.py
python experiments/05_catboost_crop_classifier/train.py

# Stage 2: Yield Prediction Regressor
python experiments/06_yield_prediction_regression/train.py
```

### 4. Hyperparameter Tuning (Optuna)
Run Bayesian optimization for all 4 classifiers and the yield regressor (saves tuned `*.pkl` to `models/`):
```bash
python experiments/07_hyperparameter_tuning/run_tuning.py
python experiments/07_hyperparameter_tuning/evaluate_tuned.py
```
> Results are saved to [`reports/tuning_report.md`](reports/tuning_report.md).

### 5. End-to-End Testing
Run a full test of the hybrid recommendation pipeline (including SHAP explanation generation):
```bash
python scripts/test_end_to_end.py
```

### 6. Running the API (FastAPI Backend)
Launch the FastAPI development server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
*   **Web Interface:** `http://localhost:8000`
*   **Interactive API Docs:** `http://localhost:8000/docs`

### 7. Running the Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```
*   **Dashboard:** `http://localhost:3000`

---

## 📚 Documentation

| Document | Description |
|---|---|
| [`docs/evaluation_and_explainability.md`](docs/evaluation_and_explainability.md) | SHAP analysis & model evaluation methodology |
| [`docs/data_quality_and_performance_analysis.md`](docs/data_quality_and_performance_analysis.md) | Data quality checks & performance benchmarks |
| [`docs/dataset_summary.md`](docs/dataset_summary.md) | Dataset overview (11,949 records, 56 crops) |
| [`docs/data_expansion_strategy.md`](docs/data_expansion_strategy.md) | Strategy for expanding the crop dataset |
| [`docs/model_card.md`](docs/model_card.md) | Model card for responsible AI disclosure |
| [`reports/tuning_report.md`](reports/tuning_report.md) | Optuna tuning results & best hyperparameters |

---

## 🤝 Contributing
Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions are **greatly appreciated**.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License
Distributed under the MIT License. See `LICENSE` for more information.