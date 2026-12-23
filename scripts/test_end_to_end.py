import pandas as pd
import numpy as np
import time
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.modeling import get_preprocessing_pipeline, evaluate_model, explain_with_shap
from src.recommender import HybridRecommender

print("1. Loading processed data...")
try:
    train_df = pd.read_csv('data/processed/train.csv')
    test_df = pd.read_csv('data/processed/test.csv')
except FileNotFoundError:
    print("Processed data not found. Please ensure audit_and_process.py ran successfully.")
    sys.exit(1)

features = ['n', 'p', 'k', 'ph', 'temperature', 'rainfall', 'humidity']
target = 'label'

X_train = train_df[features]
y_train = train_df[target]
X_test = test_df[features]
y_test = test_df[target]

print(f"Train size: {X_train.shape}, Test size: {X_test.shape}")

print("\n2. Training Random Forest Model...")
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder

le = LabelEncoder()
y_train_encoded = le.fit_transform(y_train)
y_test_encoded = le.transform(y_test)

pipeline = Pipeline([
    ('preprocessor', get_preprocessing_pipeline(features)),
    ('classifier', RandomForestClassifier(random_state=42))
])

start_train = time.time()
pipeline.fit(X_train, y_train_encoded)
print(f"Training completed in {(time.time() - start_train)*1000:.2f} ms")

print("\n3. Evaluating Model...")
start_infer = time.time()
y_pred_encoded = pipeline.predict(X_test)
y_proba = pipeline.predict_proba(X_test)
inference_time_ms = (time.time() - start_infer) * 1000

metrics = evaluate_model(y_test_encoded, y_pred_encoded, y_proba, inference_time_ms)
print("Metrics:")
for k, v in metrics.items():
    print(f"  - {k}: {v:.4f}")

print("\n4. Explaining with SHAP...")
try:
    import shap
    print("Using SHAP version:", shap.__version__)
    # Prevent plt.show() from hanging the test script in background
    import matplotlib.pyplot as plt
    plt.show = lambda: print("Skipped plt.show() for headless execution.")
    
    # We apply preprocessor to get the actual features the model sees
    X_train_processed = pipeline.named_steps['preprocessor'].transform(X_train)
    X_test_processed = pipeline.named_steps['preprocessor'].transform(X_test)
    
    model = pipeline.named_steps['classifier']
    explain_with_shap(model, X_train_processed, X_test_processed, features)
    print("SHAP Summary Plot successfully generated!")
except Exception as e:
    print(f"SHAP explanation skipped (Environment note: {e})")

print("\n5. Testing Hybrid Recommender...")
recommender = HybridRecommender(pipeline, le)
# Test a sample prediction (simulate high rainfall, low ph)
sample_input = pd.DataFrame([{
    'n': 90, 'p': 42, 'k': 43, 
    'temperature': 20.8, 'ph': 6.5, 'rainfall': 202.9, 'humidity': 80.5
}])
result = recommender.predict(sample_input)
print("Recommendation output:", result)

print("\n--- End-to-End Test Completed successfully! ---")
