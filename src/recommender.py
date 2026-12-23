class HybridRecommender:
    def __init__(self, model, label_encoder, top_k=3):
        """
        Initializes the Hybrid Recommender.
        :param model: Trained ML model capable of `predict_proba`.
        :param label_encoder: Encoder to map numerical classes back to crop names.
        :param top_k: Number of recommendations to return (Default: 3).
        """
        self.model = model
        self.label_encoder = label_encoder
        self.top_k = top_k
        
        # Example rule base for compatibility tier. 
        # In reality, this would be loaded from a config or database.
        self.crop_rules = {
            "rice": {"soil_type": ["clay", "clay loam"], "min_moisture": 60},
            "maize": {"soil_type": ["sandy loam", "loam"], "min_moisture": 40},
            # Add other crops...
        }

    def predict(self, features, soil_type=None, moisture=None):
        """
        Predicts top K crops based on ML model and filters them using rules.
        :param features: DataFrame or 2D array of the 6 required features.
        :param soil_type: Categorical soil type.
        :param moisture: Percentage moisture.
        :return: List of recommended crops or a disclaimer.
        """
        # 1. Get predictions from ML Model
        proba = self.model.predict_proba(features)[0]
        
        import numpy as np
        top_k_indices = np.argsort(proba)[::-1][:self.top_k]
        
        raw_recommendations = self.label_encoder.inverse_transform(top_k_indices)
        
        # 2. Apply Rule-based Filtering (Compatibility Tier)
        if not soil_type or moisture is None:
            # If no rule features provided, just return ML predictions with a warning.
            return {
                "recommendations": raw_recommendations.tolist(),
                "warning": "No soil type or moisture provided. Showing unfiltered ML predictions."
            }
            
        filtered_recs = []
        for crop in raw_recommendations:
            if crop in self.crop_rules:
                rules = self.crop_rules[crop]
                # Check rules
                if soil_type.lower() in rules.get("soil_type", []) and moisture >= rules.get("min_moisture", 0):
                    filtered_recs.append(crop)
            else:
                # If we don't have rules for a crop, we might optimistically include it or exclude it.
                # Here we include it but it could be tagged as 'unverified'.
                filtered_recs.append(crop)
                
        # 3. Fail-safe disclaimer
        if len(filtered_recs) == 0:
            return {
                "recommendations": [],
                "disclaimer": "Cannot provide a safe recommendation. The input features combined with the specific soil type and moisture do not match known safe conditions for any crops in our database."
            }
            
        return {
            "recommendations": filtered_recs,
            "status": "success"
        }
