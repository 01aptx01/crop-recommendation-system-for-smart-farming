<div align="center">

# Smart Farming Crop Recommendation System

Two-stage machine-learning prototype for crop recommendation and yield estimation.

[![CI](https://github.com/01aptx01/crop-recommendation-system-for-smart-farming/actions/workflows/ci.yml/badge.svg)](https://github.com/01aptx01/crop-recommendation-system-for-smart-farming/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.6-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16.2.12-000000?logo=next.js&logoColor=white)
![Status](https://img.shields.io/badge/status-research%20prototype-orange)

</div>

> [!IMPORTANT]
> This repository is a research prototype, not agronomic advice or a production decision system. Validate the data, models, units, and recommendations with qualified agricultural experts before any real-world use.

## Overview

The project explores a two-stage decision-support workflow:

1. **Crop classification:** rank the three crops most compatible with soil nutrients and weather conditions.
2. **Yield regression:** estimate yield per hectare and total production for each recommended crop.

The repository contains data-audit scripts, reproducible train/validation/test splits, four independently trained crop classifiers, an XGBoost yield regressor, offline evaluation and SHAP utilities, a FastAPI inference service, and a Next.js dashboard.

## Live Inference Preview

Captured from the running **FastAPI + Next.js** stack serving the trained Stage 1 (`XGBClassifier`) and Stage 2 (`XGBRegressor`) models locally (`X-Process-Time-Ms: 14.64 ms`).

| Input Form (`CROPPY` Dashboard) | Live Prediction Results (`POST /api/predict` → `200 OK`) |
| :---: | :---: |
| ![Live Dashboard Input Form](docs/assets/inference-form.png) | ![Live Inference Results](docs/assets/inference-results.png) |

**FastAPI OpenAPI Documentation** (`/health`, `/ready`, `/api/model-info`, `/api/predict`):

![FastAPI Swagger UI](docs/assets/api-swagger-docs.png)

## Current implementation status

| Capability | Status | Notes |
|---|---|---|
| Data-contract validation | Implemented | Validates required columns, missing values, and split leakage (`scripts/validate_pipeline.py`). |
| Top-3 crop recommendation | Implemented | FastAPI serves the baseline XGBoost classifier with strict Pydantic input validation. |
| Health, readiness & model metadata | Implemented | `GET /health`, `GET /ready` (503 until loaded), `GET /api/model-info`, and `X-Process-Time-Ms` latency header. |
| Lineage manifest | Implemented | `scripts/train_serving_models.py` writes `models/manifest.json` with SHA-256 dataset/artifact hashes, metrics, and git commit. |
| Random Forest, XGBoost, LightGBM, CatBoost experiments | Implemented | Models are trained and evaluated independently. |
| Yield estimation | Implemented | Uses an XGBoost regressor trained on derived `production / area` yield (returns HTTP 503 on failure). |
| Containerization & CI | Implemented | Multi-stage `Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`, and GitHub Actions CI (`ruff`, `pytest`, Next.js build, Docker builds). |
| Hyperparameter search | Implemented | Optuna, 20 trials per model; tuned yield parameters are reported but no tuned yield artifact is saved. |
| Model ensemble | Not implemented | There is no voting or probability-averaging layer in the serving path. |
| Rule-based compatibility filtering | Prototype only | [`src/recommender.py`](src/recommender.py) contains partial rules for rice and maize and is not used by the API. |
| SHAP explanations | Offline only | Evaluation scripts generate global and local explanations; the API does not return them. |
| Pretrained model artifacts | Not included | The `models/` directory is ignored by Git; run `make train` before starting the API. |

## Architecture

```mermaid
flowchart LR
    A[Raw crop datasets] --> B[Audit and cleaning]
    B --> C[Stratified train / validation / test splits]
    C --> D1[Random Forest]
    C --> D2[XGBoost]
    C --> D3[LightGBM]
    C --> D4[CatBoost]
    D2 --> E[Top-3 crop probabilities]

    F[Historical area and production data] --> G[Yield = production / area]
    G --> H[XGBoost yield regressor]

    E --> I[FastAPI /api/predict]
    H --> I
    I --> J[Next.js dashboard]
```

The API loads these locally generated artifacts:

- `models/xgboost_classifier.pkl`
- `models/label_encoder.pkl`
- `models/yield_xgboost_regressor.pkl`

## Data

### Stage 1: crop classification

The committed modeling dataset is [`data/processed/3129r_merged_from_10000r_and_2200r_28crops.csv`](data/processed/3129r_merged_from_10000r_and_2200r_28crops.csv).

| Property | Value |
|---|---:|
| Rows | 3,129 |
| Crop classes | 28 |
| Training rows | 2,190 |
| Validation rows | 469 |
| Test rows | 470 |
| Split ratio | Approximately 70 / 15 / 15 |

Classifier features:

- `n`, `p`, `k`
- `ph`
- `temperature`
- `rainfall`
- `humidity`

The processing pipeline:

1. Loads the requirements from [`data/metadata/data_contract.json`](data/metadata/data_contract.json).
2. Rejects rows with missing required values; no imputation is performed.
3. Removes rows with duplicate feature vectors.
4. Excludes crop classes with fewer than 20 observations.
5. Creates a SHA-256 feature fingerprint for leakage detection.
6. Performs stratified train/validation/test splitting with `random_state=42`.

The committed splits pass `scripts/validate_pipeline.py`: all required values are present and no feature fingerprint overlaps across the three splits.

### Stage 2: yield regression

The yield model uses [`data/raw/candidate_sources/246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv`](data/raw/candidate_sources/246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv).

| Property | Value |
|---|---:|
| Raw rows | 246,091 |
| Crop categories | 124 |
| Rows with non-numeric production removed | 3,727 |
| Committed test rows | 48,473 |

The target is derived as:

```text
yield = production / area
```

Categorical features are one-hot encoded: `crop_names`, `season_names`, `soil_type`, and `state_names`. Numerical features are standardized: `N`, `P`, `K`, `temperature`, `precipitation`, `humidity`, `area`, and `wind_speed`.

> [!CAUTION]
> The yield target is highly skewed and the current implementation uses a random split rather than a temporal or geographic holdout. Treat the reported regression performance as experimental.

### Exploratory Data Analysis (EDA)

Charts below are generated directly from the committed datasets using `python scripts/generate_eda_charts.py`.

**Stage 1 — Crop Class Distribution (Stratified 70 / 15 / 15 Splits)**

![Stage 1 Crop Class Distribution](reports/figures/eda_crop_distribution.png)

- **Class imbalance:** 28 classes totaling 3,129 rows — ranging from **34** observations (`castor`) to **206** (`barley`). Stratified splitting keeps proportions balanced across `train` / `val` / `test`.

**Stage 1 — Soil & Weather Feature Correlations and Spread**

![Stage 1 Feature Correlation and Distributions](reports/figures/eda_feature_correlation_and_distributions.png)

- **Strongest correlation:** `P` vs `K` (`r = 0.628`), followed by `N` vs `Rainfall` (`r = 0.44`). Standard scaling is applied inside the modeling pipeline.

**Stage 2 — Historical Yield Target Distribution & Top Crops**

![Stage 2 Yield Distribution](reports/figures/eda_yield_distribution.png)

- **Severe right skew:** Across **238,838** positive-yield records (`105` crop categories), median yield is **1.00**, P95 is **22.86**, and P99 is **83.54** — explaining why raw RMSE (`382.54`) is much larger than MAE (`21.52`).

## Committed classification results

The following metrics come from [`reports/metrics/`](reports/metrics/) and were calculated on the 470-row Stage 1 test set.

| Model | F1 macro | Top-3 accuracy | ROC-AUC OvR | Expected calibration error | Inference ms/sample |
|---|---:|---:|---:|---:|---:|
| Random Forest | 0.7638 | **0.8468** | **0.9673** | **0.0655** | 0.1348 |
| XGBoost | **0.7754** | 0.8298 | 0.9622 | 0.0766 | 0.0342 |
| CatBoost | 0.7475 | 0.8404 | 0.9645 | 0.0725 | **0.0184** |
| LightGBM | Not available | Not available | Not available | Not available | Not available |

No committed `yield_regressor_metrics.json` is available at this revision. Reproduce regression metrics locally with `make train` (which also records Stage 1 & Stage 2 metrics in `models/manifest.json`).

**XGBoost Calibration Curve (Reliability Diagram)**

<p align="center">
  <img src="reports/figures/xgb_calibration_curve.png" alt="XGBoost Calibration Curve" width="640" />
</p>

Additional reliability diagrams: [Random Forest](reports/figures/rf_calibration_curve.png) · [CatBoost](reports/figures/catboost_calibration_curve.png).

## Repository layout

```text
.
├── .github/workflows/ci.yml     # GitHub Actions CI (backend, frontend, Docker)
├── app/                         # FastAPI inference service
├── data/
│   ├── raw/                     # Active candidate datasets
│   ├── interim/                 # Yield regression test split
│   ├── processed/               # Stage 1 modeling dataset & splits
│   └── metadata/                # Data contract, crop-name map, DBML schema
├── docs/                        # Docs, model card, and live UI screenshots (assets/)
├── experiments/                 # Training, evaluation, and tuning scripts
├── frontend/                    # Next.js 16 / React 19 dashboard
├── models/                      # Generated artifacts & manifest.json (gitignored)
├── reports/                     # Committed metrics, figures, and tuning report
├── scripts/                     # Validation, training, and smoke scripts
├── src/                         # Shared modeling and recommendation utilities
├── tests/                       # Automated pytest suite
├── Dockerfile                   # Multi-stage API container
├── docker-compose.yml           # Local API + dashboard orchestration
├── Makefile                     # Standard dev/MLOps commands
├── pyproject.toml               # Project metadata, pytest, and Ruff config
├── requirements*.txt            # Split serving / dev / training dependencies
└── LICENSE                      # MIT License
```

## Getting started

### Prerequisites

- Python 3.10 or newer
- Node.js and npm compatible with Next.js 16

### 1. Create a Python environment

```bash
python -m venv .venv
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies based on what you need:

```bash
python -m pip install --upgrade pip
pip install -r requirements-serving.txt   # lightweight API & XGBoost serving
pip install -r requirements-dev.txt       # serving + pytest, httpx, ruff
pip install -r requirements-train.txt     # serving + optuna, shap, lightgbm, catboost, matplotlib
```

`requirements.txt` delegates to `requirements-serving.txt`. To regenerate the committed EDA charts in `reports/figures/`, install `requirements-train.txt` and run `python scripts/generate_eda_charts.py`.

### Quick Start (Makefile)

```bash
make install    # install serving + dev dependencies
make validate   # check data contract & zero split leakage
make train      # train serving models & write models/manifest.json
make test       # run pytest suite
make lint       # run ruff checks
make serve      # start FastAPI on http://0.0.0.0:8000
```

### Quick Start (Docker Compose)

Train local model artifacts first (`make train`), then launch the containerized API and Next.js dashboard:

```bash
docker compose up --build -d
```

- API health: `http://127.0.0.1:8000/health`
- API readiness: `http://127.0.0.1:8000/ready`
- Model metadata & lineage: `http://127.0.0.1:8000/api/model-info`
- OpenAPI docs: `http://127.0.0.1:8000/docs`
- Dashboard: `http://localhost:3000`

### 2. Validate or rebuild the Stage 1 splits

To validate the committed splits without modifying them:

```bash
python scripts/validate_pipeline.py
```

To rebuild the splits from the committed merged dataset:

```bash
python scripts/audit_and_process.py
python scripts/validate_pipeline.py
```

### 3. Train the baseline models

Train all four crop classifiers and the yield regressor:

```bash
python scripts/train_all.py
```

This creates local `.pkl` artifacts under `models/`. They are intentionally excluded from Git.

Individual training scripts are also available:

```bash
python experiments/02_random_forest_crop_classifier/train.py
python experiments/03_xgboost_crop_classifier/train.py
python experiments/04_lightgbm_crop_classifier/train.py
python experiments/05_catboost_crop_classifier/train.py
python experiments/06_yield_prediction_regression/train.py
```

### 4. Evaluate the models

```bash
python experiments/02_random_forest_crop_classifier/evaluate.py
python experiments/03_xgboost_crop_classifier/evaluate.py
python experiments/04_lightgbm_crop_classifier/evaluate.py
python experiments/05_catboost_crop_classifier/evaluate.py
python experiments/06_yield_prediction_regression/evaluate.py
```

Evaluation scripts write JSON metrics and figures under `reports/`.

### 5. Optional hyperparameter tuning

```bash
python experiments/07_hyperparameter_tuning/run_tuning.py
python experiments/07_hyperparameter_tuning/evaluate_tuned.py
```

Optuna results are written to [`reports/tuning_report.md`](reports/tuning_report.md); tuned classifier artifacts are written to `models/`.

### 6. Start the API

Train the models first, then run:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- OpenAPI documentation: `http://127.0.0.1:8000/docs`
- Prediction endpoint: `POST http://127.0.0.1:8000/api/predict`
- Yield model failures return HTTP 503 rather than a zero-valued prediction.
- Run the automated test suite with `pytest -v` (covers data contract, API endpoints, validation bounds, error handling, and modeling helpers).

### 7. Start the Next.js dashboard

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`. During development, Next.js proxies `/api/*` to `http://127.0.0.1:8000/api/*`.

## API example

Request:

```bash
curl -X POST http://127.0.0.1:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 20.8,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.9,
    "area": 10.5,
    "season_names": "Kharif",
    "soil_type": "Loamy",
    "state_names": "Maharashtra",
    "wind_speed": 2.0
  }'
```

Verified live response (`HTTP 200 OK`, header `X-Process-Time-Ms: 14.64`):

```json
{
  "status": "success",
  "recommendations": [
    {
      "crop": "Rice",
      "confidence": 90.3,
      "estimated_yield_per_ha": 1.67,
      "total_production": 17.56
    },
    {
      "crop": "Jute",
      "confidence": 2.2,
      "estimated_yield_per_ha": 6.69,
      "total_production": 70.22
    },
    {
      "crop": "Maize",
      "confidence": 1.6,
      "estimated_yield_per_ha": 2.17,
      "total_production": 22.79
    }
  ]
}
```

## Known limitations

- A fresh clone cannot serve predictions until local model artifacts are trained (`make train`).
- The API uses the baseline XGBoost classifier; it does not serve an ensemble or a tuned classifier.
- Crop-name normalization is not connected to the training or serving pipelines. Only 17 of the 28 Stage 1 crop names exactly match Stage 2 categories after the API's capitalization step; unknown categories are ignored by the one-hot encoder.
- `crop_mapping_dictionary.json` is a reference asset and is not used by the current API.
- Hybrid soil/moisture rules are incomplete and are not applied by `app/main.py`.
- SHAP explanations are produced only by offline evaluation scripts.
- Pydantic bounds check basic physical validity (e.g. pH 0–14, humidity 0–100, area > 0), but statistical out-of-distribution (OOD) detection is not yet implemented.
- The frontend labels N/P/K as `ppm`, while the data contract describes them as `kg/ha`. Resolve this unit mismatch before real-world use.
- Yield evaluation uses a random holdout and may not measure generalization to unseen years, districts, or states.
- CORS defaults to `http://localhost:3000,http://127.0.0.1:3000` and should be configured explicitly via `ALLOWED_ORIGINS` before deployment.

## Reproducibility and responsible use

- Training and data splits use `random_state=42` where supported.
- Do not compare metrics unless the same committed splits, dependency versions, feature definitions, and units are used.
- Validate recommendations across crop classes, regions, seasons, and realistic operating ranges.
- Retain human review and a safe fallback when model confidence is low or inputs are outside the training distribution.
- Verify the provenance and redistribution terms of every included dataset before research publication or commercial use.

## Documentation

- [`docs/dataset_summary.md`](docs/dataset_summary.md): dataset selection and architecture notes
- [`docs/data_quality_and_performance_analysis.md`](docs/data_quality_and_performance_analysis.md): cleaning and classification-performance analysis
- [`docs/data_expansion_strategy.md`](docs/data_expansion_strategy.md): historical data-expansion strategy
- [`docs/evaluation_and_explainability.md`](docs/evaluation_and_explainability.md): metrics and SHAP methodology
- [`docs/model_card.md`](docs/model_card.md): prototype model card and responsible-use notes

Some documents preserve earlier experimental counts and plans. For the current committed files and serving behavior, treat this README and the executable pipeline as authoritative.

## Contributing

Issues and pull requests are welcome. Keep changes focused, document assumptions and units, add tests for behavior changes, and report metrics from untouched holdout data.

## License

Licensed under the [MIT License](LICENSE). Note that included third-party datasets may carry their own licenses — verify dataset provenance and redistribution terms before publication or commercial use.
