"""
Model Loader - Load trained models from disk

Only real .pkl files are loaded. A missing model is reported as missing, never
replaced by a simulated one. The diagnosis does not use this module: see
backend/app/services/triage.py
"""

import json
import logging
import joblib
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class ModelRepository:
    """
    Load and manage multiple trained models
    Supports ensemble predictions
    """
    
    def __init__(self, models_dir: str = None):
        """Initialize model repository"""
        if models_dir is None:
            models_dir = str(Path(__file__).parent.parent / "trained_models")
        
        self.models_dir = Path(models_dir)
        self.models: Dict[str, Any] = {}
        self.model_metadata: Dict[str, Dict] = {}
        self.best_model = None
        
        # Load training results metadata
        self._load_training_metadata()
    
    def _load_training_metadata(self):
        """Load training results JSON with model metrics"""
        try:
            # Try to load from root first
            metadata_path = Path(__file__).parent.parent.parent / "training_results_phase2.json"
            
            if metadata_path.exists():
                with open(metadata_path, 'r') as f:
                    self.model_metadata = json.load(f)
                logger.info(f"✅ Loaded training metadata from {metadata_path}")
                
                # Log loaded metrics
                for model_name, metrics in self.model_metadata.items():
                    accuracy = metrics.get("test_accuracy", 0)
                    logger.info(f"   {model_name}: test accuracy={accuracy:.2%} (synthetic data)")
        
        except Exception as e:
            logger.warning(f"Could not load training metadata: {str(e)}")
            self.model_metadata = {}
    
    def load_model(self, model_name: str, model_path: Optional[str] = None) -> bool:
        """
        Load a single model from disk
        
        Args:
            model_name: Name of the model (e.g., 'gradient_boosting')
            model_path: Path to model file (optional)
            
        Returns:
            True if loaded successfully
        """
        try:
            if model_path is None:
                model_path = self.models_dir / f"{model_name}.pkl"
            
            if not Path(model_path).exists():
                # Try alternate naming
                model_path = self.models_dir / f"{model_name}_model.pkl"
            
            if Path(model_path).exists():
                # Load real model
                model = joblib.load(model_path)
                self.models[model_name] = model
                logger.info(f"✅ Loaded real model: {model_name}")
                return True
            
            else:
                logger.warning(f"Model not found: {model_name}")
                return False
        
        except Exception as e:
            logger.error(f"❌ Error loading model {model_name}: {str(e)}")
            return False
    
    def load_all_models(self) -> int:
        """
        Load all available models
        
        Returns:
            Number of models successfully loaded
        """
        # Load from training metadata keys
        model_names = [
            "Gradient Boosting",
            "Random Forest",
            "Logistic Regression",
            "diabetes_model"
        ]
        
        loaded = 0
        for model_name in model_names:
            if self.load_model(model_name):
                loaded += 1
        
        logger.info(f"📊 Loaded {loaded}/{len(model_names)} models")
        
        # Set best model by test accuracy
        self._select_best_model()
        
        return loaded
    
    def _select_best_model(self):
        """Select best model by accuracy on data it was not trained on"""
        best_score = 0
        best_name = None
        
        for model_name in self.models.keys():
            metrics = self.model_metadata.get(model_name, {})
            score = metrics.get("test_accuracy", 0)
            
            if score > best_score:
                best_score = score
                best_name = model_name
        
        self.best_model = best_name
        
        if best_name:
            logger.info(f"🏆 Best model: {self.best_model} (test accuracy={best_score:.2%})")
    
    def get_model(self, model_name: str) -> Optional[Any]:
        """Get a specific model"""
        return self.models.get(model_name)
    
    def get_best_model(self) -> Optional[Any]:
        """Get the best performing model"""
        if self.best_model and self.best_model in self.models:
            return self.models[self.best_model]
        return None
    
    def get_best_model_name(self) -> Optional[str]:
        """Get name of best performing model"""
        return self.best_model
    
    def get_model_metrics(self, model_name: str) -> Optional[Dict[str, Any]]:
        """Get training metrics for a model"""
        return self.model_metadata.get(model_name)
    
    def list_models(self) -> Dict[str, Dict[str, Any]]:
        """List all loaded models with metadata"""
        result = {}
        for name in self.models.keys():
            metrics = self.get_model_metrics(name)
            result[name] = {
                "loaded": True,
                "metrics": metrics,
                "is_best": name == self.best_model
            }
        return result


class EnsemblePredictor:
    """
    Make predictions using ensemble of models
    Useful for combining multiple model predictions
    """
    
    def __init__(self, repository: ModelRepository):
        """Initialize ensemble predictor"""
        self.repository = repository
    
    def predict_ensemble(self, features, method: str = "voting") -> Dict[str, Any]:
        """
        Get predictions from all models and combine
        
        Args:
            features: Input features for prediction
            method: 'voting', 'averaging', 'best'
            
        Returns:
            Ensemble prediction result
        """
        predictions = {}
        confidences = []
        
        for model_name, model in self.repository.models.items():
            try:
                pred = model.predict(features)[0]
                prob = model.predict_proba(features)[0]
                confidence = float(max(prob))
                
                predictions[model_name] = {
                    "prediction": int(pred),
                    "confidence": confidence
                }
                confidences.append(confidence)
            except Exception as e:
                logger.warning(f"Error predicting with {model_name}: {str(e)}")
        
        # Combine predictions
        if method == "best" and self.repository.best_model:
            best_pred = predictions.get(self.repository.best_model)
            return {
                "method": "best_model",
                "best_model": self.repository.best_model,
                "prediction": best_pred,
                "all_predictions": predictions
            }
        
        elif method == "voting":
            all_preds = [p["prediction"] for p in predictions.values()]
            if all_preds:
                most_common = max(set(all_preds), key=all_preds.count)
            else:
                most_common = 1
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return {
                "method": "voting",
                "prediction": most_common,
                "confidence": avg_confidence,
                "individual_predictions": predictions
            }
        
        elif method == "averaging":
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return {
                "method": "averaging",
                "confidence": avg_confidence,
                "individual_predictions": predictions
            }
        
        return {"error": f"Unknown ensemble method: {method}"}
