"""
Unit tests for ML services
"""

import pytest
import sys
from pathlib import Path

# Add backend to path
backend_path = str(Path(__file__).parent.parent / "backend")
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from app.services.ml_service import PredictionService, DataService

@pytest.fixture
def prediction_service():
    return PredictionService()

@pytest.fixture
def sample_patient_data():
    return {
        "age": 45,
        "gender": "M",
        "blood_glucose": 150,
        "bmi": 28.5
    }

class TestPredictionService:
    def test_make_prediction(self, prediction_service, sample_patient_data):
        """Test prediction generation"""
        result = prediction_service.make_prediction("test_model", sample_patient_data)
        assert "confidence" in result
        assert 0 <= result["confidence"] <= 1
    
    def test_validate_clinical_thresholds(self, prediction_service):
        """Test clinical validation"""
        # High confidence prediction (should be valid or close)
        prediction = {"confidence": 0.96}
        result = prediction_service.validate_clinical_thresholds(prediction)
        assert isinstance(result, dict)
        assert "is_valid" in result
        assert result["is_valid"] == True
        
        # Low confidence prediction (should be invalid)
        prediction = {"confidence": 0.50}
        result = prediction_service.validate_clinical_thresholds(prediction)
        assert isinstance(result, dict)
        assert result["is_valid"] == False
        assert result["requires_review"] == True

class TestDataService:
    def test_preprocess_patient_data(self, sample_patient_data):
        """Test data preprocessing"""
        result = DataService.preprocess_patient_data(sample_patient_data)
        assert isinstance(result, dict)
        assert "age" in result
    
    def test_calculate_clinical_metrics(self):
        """Test metrics calculation"""
        for predictions in ([], [{"confidence": 0.9}]):
            metrics = DataService.calculate_clinical_metrics(predictions)
            # Without confirmed diagnoses these cannot be known
            for name in ("sensitivity", "specificity", "ppv", "npv"):
                assert metrics[name] is None
            assert metrics["total_predictions"] == len(predictions)
    
    def test_average_ignores_unknown_confidence(self):
        metrics = DataService.calculate_clinical_metrics([{"confidence": 0.8}, {"confidence": None}])
        assert metrics["average_confidence"] == 0.8
