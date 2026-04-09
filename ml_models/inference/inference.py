"""
ML Model Inference Pipeline
Load and use trained models for predictions
"""

import numpy as np
import joblib
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InferenceEngine:
    """Handle model inference and predictions"""
    
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self.load_model()
    
    def load_model(self):
        """Load trained model and scaler"""
        try:
            self.model = joblib.load(self.model_path)
            logger.info(f"Model loaded from {self.model_path}")
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise
    
    def preprocess_input(self, input_data: Dict[str, Any]) -> np.ndarray:
        """Preprocess input for inference"""
        # Extract features in the same order as training
        features = np.array([
            input_data.get('feature_1', 0),
            input_data.get('feature_2', 0),
            input_data.get('feature_3', 0),
            input_data.get('feature_4', 0)
        ])
        return features.reshape(1, -1)
    
    def predict(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Make prediction"""
        try:
            X = self.preprocess_input(input_data)
            prediction = self.model.predict(X)[0]
            prediction_proba = self.model.predict_proba(X)[0]
            
            result = {
                "prediction": int(prediction),
                "confidence": float(max(prediction_proba)),
                "probabilities": {
                    "class_0": float(prediction_proba[0]),
                    "class_1": float(prediction_proba[1])
                }
            }
            
            logger.info(f"Prediction made: {result}")
            return result
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            raise

# Example usage
if __name__ == "__main__":
    # engine = InferenceEngine("models/trained_model.pkl")
    # result = engine.predict({"feature_1": 1.5, "feature_2": 2.3})
    logger.info("Inference pipeline ready for use")
