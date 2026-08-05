import os
import sys
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

DATA_DIR = ROOT_DIR / "data" / "processed"
MODEL_DIR = ROOT_DIR / "models"
INTERIM_DATA_DIR = ROOT_DIR / "data" / "interim"

def evaluate_classifiers():
    print("--- Stage 1: Classifiers ---")
    val_df = pd.read_csv(DATA_DIR / "val.csv")
    features = ['n', 'p', 'k', 'ph', 'temperature', 'rainfall', 'humidity']
    target = 'label'
    X_val = val_df[features]
    y_val = val_df[target]
    
    le = joblib.load(MODEL_DIR / 'label_encoder.pkl')
    y_val_encoded = le.transform(y_val)
    
    models = ['tuned_random_forest.pkl', 'tuned_xgboost.pkl', 'tuned_lightgbm.pkl', 'tuned_catboost.pkl']
    
    for m in models:
        try:
            model = joblib.load(MODEL_DIR / m)
            preds = model.predict(X_val)
            
            acc = accuracy_score(y_val_encoded, preds)
            prec = precision_score(y_val_encoded, preds, average='macro', zero_division=0)
            rec = recall_score(y_val_encoded, preds, average='macro', zero_division=0)
            f1_mac = f1_score(y_val_encoded, preds, average='macro', zero_division=0)
            f1_mic = f1_score(y_val_encoded, preds, average='micro', zero_division=0)
            
            print(f"\n{m}:")
            print(f"- Accuracy:  {acc:.4f}")
            print(f"- Precision: {prec:.4f}")
            print(f"- Recall:    {rec:.4f}")
            print(f"- F1-Macro:  {f1_mac:.4f}")
            print(f"- F1-Micro:  {f1_mic:.4f}")
        except Exception as e:
            print(f"Could not evaluate {m}: {e}")

def evaluate_regressor():
    print("\n--- Stage 2: Regressor ---")
    try:
        test_df = pd.read_csv(INTERIM_DATA_DIR / "yield_test_data.csv")
        target = 'yield'
        X_test = test_df.drop(columns=[target])
        y_test = test_df[target]
        
        # We don't have a tuned_yield_xgboost_regressor.pkl saved from the previous run because it wasn't explicitly saved after Optuna
        # But we do have yield_xgboost_regressor.pkl from experiment 06.
        # Let's check if it exists.
        model = joblib.load(MODEL_DIR / "yield_xgboost_regressor.pkl")
        preds = model.predict(X_test)
        
        mae = mean_absolute_error(y_test, preds)
        rmse = np.sqrt(mean_squared_error(y_test, preds))
        r2 = r2_score(y_test, preds)
        
        print("\nyield_xgboost_regressor.pkl:")
        print(f"- MAE:   {mae:.4f}")
        print(f"- RMSE:  {rmse:.4f}")
        print(f"- R2:    {r2:.4f}")
    except Exception as e:
        print(f"Could not evaluate Regressor: {e}")

if __name__ == '__main__':
    evaluate_classifiers()
    evaluate_regressor()
