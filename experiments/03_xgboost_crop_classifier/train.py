import os
import sys
import pandas as pd
import joblib
from pathlib import Path
from xgboost import XGBClassifier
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
    print("Training Stage 1 Classifier: XGBoost")
    print("="*50)

    # 1. Load Data
    train_df = pd.read_csv(DATA_DIR / "train.csv")
    val_df = pd.read_csv(DATA_DIR / "val.csv")

    features = ['n', 'p', 'k', 'ph', 'temperature', 'rainfall', 'humidity']
    target = 'label'

    X_train = train_df[features]
    y_train = train_df[target]
    
    X_val = val_df[features]
    y_val = val_df[target]

    # 2. Encode Labels
    # Use the same encoder if it exists to maintain consistency, else fit a new one
    encoder_path = MODEL_DIR / 'label_encoder.pkl'
    if encoder_path.exists():
        le = joblib.load(encoder_path)
        y_train_encoded = le.transform(y_train)
    else:
        le = LabelEncoder()
        y_train_encoded = le.fit_transform(y_train)
        joblib.dump(le, encoder_path)
        print("Saved new Label Encoder")

    y_val_encoded = le.transform(y_val)

    # 3. Build Pipeline
    preprocessor = get_preprocessing_pipeline(features)
    
    xgb = XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        random_state=42,
        n_jobs=-1,
        use_label_encoder=False,
        eval_metric='mlogloss'
    )
    
    model_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', xgb)
    ])

    # 4. Train Model
    print("Fitting XGBoost Model...")
    model_pipeline.fit(X_train, y_train_encoded)
    
    val_score = model_pipeline.score(X_val, y_val_encoded)
    print(f"Validation Accuracy: {val_score:.4f}")

    # 5. Save Model
    model_path = MODEL_DIR / 'xgboost_classifier.pkl'
    joblib.dump(model_pipeline, model_path)
    print(f"Saved XGBoost pipeline to {model_path}")

if __name__ == "__main__":
    train_model()
