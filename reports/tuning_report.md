# Hyperparameter Tuning Report

## Random Forest Classifier (Stage 1)
- **Best Trial F1-Macro:** 0.7417
- **Best Params:** {'n_estimators': 144, 'max_depth': 15, 'min_samples_split': 2, 'min_samples_leaf': 1}

## XGBoost Classifier (Stage 1)
- **Best Trial F1-Macro:** 0.7445
- **Best Params:** {'n_estimators': 216, 'max_depth': 8, 'learning_rate': 0.02551712909460844, 'subsample': 0.5053525411427442, 'colsample_bytree': 0.6449253873727046}

## LightGBM Classifier (Stage 1)
- **Best Trial F1-Macro:** 0.7505
- **Best Params:** {'n_estimators': 180, 'max_depth': 9, 'learning_rate': 0.012761077114932197, 'num_leaves': 50, 'subsample': 0.8151050429619877, 'colsample_bytree': 0.7444911874746635}

## CatBoost Classifier (Stage 1)
- **Best Trial F1-Macro:** 0.7419
- **Best Params:** {'iterations': 261, 'depth': 4, 'learning_rate': 0.22111064162997354, 'l2_leaf_reg': 0.005610645094425277}

## XGBoost Regressor Yield Prediction (Stage 2)
- **Best Trial MSE:** 122095.7794
- **Best Params:** {'n_estimators': 199, 'max_depth': 4, 'learning_rate': 0.03571227019966859, 'subsample': 0.8829520897587871}

## Evaluation & Best Practices Explanation
### 1. Robustness & Overfitting Prevention
- For the classifiers, we used **Stratified 3-Fold Cross-Validation** during tuning. This ensures that the class distribution remains consistent across folds, reducing variance and yielding a more generalized hyperparameter set than a simple train/val split.
- For the Regressor, given the massive dataset size (246k+), we utilized a Train/Val split. This is standard practice for huge datasets where CV becomes computationally prohibitive while still providing statistical significance due to the law of large numbers.

### 2. Search Strategy (Bayesian Optimization)
- By utilizing **Optuna (TPE Sampler)** rather than Grid Search, we converged on optimal hyperparameters with fewer iterations (20 trials). Optuna learns from previous iterations, spending more time in promising regions of the hyperparameter space.

### 3. Metric Selection
- **Classifiers:** Optimized for **Macro F1-Score**. This inherently treats all crop classes equally, meaning the model is penalized heavily if it performs poorly on even a single minority crop class. This is crucial for agricultural integrity.
- **Regressor:** Optimized for **Mean Squared Error (MSE)** to severely penalize massive errors in yield prediction.
