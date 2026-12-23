# Model Card for Crop Recommendation System (Prototype)

## Model Details
- **Model Type:** [e.g., XGBoost Classifier, Random Forest, LightGBM, CatBoost]
- **Model Version:** V1 Prototype
- **Intended Use:** Recommend suitable crops based on soil nutrient levels, pH, temperature, and rainfall.

## Factors
- **Inputs used for training:**
  - N (Nitrogen ratio, kg/ha)
  - P (Phosphorous ratio, kg/ha)
  - K (Potassium ratio, kg/ha)
  - Temperature (Celsius)
  - pH (pH scale)
  - Rainfall (mm)
- **Inputs used for post-processing filtering (Hybrid Logic):**
  - Soil Type (Categorical)
  - Moisture (Percentage)

## Metrics
- **Primary Metric:** F1-Score (Macro-average to ensure minority crops are predicted accurately).
- **Secondary Metric:** Top-3 Accuracy (Since the model outputs 3 recommendations, we measure if the ground truth is in the top 3).
- **Calibration Error:** Ensure the model's confidence scores align with the actual probability of correct predictions.

## Training Data
- Data was rigorously audited according to `data_contract.json`. No data imputation was performed.
- Duplicate rows were removed and feature fingerprints were generated to prevent data leakage during train/validation/test splits.

## Test Data
- 15% of the data was completely sealed for the final evaluation and was NEVER used during hyperparameter tuning or feature selection.

## Quantitative Analyses
- **F1-Score:** [To be filled]
- **Top-3 Accuracy:** [To be filled]
- **Calibration Error:** [To be filled]
- **Inference Time (ms/sample):** [To be filled]

## Explainability (SHAP)
- The models utilize **SHAP (SHapley Additive exPlanations)** to ensure AI transparency. 
- A Summary Plot will be generated for the final model to demonstrate which factors (e.g., Nitrogen, pH, Rainfall) most heavily influence specific crop recommendations. This guarantees the model relies on agronomic logic rather than arbitrary correlations.

## Ethical Considerations & Disclaimers
- **Strictly a Prototype:** This model is for demonstrative purposes and should not be used as the sole decision-maker for real-world agricultural investments without consultation from agronomy experts.
- **No PII:** The model does not use or log Personally Identifiable Information or exact geolocation of farms.
- **Fail-safe mechanism:** If inputs fall outside expected bounds or if post-processing rules (soil type, moisture) contradict the ML prediction, the system will return a disclaimer that it cannot provide a safe recommendation.
