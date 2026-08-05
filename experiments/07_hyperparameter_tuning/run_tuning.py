import os
import sys
import pandas as pd
import numpy as np
import optuna
import joblib
from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.metrics import f1_score, mean_squared_error
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

# Classifiers
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier, XGBRegressor
from lightgbm import LGBMClassifier
from catboost import CatBoostClassifier

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from src.modeling import get_preprocessing_pipeline

DATA_DIR = ROOT_DIR / "data" / "processed"
RAW_DATA_PATH = ROOT_DIR / "data" / "raw" / "candidate_sources" / "246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv"
MODEL_DIR = ROOT_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)
REPORTS_DIR = ROOT_DIR / "reports"
REPORT_PATH = REPORTS_DIR / "tuning_report.md"

def get_stage1_data():
    train_df = pd.read_csv(DATA_DIR / "train.csv")
    features = ['n', 'p', 'k', 'ph', 'temperature', 'rainfall', 'humidity']
    target = 'label'
    X = train_df[features]
    y = train_df[target]
    
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    return X, y_encoded, le, features

def get_stage2_data():
    df = pd.read_csv(RAW_DATA_PATH)
    df['production'] = pd.to_numeric(df['production'], errors='coerce')
    df['area'] = pd.to_numeric(df['area'], errors='coerce')
    df = df.dropna()
    df = df[df['area'] > 0]
    df['yield'] = df['production'] / df['area']
    
    categorical_features = ['crop_names', 'season_names', 'soil_type', 'state_names']
    numerical_features = ['N', 'P', 'K', 'temperature', 'precipitation', 'humidity', 'area', 'wind_speed']
    
    X = df[categorical_features + numerical_features]
    y = df['yield']
    
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
    return X_train, y_train, X_val, y_val, categorical_features, numerical_features

def objective_rf(trial, X, y, preprocessor):
    params = {
        'n_estimators': trial.suggest_int('n_estimators', 50, 300),
        'max_depth': trial.suggest_int('max_depth', 5, 30),
        'min_samples_split': trial.suggest_int('min_samples_split', 2, 10),
        'min_samples_leaf': trial.suggest_int('min_samples_leaf', 1, 10),
        'class_weight': 'balanced',
        'random_state': 42,
        'n_jobs': -1
    }
    rf = RandomForestClassifier(**params)
    pipeline = Pipeline([('preprocessor', preprocessor), ('classifier', rf)])
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    scores = cross_val_score(pipeline, X, y, cv=cv, scoring='f1_macro', n_jobs=-1)
    return scores.mean()

def objective_xgb_clf(trial, X, y, preprocessor):
    params = {
        'n_estimators': trial.suggest_int('n_estimators', 50, 300),
        'max_depth': trial.suggest_int('max_depth', 3, 15),
        'learning_rate': trial.suggest_float('learning_rate', 1e-3, 0.3, log=True),
        'subsample': trial.suggest_float('subsample', 0.5, 1.0),
        'colsample_bytree': trial.suggest_float('colsample_bytree', 0.5, 1.0),
        'random_state': 42,
        'n_jobs': -1,
        'objective': 'multi:softmax'
    }
    xgb = XGBClassifier(**params)
    pipeline = Pipeline([('preprocessor', preprocessor), ('classifier', xgb)])
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    scores = cross_val_score(pipeline, X, y, cv=cv, scoring='f1_macro', n_jobs=-1)
    return scores.mean()

def objective_lgbm_clf(trial, X, y, preprocessor):
    params = {
        'n_estimators': trial.suggest_int('n_estimators', 50, 300),
        'max_depth': trial.suggest_int('max_depth', 3, 15),
        'learning_rate': trial.suggest_float('learning_rate', 1e-3, 0.3, log=True),
        'num_leaves': trial.suggest_int('num_leaves', 20, 100),
        'subsample': trial.suggest_float('subsample', 0.5, 1.0),
        'colsample_bytree': trial.suggest_float('colsample_bytree', 0.5, 1.0),
        'random_state': 42,
        'n_jobs': -1
    }
    lgbm = LGBMClassifier(**params, verbose=-1)
    pipeline = Pipeline([('preprocessor', preprocessor), ('classifier', lgbm)])
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    scores = cross_val_score(pipeline, X, y, cv=cv, scoring='f1_macro', n_jobs=-1)
    return scores.mean()

