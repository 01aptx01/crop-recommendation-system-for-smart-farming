import os
import sys
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# Setup paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = ROOT_DIR / "data" / "raw" / "candidate_sources"

TARGET_CROPS = [
    'apple', 'arecanut', 'banana', 'barley', 'blackgram', 'castor', 
    'chickpea', 'coconut', 'coffee', 'cotton', 'grapes', 'jute', 
    'kidneybeans', 'lentil', 'maize', 'mango', 'mothbeans', 'mungbean', 
    'muskmelon', 'orange', 'papaya', 'pigeonpeas', 'pomegranate', 
    'potato', 'rice', 'sugarcane', 'watermelon', 'wheat'
]

COMMON_FEATURES = ['N', 'P', 'K', 'temperature', 'humidity', 'rainfall']

def clean_crop_name(name):
    if pd.isna(name): return ""
    return str(name).strip().lower().replace(" ", "")

def evaluate_dataset(df, name):
    print(f"\n{'='*50}")
    print(f"Evaluating Dataset: {name}")
    
    if len(df) == 0:
        print("ERROR: Dataset is empty after filtering!")
        return
        
    print(f"Number of samples after filtering 28 crops: {len(df)}")
    
    X = df[COMMON_FEATURES]
    y = df['yield']
    
    # Train test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Pipeline
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), COMMON_FEATURES)
        ])
        
    xgb = XGBRegressor(n_estimators=100, max_depth=8, learning_rate=0.1, random_state=42, n_jobs=-1)
    
    pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('model', xgb)
    ])
    
    # Train
    pipeline.fit(X_train, y_train)
    
    # Predict
    y_pred = pipeline.predict(X_test)
    
    # Metrics
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"MSE:  {mse:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"MAE:  {mae:.4f}")
    print(f"R2:   {r2:.4f}")
    
    # Feature Importance
    importances = pipeline.named_steps['model'].feature_importances_
    print("\nFeature Importances:")
    for feat, imp in zip(COMMON_FEATURES, importances):
        print(f"  - {feat}: {imp:.4f}")
    print(f"{'='*50}")

def main():
    # 1. 10k Dataset
    print("Loading 10k Dataset...")
    df_10k = pd.read_csv(DATA_DIR / "10000r_label_n_p_k_ph_temperature_rainfall_humidity_soil_moisture_yield.csv")
    df_10k['standard_crop'] = df_10k['label'].apply(clean_crop_name)
    df_10k = df_10k[df_10k['standard_crop'].isin(TARGET_CROPS)]
    # Rename features to standard
    df_10k = df_10k.rename(columns={'n': 'N', 'p': 'P', 'k': 'K'})
    df_10k = df_10k.dropna(subset=COMMON_FEATURES + ['yield'])
    evaluate_dataset(df_10k, "10k Dataset (Backup)")
    
    # 2. 19k Dataset
    print("\nLoading 19k Dataset...")
    df_19k = pd.read_csv(DATA_DIR / "19689r_label_n_p_k_ph_temperature_rainfall_humidity_state_area_production_yield.csv")
    df_19k['standard_crop'] = df_19k['label'].apply(clean_crop_name)
    df_19k = df_19k[df_19k['standard_crop'].isin(TARGET_CROPS)]
    # Rename features
    df_19k = df_19k.rename(columns={'n': 'N', 'p': 'P', 'k': 'K'})
    df_19k = df_19k.dropna(subset=COMMON_FEATURES + ['yield'])
    evaluate_dataset(df_19k, "19k Dataset (Primary Candidate)")
    
    # 3. 246k Dataset
    print("\nLoading 246k Dataset...")
    df_246k = pd.read_csv(DATA_DIR / "246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv")
    df_246k['standard_crop'] = df_246k['crop_names'].apply(clean_crop_name)
    
    # Note: some crops in 246k might have slightly different names, but many align with the 28. 
    # Let's filter directly based on cleaned names.
    df_246k = df_246k[df_246k['standard_crop'].isin(TARGET_CROPS)]
    
    # Calculate yield
    df_246k['production'] = pd.to_numeric(df_246k['production'], errors='coerce')
    df_246k['area'] = pd.to_numeric(df_246k['area'], errors='coerce')
    df_246k = df_246k.dropna(subset=['production', 'area'])
    df_246k = df_246k[df_246k['area'] > 0]
    df_246k['yield'] = df_246k['production'] / df_246k['area']
    
    # Rename precipitation to rainfall for common features
    df_246k = df_246k.rename(columns={'precipitation': 'rainfall'})
    df_246k = df_246k.dropna(subset=COMMON_FEATURES + ['yield'])
    
    evaluate_dataset(df_246k, "246k Dataset (Big-Data Candidate)")

if __name__ == "__main__":
    main()
