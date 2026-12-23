import os
import sys
import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, r2_score

# Setup paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

RAW_DATA_PATH = ROOT_DIR / "data" / "raw" / "candidate_sources" / "246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv"
MODEL_DIR = ROOT_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)
INTERIM_DATA_DIR = ROOT_DIR / "data" / "interim"

def train_yield_regressor():
    print("="*50)
    print("Training Stage 2 Regressor: XGBoost Yield Predictor")
    print("="*50)

    # 1. Load Data
    print(f"Loading data from {RAW_DATA_PATH}...")
    df = pd.read_csv(RAW_DATA_PATH)
    
    # 2. Preprocess Data
    # Convert 'production' and 'area' to numeric, forcing errors to NaN
    df['production'] = pd.to_numeric(df['production'], errors='coerce')
    df['area'] = pd.to_numeric(df['area'], errors='coerce')
    
    # Drop rows with NaN
    df = df.dropna()
    
    # Calculate yield (production per area)
    # Filter out rows where area is 0 to avoid division by zero
    df = df[df['area'] > 0]
    df['yield'] = df['production'] / df['area']
    
    # Define features and target.
    # Note: 'production' is dropped to prevent data leakage since yield ~ production/area
    target = 'yield'
    categorical_features = ['crop_names', 'season_names', 'soil_type', 'state_names']
    numerical_features = ['N', 'P', 'K', 'temperature', 'precipitation', 'humidity', 'area', 'wind_speed']
    
    X = df[categorical_features + numerical_features]
    y = df[target]

    # Split Data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 3. Build Pipeline
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numerical_features),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
        ])
    
    xgb = XGBRegressor(
        n_estimators=100,
        max_depth=8,
        learning_rate=0.1,
        random_state=42,
        n_jobs=-1
    )
    
    model_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', xgb)
    ])

    # 4. Train Model
    print(f"Fitting XGBoost Regressor on {len(X_train)} samples...")
    model_pipeline.fit(X_train, y_train)
    
    # Evaluate on test set
    y_pred = model_pipeline.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Test MSE: {mse:.4f}")
    print(f"Test R2 Score: {r2:.4f}")

    # 5. Save Model
    model_path = MODEL_DIR / 'yield_xgboost_regressor.pkl'
    joblib.dump(model_pipeline, model_path)
    print(f"Saved Yield Regressor pipeline to {model_path}")
    
    # Save test set for evaluate.py
    test_data = X_test.copy()
    test_data['yield'] = y_test
    test_data.to_csv(INTERIM_DATA_DIR / "yield_test_data.csv", index=False)

if __name__ == "__main__":
    train_yield_regressor()