def objective_cat_clf(trial, X, y, preprocessor):
    params = {
        'iterations': trial.suggest_int('iterations', 50, 300),
        'depth': trial.suggest_int('depth', 4, 10),
        'learning_rate': trial.suggest_float('learning_rate', 1e-3, 0.3, log=True),
        'l2_leaf_reg': trial.suggest_float('l2_leaf_reg', 1e-3, 10.0, log=True),
        'random_seed': 42,
        'verbose': False,
        'thread_count': -1
    }
    cat = CatBoostClassifier(**params)
    pipeline = Pipeline([('preprocessor', preprocessor), ('classifier', cat)])
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    scores = cross_val_score(pipeline, X, y, cv=cv, scoring='f1_macro', n_jobs=-1)
    return scores.mean()

def objective_xgb_reg(trial, X_train, y_train, X_val, y_val, preprocessor):
    params = {
        'n_estimators': trial.suggest_int('n_estimators', 50, 200),
        'max_depth': trial.suggest_int('max_depth', 3, 10),
        'learning_rate': trial.suggest_float('learning_rate', 1e-3, 0.3, log=True),
        'subsample': trial.suggest_float('subsample', 0.5, 1.0),
        'random_state': 42,
        'n_jobs': -1
    }
    xgb = XGBRegressor(**params)
    pipeline = Pipeline([('preprocessor', preprocessor), ('regressor', xgb)])
    
    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_val)
    mse = mean_squared_error(y_val, preds)
    return mse

