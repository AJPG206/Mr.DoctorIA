"""
Pytest configuration and fixtures
"""

import pytest
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

@pytest.fixture(scope="session")
def test_data():
    """Fixture for test data"""
    return {
        "sample_patient": {
            "patient_id": "TEST001",
            "age": 45,
            "gender": "M",
            "medical_history": "Type 2 Diabetes"
        },
        "sample_prediction": {
            "model_name": "test_model",
            "confidence_score": 0.92,
            "prediction_data": {"diagnosis": "Diabetes"}
        }
    }

@pytest.fixture(autouse=True)
def reset_modules():
    """Reset imported modules before each test"""
    yield
