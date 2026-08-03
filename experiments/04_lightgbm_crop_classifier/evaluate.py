import os
import sys
import pandas as pd
import joblib
import time
import json
from pathlib import Path
from sklearn.metrics import classification_report

# Setup paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from src.modeling import evaluate_model, explain_with_shap

DATA_DIR = ROOT_DIR / "data" / "processed"
MODEL_DIR = ROOT_DIR / "models"
METRICS_FILE = MODEL_DIR / "lightgbm_metrics.json"

def evaluate():
    print("="*50)
    print("Evaluating Stage 1 Classifier: LightGBM")
    print("="*50)

    # 1. Load Test Data
    test_df = pd.read_csv(DATA_DIR / "test.csv")
    features = ['N', 'P', 'K', 'ph', 'temperature', 'rainfall', 'humidity']
    target = 'label'

    X_test = test_df[features]
    y_test = test_df[target]

    # 2. Load Model and Encoder
    model_path = MODEL_DIR / 'lightgbm_classifier.pkl'
    encoder_path = MODEL_DIR / 'label_encoder.pkl'
    
    if not model_path.exists():
        print(f"Model not found at {model_path}. Please run train.py first.")
        return

    model_pipeline = joblib.load(model_path)
    le = joblib.load(encoder_path)
    
    y_test_encoded = le.transform(y_test)

    # 3. Predict and time inference
    start_time = time.time()
    
    # Fix for LightGBM access violation on Windows: use contiguous numpy array
    import numpy as np
    X_test_arr = np.ascontiguousarray(X_test.to_numpy())
    X_test_df = pd.DataFrame(X_test_arr, columns=features)
    
    y_pred_encoded = model_pipeline.predict(X_test_df)
    y_proba = model_pipeline.predict_proba(X_test_df)
    inference_time_ms = (time.time() - start_time) * 1000

    # 4. Calculate Custom Metrics
    metrics = evaluate_model(y_test_encoded, y_pred_encoded, y_proba, inference_time_ms)
    
    print("\n--- Evaluation Metrics ---")
    for k, v in metrics.items():
        print(f"{k}: {v:.4f}")
        
    print("\n--- Classification Report ---")
    y_pred_labels = le.inverse_transform(y_pred_encoded)
    print(classification_report(y_test, y_pred_labels))

    # Save metrics
    with open(METRICS_FILE, 'w') as f:
        json.dump(metrics, f, indent=4)
    print(f"\nSaved metrics to {METRICS_FILE}")

    # 5. SHAP Explainability
    print("\n--- Generating SHAP Explanations ---")
    preprocessor = model_pipeline.named_steps['preprocessor']
    classifier = model_pipeline.named_steps['classifier']
    
    X_test_transformed = preprocessor.transform(X_test_df)
    
    try:
        import matplotlib
        matplotlib.use('Agg')
        explain_with_shap(classifier, None, X_test_transformed, features)
        import matplotlib.pyplot as plt
        shap_plot_path = MODEL_DIR / "lgbm_shap_summary.png"
        plt.savefig(shap_plot_path)
        print(f"Saved SHAP summary plot to {shap_plot_path}")
    except Exception as e:
        print(f"SHAP explanation failed (likely missing DLL in windows env): {e}")

if __name__ == "__main__":
    evaluate()
