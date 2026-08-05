# Hyperparameter Tuning Report

## Random Forest Classifier (Stage 1)
- **Best Trial F1-Macro (Optuna):** 0.7433
- **Best Params:** {'n_estimators': 212, 'max_depth': 12, 'min_samples_split': 3, 'min_samples_leaf': 1}
- **Validation Accuracy:** 0.6887
- **Validation Precision (Macro):** 0.7819
- **Validation Recall (Macro):** 0.7622
- **Validation F1-Macro:** 0.7661
- **Validation F1-Micro:** 0.6887

## XGBoost Classifier (Stage 1)
- **Best Trial F1-Macro (Optuna):** 0.7457
- **Best Params:** {'n_estimators': 153, 'max_depth': 9, 'learning_rate': 0.016432905526538977, 'subsample': 0.7336872316993559, 'colsample_bytree': 0.8383439562614138}
- **Validation Accuracy:** 0.6908
- **Validation Precision (Macro):** 0.7795
- **Validation Recall (Macro):** 0.7550
- **Validation F1-Macro:** 0.7610
- **Validation F1-Micro:** 0.6908

## LightGBM Classifier (Stage 1)
- **Best Trial F1-Macro (Optuna):** 0.7492
- **Best Params:** {'n_estimators': 134, 'max_depth': 13, 'learning_rate': 0.03363066300453669, 'num_leaves': 80, 'subsample': 0.6387979124538071, 'colsample_bytree': 0.595514540256524}
- **Validation Accuracy:** 0.6844
- **Validation Precision (Macro):** 0.7779
- **Validation Recall (Macro):** 0.7501
- **Validation F1-Macro:** 0.7529
- **Validation F1-Micro:** 0.6844

## CatBoost Classifier (Stage 1)
- **Best Trial F1-Macro (Optuna):** 0.7390
- **Best Params:** {'iterations': 139, 'depth': 8, 'learning_rate': 0.05696382754367435, 'l2_leaf_reg': 0.0036670226428912648}
- **Validation Accuracy:** 0.6546
- **Validation Precision (Macro):** 0.7384
- **Validation Recall (Macro):** 0.7147
- **Validation F1-Macro:** 0.7124
- **Validation F1-Micro:** 0.6546

## XGBoost Regressor Yield Prediction (Stage 2)
- **Best Trial MSE (Optuna):** 141335.1622
- **Best Params:** {'n_estimators': 90, 'max_depth': 5, 'learning_rate': 0.039121646115748206, 'subsample': 0.6595327642189224}
- **Test MAE:** 61.2921
- **Test RMSE:** 384.9385
- **Test R2 Score:** 0.7685

## Evaluation & Best Practices Explanation
### 1. Robustness & Overfitting Prevention
- For the classifiers, we used **Stratified 3-Fold Cross-Validation** during tuning. This ensures that the class distribution remains consistent across folds, reducing variance and yielding a more generalized hyperparameter set than a simple train/val split.
- For the Regressor, given the massive dataset size (246k+), we utilized a Train/Val split. This is standard practice for huge datasets where CV becomes computationally prohibitive while still providing statistical significance due to the law of large numbers.

### 2. Search Strategy (Bayesian Optimization)
- By utilizing **Optuna (TPE Sampler)** rather than Grid Search, we converged on optimal hyperparameters with fewer iterations (20 trials). Optuna learns from previous iterations, spending more time in promising regions of the hyperparameter space.

### 3. Metric Selection
- **Classifiers:** Optimized for **Macro F1-Score**. This inherently treats all crop classes equally, meaning the model is penalized heavily if it performs poorly on even a single minority crop class. This is crucial for agricultural integrity.
- **Regressor:** Optimized for **Mean Squared Error (MSE)** to severely penalize massive errors in yield prediction.
