import os
import sys
import pandas as pd
import joblib
import json
from pathlib import Path
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# Setup paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

MODEL_DIR = ROOT_DIR / "models"
INTERIM_DATA_DIR = ROOT_DIR / "data" / "interim"
REPORTS_DIR = ROOT_DIR / "reports"
METRICS_FILE = REPORTS_DIR / "metrics" / "yield_regressor_metrics.json"

def evaluate():
    print("="*50)
    print("Evaluating Stage 2 Regressor: XGBoost Yield Predictor")
    print("="*50)

    # 1. Load Test Data
    test_data_path = INTERIM_DATA_DIR / "yield_test_data.csv"
    if not test_data_path.exists():
        print(f"Test data not found at {test_data_path}. Please run train.py first.")
        return
        
    test_df = pd.read_csv(test_data_path)
    target = 'yield'
    
    X_test = test_df.drop(columns=[target])
    y_test = test_df[target]

    # 2. Load Model
    model_path = MODEL_DIR / 'yield_xgboost_regressor.pkl'
    if not model_path.exists():
        print(f"Model not found at {model_path}.")
        return

    model_pipeline = joblib.load(model_path)

    # 3. Predict
    y_pred = model_pipeline.predict(X_test)

    # 4. Calculate Regression Metrics
    mse = mean_squared_error(y_test, y_pred)
    rmse = mean_squared_error(y_test, y_pred, squared=False)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    metrics = {
        "mse": mse,
        "rmse": rmse,
        "mae": mae,
        "r2_score": r2
    }
    
    print("\n--- Regression Metrics ---")
    for k, v in metrics.items():
        print(f"{k}: {v:.4f}")

    # Save metrics
    with open(METRICS_FILE, 'w') as f:
        json.dump(metrics, f, indent=4)
    print(f"\nSaved metrics to {METRICS_FILE}")

if __name__ == "__main__":
    evaluate()
