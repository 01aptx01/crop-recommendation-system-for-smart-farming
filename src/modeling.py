import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer

def get_preprocessing_pipeline(numerical_features):
    """
    Returns a unified Scikit-Learn preprocessing pipeline.
    This ensures that Random Forest, XGBoost, and Neural Network all use the exact same feature scaling.
    """
    # For this model, all 6 features are numerical
    numeric_transformer = Pipeline(steps=[
        ('scaler', StandardScaler())
    ])
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numeric_transformer, numerical_features)
        ],
        remainder='passthrough'
    )
    
    return preprocessor

def expected_calibration_error(y_true, y_proba, n_bins=10):
    import numpy as np
    
    # y_true should be integer labels (0 to num_classes - 1)
    # y_proba is the probability of the predicted class or probabilities array
    # If y_proba is 2D, get the max probability and the predicted class
    
    if len(y_proba.shape) == 2:
        confidences = np.max(y_proba, axis=1)
        predictions = np.argmax(y_proba, axis=1)
    else:
        confidences = y_proba
        predictions = (y_proba >= 0.5).astype(int)
        
    accuracies = predictions == y_true
    
    bin_boundaries = np.linspace(0, 1, n_bins + 1)
    bin_lowers = bin_boundaries[:-1]
    bin_uppers = bin_boundaries[1:]
    
    ece = 0.0
    for bin_lower, bin_upper in zip(bin_lowers, bin_uppers):
        in_bin = (confidences > bin_lower) & (confidences <= bin_upper)
        prop_in_bin = in_bin.mean()
        
        if prop_in_bin > 0:
            accuracy_in_bin = accuracies[in_bin].mean()
            avg_confidence_in_bin = confidences[in_bin].mean()
            ece += np.abs(avg_confidence_in_bin - accuracy_in_bin) * prop_in_bin
            
    return ece

def evaluate_model(y_true, y_pred, y_proba=None, inference_time_ms=None):
    """
    Evaluates the model based on strictly requested metrics:
    - F1-Score (Macro)
    - Top-3 Accuracy
    - Calibration Error (Expected Calibration Error)
    - Inference Time (if provided)
    """
    from sklearn.metrics import f1_score, top_k_accuracy_score
    import numpy as np
    
    metrics = {}
    metrics['f1_macro'] = f1_score(y_true, y_pred, average='macro')
    
    if y_proba is not None:
        try:
            metrics['top_3_accuracy'] = top_k_accuracy_score(y_true, y_proba, k=3)
        except ValueError:
            # Fallback if there are less than 3 classes in the dataset (like our mock data)
            metrics['top_3_accuracy'] = np.nan
            
        metrics['calibration_error'] = expected_calibration_error(y_true, y_proba)
        
    if inference_time_ms is not None:
        metrics['inference_time_ms_per_sample'] = inference_time_ms / len(y_true)
        
    return metrics

def explain_with_shap(model, X_train, X_test, feature_names):
    """
    Generate SHAP values to explain the model's predictions.
    This provides transparency by showing which features drive the decisions.
    
    Args:
        model: Trained model (Tree-based models like RF, XGB, LGBM, CatBoost work best with TreeExplainer).
        X_train: Training data (used as background for some explainers).
        X_test: Test data to explain.
        feature_names: List of feature names.
    """
    import shap
    import matplotlib.pyplot as plt
    
    # Check if the model is tree-based (has feature_importances_) or use TreeExplainer
    try:
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_test)
        
        # Summary Plot
        plt.figure()
        shap.summary_plot(shap_values, X_test, feature_names=feature_names, show=False)
        plt.title("SHAP Summary Plot (Feature Importance & Direction)")
        plt.tight_layout()
        plt.show()
        
        return shap_values
    except Exception as e:
        print(f"Could not use TreeExplainer: {e}")
        print("Falling back to KernelExplainer (this may take a while)...")
        # Use a summary of X_train as background to speed up KernelExplainer
        background = shap.kmeans(X_train, 10)
        explainer = shap.KernelExplainer(model.predict_proba, background)
        shap_values = explainer.shap_values(X_test)
        
        plt.figure()
        shap.summary_plot(shap_values, X_test, feature_names=feature_names, show=False)
        plt.show()
        return shap_values

def get_cv_strategy(n_splits=5):
    """
    Returns a StratifiedKFold cross-validation strategy.
    Use this for model training if you want K-Fold evaluation in addition to the 
    standard 70/15/15 Train/Val/Test split.
    """
    from sklearn.model_selection import StratifiedKFold
    return StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
