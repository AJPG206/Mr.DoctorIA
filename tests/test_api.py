"""
Integration tests for API endpoints
"""

import pytest
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# Add backend to path
backend_path = str(Path(__file__).parent.parent / "backend")
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)
from main import app

client = TestClient(app)

class TestHealthEndpoint:
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

class TestRootEndpoint:
    def test_root(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()

class TestDemoPrediction:
    URL = "/api/v1/predictions/demo"
    
    def post(self, text, **patient):
        return client.post(self.URL, json={"symptoms": [text], **patient})
    
    @pytest.mark.parametrize("text", ["dolor en el pecho y me falta el aire", "No puedo respirar"])
    def test_emergency(self, text):
        body = self.post(text).json()
        assert body["status"] == "emergency"
        assert body["prediction_label"] is None
        assert "123" in body["message"]
    
    def test_same_input_same_response(self):
        responses = [self.post("Me duele la cabeza", age=30, severity=5).json() for _ in range(20)]
        assert all(response == responses[0] for response in responses)
        assert responses[0]["status"] == "insufficient_information"
        assert responses[0]["confidence"] is None
    
    def test_severity_and_age_reach_the_triage(self):
        assert self.post("Me duele la cabeza", severity=10).json()["triage_level"] == "emergency"
        assert self.post("tengo fiebre", age=0).json()["triage_level"] == "emergency"
    
    @pytest.mark.parametrize("patient", [{"age": -1}, {"age": 200}, {"severity": 11}])
    def test_impossible_values_are_rejected(self, patient):
        assert self.post("tos", **patient).status_code == 422


class BrokenSession:
    """Database that fails on commit"""
    def add(self, item):
        pass
    
    def commit(self):
        raise RuntimeError("database down")
    
    def rollback(self):
        pass


class TestAuthenticatedPrediction:
    @pytest.fixture(autouse=True)
    def broken_database(self):
        from backend.app.database import get_db
        from backend.app.utils.security import get_current_user
        app.dependency_overrides[get_db] = BrokenSession
        app.dependency_overrides[get_current_user] = lambda: "tester"
        yield
        app.dependency_overrides.clear()
    
    def post(self, text):
        return client.post("/api/v1/predictions/", json={
            "patient_id": "1", "symptoms": [text], "age": 40, "gender": "F"
        })
    
    def test_emergency_is_reported_even_if_it_cannot_be_saved(self):
        response = self.post("me duele el pecho")
        assert response.status_code == 200
        assert response.json()["is_emergency"] is True
        assert response.json()["prediction_id"] is None
        assert response.json()["diagnosis"] is None
    
    def test_other_results_are_not_reported_as_saved(self):
        assert self.post("tos con flema").status_code == 500
