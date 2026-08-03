import os
import sys
import pandas as pd
import joblib
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.pipeline import Pipeline

# Setup paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from src.modeling import get_preprocessing_pipeline

DATA_DIR = ROOT_DIR / "data" / "processed"
MODEL_DIR = ROOT_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

def train_model():
    print("="*50)
    print("Training Stage 1 Classifier: Random Forest")
    print("="*50)

    # 1. Load Data
    train_df = pd.read_csv(DATA_DIR / "train.csv")
    val_df = pd.read_csv(DATA_DIR / "val.csv") # Used for early stopping / eval if needed

    features = ['N', 'P', 'K', 'ph', 'temperature', 'rainfall', 'humidity']
    target = 'label'

    X_train = train_df[features]
    y_train = train_df[target]
    
    X_val = val_df[features]
    y_val = val_df[target]

    # 2. Encode Labels
    le = LabelEncoder()
    y_train_encoded = le.fit_transform(y_train)
    y_val_encoded = le.transform(y_val)
    
    # Save label encoder for inference
    joblib.dump(le, MODEL_DIR / 'label_encoder.pkl')
    print("Saved Label Encoder to models/label_encoder.pkl")

    # 3. Build Pipeline
    preprocessor = get_preprocessing_pipeline(features)
    
    rf = RandomForestClassifier(
        n_estimators=100, 
        max_depth=15, 
        random_state=42, 
        n_jobs=-1,
        class_weight='balanced'
    )
    
    model_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', rf)
    ])

    # 4. Train Model
    print("Fitting Random Forest Model...")
    model_pipeline.fit(X_train, y_train_encoded)
    
    # Simple validation score
    val_score = model_pipeline.score(X_val, y_val_encoded)
    print(f"Validation Accuracy: {val_score:.4f}")

    # 5. Save Model
    model_path = MODEL_DIR / 'random_forest_classifier.pkl'
    joblib.dump(model_pipeline, model_path)
    print(f"Saved Random Forest pipeline to {model_path}")

if __name__ == "__main__":
    train_model()