def main():
    report_lines = ["# Hyperparameter Tuning Report\n\n"]
    
    print("Loading Data...")
    X_s1, y_s1, le_s1, s1_features = get_stage1_data()
    X_train_s2, y_train_s2, X_val_s2, y_val_s2, cat_feat, num_feat = get_stage2_data()
    
    preprocessor_s1 = get_preprocessing_pipeline(s1_features)
    preprocessor_s2 = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), num_feat),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat_feat)
        ])
    
    # 1. Random Forest
    print("\n--- Tuning Random Forest ---")
    study_rf = optuna.create_study(direction='maximize')
    study_rf.optimize(lambda trial: objective_rf(trial, X_s1, y_s1, preprocessor_s1), n_trials=20)
    report_lines.append("## Random Forest Classifier (Stage 1)\n")
    report_lines.append(f"- **Best Trial F1-Macro:** {study_rf.best_value:.4f}\n")
    report_lines.append(f"- **Best Params:** {study_rf.best_params}\n\n")
    best_rf = RandomForestClassifier(**study_rf.best_params, class_weight='balanced', random_state=42, n_jobs=-1)
    pipe_rf = Pipeline([('preprocessor', preprocessor_s1), ('classifier', best_rf)])
    pipe_rf.fit(X_s1, y_s1)
    joblib.dump(pipe_rf, MODEL_DIR / 'tuned_random_forest.pkl')

    # 2. XGBoost
    print("\n--- Tuning XGBoost Classifier ---")
    study_xgb = optuna.create_study(direction='maximize')
    study_xgb.optimize(lambda trial: objective_xgb_clf(trial, X_s1, y_s1, preprocessor_s1), n_trials=20)
    report_lines.append("## XGBoost Classifier (Stage 1)\n")
    report_lines.append(f"- **Best Trial F1-Macro:** {study_xgb.best_value:.4f}\n")
    report_lines.append(f"- **Best Params:** {study_xgb.best_params}\n\n")
    best_xgb = XGBClassifier(**study_xgb.best_params, random_state=42, n_jobs=-1, objective='multi:softmax')
    pipe_xgb = Pipeline([('preprocessor', preprocessor_s1), ('classifier', best_xgb)])
    pipe_xgb.fit(X_s1, y_s1)
    joblib.dump(pipe_xgb, MODEL_DIR / 'tuned_xgboost.pkl')

    # 3. LightGBM
    print("\n--- Tuning LightGBM Classifier ---")
    study_lgbm = optuna.create_study(direction='maximize')
    study_lgbm.optimize(lambda trial: objective_lgbm_clf(trial, X_s1, y_s1, preprocessor_s1), n_trials=20)
    report_lines.append("## LightGBM Classifier (Stage 1)\n")
    report_lines.append(f"- **Best Trial F1-Macro:** {study_lgbm.best_value:.4f}\n")
    report_lines.append(f"- **Best Params:** {study_lgbm.best_params}\n\n")
    best_lgbm = LGBMClassifier(**study_lgbm.best_params, random_state=42, n_jobs=-1, verbose=-1)
    pipe_lgbm = Pipeline([('preprocessor', preprocessor_s1), ('classifier', best_lgbm)])
    pipe_lgbm.fit(X_s1, y_s1)
    joblib.dump(pipe_lgbm, MODEL_DIR / 'tuned_lightgbm.pkl')
    
    # 4. CatBoost
    print("\n--- Tuning CatBoost Classifier ---")
    study_cat = optuna.create_study(direction='maximize')
    study_cat.optimize(lambda trial: objective_cat_clf(trial, X_s1, y_s1, preprocessor_s1), n_trials=20)
    report_lines.append("## CatBoost Classifier (Stage 1)\n")
    report_lines.append(f"- **Best Trial F1-Macro:** {study_cat.best_value:.4f}\n")
    report_lines.append(f"- **Best Params:** {study_cat.best_params}\n\n")
    best_cat = CatBoostClassifier(**study_cat.best_params, random_seed=42, verbose=False, thread_count=-1)
    pipe_cat = Pipeline([('preprocessor', preprocessor_s1), ('classifier', best_cat)])
    pipe_cat.fit(X_s1, y_s1)
    joblib.dump(pipe_cat, MODEL_DIR / 'tuned_catboost.pkl')

    # 5. XGBoost Regressor
    print("\n--- Tuning XGBoost Regressor (Yield) ---")
    study_xgb_reg = optuna.create_study(direction='minimize')
    study_xgb_reg.optimize(lambda trial: objective_xgb_reg(trial, X_train_s2, y_train_s2, X_val_s2, y_val_s2, preprocessor_s2), n_trials=20)
    report_lines.append("## XGBoost Regressor Yield Prediction (Stage 2)\n")
    report_lines.append(f"- **Best Trial MSE:** {study_xgb_reg.best_value:.4f}\n")
    report_lines.append(f"- **Best Params:** {study_xgb_reg.best_params}\n\n")
    
    # Explanations according to best practice
    report_lines.append("## Evaluation & Best Practices Explanation\n")
    report_lines.append("### 1. Robustness & Overfitting Prevention\n")
    report_lines.append("- For the classifiers, we used **Stratified 3-Fold Cross-Validation** during tuning. This ensures that the class distribution remains consistent across folds, reducing variance and yielding a more generalized hyperparameter set than a simple train/val split.\n")
    report_lines.append("- For the Regressor, given the massive dataset size (246k+), we utilized a Train/Val split. This is standard practice for huge datasets where CV becomes computationally prohibitive while still providing statistical significance due to the law of large numbers.\n\n")
    report_lines.append("### 2. Search Strategy (Bayesian Optimization)\n")
    report_lines.append("- By utilizing **Optuna (TPE Sampler)** rather than Grid Search, we converged on optimal hyperparameters with fewer iterations (20 trials). Optuna learns from previous iterations, spending more time in promising regions of the hyperparameter space.\n\n")
    report_lines.append("### 3. Metric Selection\n")
    report_lines.append("- **Classifiers:** Optimized for **Macro F1-Score**. This inherently treats all crop classes equally, meaning the model is penalized heavily if it performs poorly on even a single minority crop class. This is crucial for agricultural integrity.\n")
    report_lines.append("- **Regressor:** Optimized for **Mean Squared Error (MSE)** to severely penalize massive errors in yield prediction.\n")

    with open(REPORT_PATH, 'w') as f:
        f.writelines(report_lines)
        
    print(f"\n✅ Tuning Complete! Report saved to {REPORT_PATH}")

if __name__ == '__main__':
    main()
