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
        # No symptoms: it must say so, without a diagnosis or a made-up confidence
        assert result["status"] == "insufficient_information"
        assert result["prediction_label"] is None
        assert result["confidence"] is None
    
    def test_symptoms_of_one_request_do_not_leak_into_another(self, prediction_service):
        """The service is shared: nothing may be kept between patients"""
        prediction_service.make_prediction("", {"symptoms": ["no puedo respirar"]})
        result = prediction_service.make_prediction("", {"symptoms": ["me duele la rodilla"]})
        assert result["is_emergency"] is False
    
    def test_without_confidence_it_always_requires_review(self, prediction_service):
        validation = prediction_service.validate_clinical_thresholds({"confidence": None})
        assert validation["is_valid"] is False
        assert validation["requires_review"] is True
    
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
    
    def test_unknown_values_are_not_invented(self):
        result = DataService.preprocess_patient_data({"symptoms": ["tos"]})
        assert result["age"] is None
        assert result["severity"] is None
        assert result["duration_days"] is None
    
    def test_calculate_clinical_metrics(self):
        """Test metrics calculation"""
        metrics = DataService.calculate_clinical_metrics([])
        assert "sensitivity" in metrics
        assert "specificity" in metrics
        assert "ppv" in metrics
        assert "npv" in metrics
