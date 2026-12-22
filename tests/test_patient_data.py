"""
Protection and registration of patient data
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import text

from tests.conftest import TEST_PASSWORD, TEST_USER

ROOT = Path(__file__).parent.parent
PATIENT = {
    "patient_id": "P123",
    "age": 47,
    "gender": "F",
    "medical_history": "Diabetes tipo 2",
}
PREDICTION = {
    "patient_id": "P123",
    "symptoms": ["fiebre", "tos"],
    "age": 47,
    "gender": "F",
}


@pytest.fixture
def patient(client, auth):
    response = client.post("/api/v1/patients/", json=PATIENT, headers=auth)
    assert response.status_code == 200, response.text
    return response.json()


class TestAuthentication:
    @pytest.mark.parametrize("method,path", [
        ("GET", "/api/v1/patients/"),
        ("GET", "/api/v1/patients/P123"),
        ("POST", "/api/v1/patients/"),
        ("POST", "/api/v1/predictions/"),
        ("GET", "/api/v1/predictions/1"),
        ("GET", "/api/v1/predictions/patient/P123"),
        ("PATCH", "/api/v1/predictions/1/validate"),
        ("GET", "/api/v1/predictions/metrics/summary"),
        ("GET", "/api/v1/user/profile"),
    ])
    def test_requires_login(self, client, method, path):
        for headers in ({}, {"Authorization": "Bearer invalido"}):
            response = client.request(method, path, headers=headers)
            assert response.status_code == 401
            assert response.headers["WWW-Authenticate"] == "Bearer"

    def test_demo_user_does_not_exist(self, client):
        response = client.post(
            "/api/v1/auth/login", json={"username": "demo", "password": "demo"}
        )
        assert response.status_code == 401

    def test_wrong_password(self, client, user):
        response = client.post(
            "/api/v1/auth/login", json={"username": user, "password": "otra"}
        )
        assert response.status_code == 401

    def test_password_is_not_accepted_in_url(self, client, user):
        """Query strings end up in server logs"""
        response = client.post(
            "/api/v1/auth/login",
            params={"username": TEST_USER, "password": TEST_PASSWORD},
        )
        assert response.status_code == 422

    def test_disabled_user_loses_access(self, client, auth, db_engine):
        with db_engine.begin() as connection:
            connection.execute(text("UPDATE users SET is_active = false"))
        assert client.get("/api/v1/patients/", headers=auth).status_code == 401

    def test_published_secret_key_cannot_sign_tokens(self):
        """The sample key is public, so it must never be the signing key"""
        for key in ("", "your-secret-key-change-in-production"):
            result = run_config(SECRET_KEY=key)
            assert result.returncode == 0, result.stderr
            assert result.stdout.strip() != key
            assert len(result.stdout.strip()) >= 32


def run_config(**env):
    return subprocess.run(
        [sys.executable, "-c", "from backend.config import SECRET_KEY; print(SECRET_KEY)"],
        cwd=ROOT, env={**os.environ, **env}, capture_output=True, text=True,
    )


class TestProductionConfig:
    def test_valid_config_starts(self):
        assert run_config(ENVIRONMENT="production").returncode == 0

    @pytest.mark.parametrize("env", [
        {"SECRET_KEY": "your-secret-key-change-in-production"},
        {"ENCRYPTION_KEY": ""},
        {"ENCRYPTION_KEY": "no-es-una-clave-fernet"},
    ])
    def test_unsafe_config_does_not_start(self, env):
        assert run_config(ENVIRONMENT="production", **env).returncode != 0


class TestPatients:
    def test_create_then_read(self, client, auth, patient):
        assert patient["updated_at"] is None
        for key, value in PATIENT.items():
            assert patient[key] == value

        assert client.get("/api/v1/patients/P123", headers=auth).json() == patient
        assert client.get("/api/v1/patients/", headers=auth).json() == [patient]

    def test_optional_fields_can_be_missing(self, client, auth):
        response = client.post(
            "/api/v1/patients/", json={"patient_id": "P1"}, headers=auth
        )
        assert response.status_code == 200
        assert response.json()["age"] is None

    def test_duplicate(self, client, auth, patient):
        response = client.post("/api/v1/patients/", json=PATIENT, headers=auth)
        assert response.status_code == 400

    @pytest.mark.parametrize("change", [
        {"patient_id": ""}, {"patient_id": "x" * 51}, {"age": -1}, {"age": 400},
    ])
    def test_invalid_input(self, client, auth, change):
        response = client.post(
            "/api/v1/patients/", json={**PATIENT, **change}, headers=auth
        )
        assert response.status_code == 422

    def test_unknown(self, client, auth):
        assert client.get("/api/v1/patients/nadie", headers=auth).status_code == 404


class TestPredictions:
    def test_full_flow_with_text_patient_id(self, client, auth, patient):
        created = client.post("/api/v1/predictions/", json=PREDICTION, headers=auth)
        assert created.status_code == 200, created.text
        prediction_id = created.json()["prediction_id"]

        listed = client.get("/api/v1/predictions/patient/P123", headers=auth)
        assert [p["id"] for p in listed.json()] == [prediction_id]

        validated = client.patch(
            f"/api/v1/predictions/{prediction_id}/validate",
            json={"clinician_notes": "Revisado en consulta"}, headers=auth,
        )
        assert validated.status_code == 200

        detail = client.get(f"/api/v1/predictions/{prediction_id}", headers=auth).json()
        assert detail["patient_id"] == "P123"
        assert detail["validated"] is True
        assert detail["notes"] == "Revisado en consulta"

    def test_validate_without_body(self, client, auth, patient):
        created = client.post("/api/v1/predictions/", json=PREDICTION, headers=auth)
        response = client.patch(
            f"/api/v1/predictions/{created.json()['prediction_id']}/validate", headers=auth
        )
        assert response.status_code == 200

    def test_internal_id_is_not_a_patient_id(self, client, auth, patient):
        """Before, '1' was stored against whichever patient had database id 1"""
        body = {**PREDICTION, "patient_id": str(patient["id"])}
        response = client.post("/api/v1/predictions/", json=body, headers=auth)
        assert response.status_code == 404

    def test_unknown_patient(self, client, auth):
        assert client.post(
            "/api/v1/predictions/", json=PREDICTION, headers=auth
        ).status_code == 404
        assert client.get(
            "/api/v1/predictions/patient/P123", headers=auth
        ).status_code == 404

    def test_errors_do_not_leak_details(self, client, auth, patient, monkeypatch):
        from backend.app.routers import predictions

        def fail(**kwargs):
            raise RuntimeError("dato interno")

        monkeypatch.setattr(predictions.prediction_service, "make_prediction", fail)
        response = client.post("/api/v1/predictions/", json=PREDICTION, headers=auth)
        assert response.status_code == 500
        assert "dato interno" not in response.text


class TestEncryption:
    def test_sensitive_columns_are_unreadable_in_database(
        self, client, auth, patient, db_engine
    ):
        created = client.post("/api/v1/predictions/", json=PREDICTION, headers=auth).json()
        client.patch(
            f"/api/v1/predictions/{created['prediction_id']}/validate",
            json={"clinician_notes": "Nota privada"}, headers=auth,
        )
        with db_engine.connect() as connection:
            rows = [
                *connection.execute(text(
                    "SELECT age, gender, medical_history FROM patients")).one(),
                *connection.execute(text(
                    "SELECT prediction_text, prediction_data, clinician_notes "
                    "FROM predictions")).one(),
            ]
        assert all(value.startswith("enc:v1:") for value in rows)

    def test_nothing_is_stored_without_a_key(self, client, auth, db_engine, monkeypatch):
        from backend.app.utils import encryption

        monkeypatch.setattr(
            encryption, "encryption_manager", encryption.EncryptionManager("")
        )
        response = client.post("/api/v1/patients/", json=PATIENT, headers=auth)
        assert response.status_code == 503
        with db_engine.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM patients")).scalar() == 0

    def test_wrong_key_is_an_error(self, client, auth, patient, monkeypatch):
        from cryptography.fernet import Fernet
        from backend.app.utils import encryption

        monkeypatch.setattr(
            encryption, "encryption_manager",
            encryption.EncryptionManager(Fernet.generate_key().decode()),
        )
        response = client.get("/api/v1/patients/P123", headers=auth)
        assert response.status_code == 503


class TestMetrics:
    def test_no_invented_metrics(self, client, auth, patient):
        client.post("/api/v1/predictions/", json=PREDICTION, headers=auth)
        response = client.get("/api/v1/predictions/metrics/summary", headers=auth)
        metrics = response.json()
        for name in ("sensitivity", "specificity", "ppv", "npv"):
            assert metrics[name] is None
        assert metrics["total_predictions"] == 1
        assert "HIPAA" not in response.text

    def test_api_does_not_claim_certification(self):
        from backend.main import app
        assert "HIPAA" not in app.description


class TestScripts:
    def test_create_user_can_log_in(self, client, monkeypatch):
        from backend.scripts import create_user

        monkeypatch.setattr(create_user, "getpass", lambda prompt: "una-clave-larga")
        assert create_user.main(["nueva"]) == 0
        response = client.post(
            "/api/v1/auth/login", json={"username": "nueva", "password": "una-clave-larga"}
        )
        assert response.status_code == 200

    @pytest.mark.parametrize("password", ["corta", "ñ" * 40])
    def test_create_user_rejects_password(self, db_engine, monkeypatch, password):
        from backend.scripts import create_user

        monkeypatch.setattr(create_user, "getpass", lambda prompt: password)
        assert create_user.main(["nueva"]) == 1

    def test_encrypt_existing_data(self, client, auth, db_engine):
        """Rows written before this change stay readable after the migration"""
        if db_engine.dialect.name != "postgresql":
            pytest.skip("needs TEST_DATABASE_URL pointing to PostgreSQL")
        from backend.scripts import encrypt_existing_data

        with db_engine.begin() as connection:
            for statement in (
                "ALTER TABLE patients ALTER age TYPE integer USING age::integer",
                "ALTER TABLE patients ALTER gender TYPE varchar(10)",
                "ALTER TABLE predictions ALTER prediction_text TYPE varchar(255)",
                "ALTER TABLE predictions ALTER prediction_data TYPE json "
                "USING prediction_data::json",
                "INSERT INTO patients (id, patient_id, age, gender, medical_history) "
                "VALUES (7, 'VIEJO', 60, 'M', 'Asma')",
                "INSERT INTO predictions (patient_id, model_name, prediction_text, "
                "prediction_data, confidence_score) "
                "VALUES (7, 'm', 'Asma', '{\"a\": 1}', 0.5)",
            ):
                connection.execute(text(statement))

        assert encrypt_existing_data.migrate(db_engine) == 2
        assert encrypt_existing_data.migrate(db_engine) == 0  # can be repeated

        old = client.get("/api/v1/patients/VIEJO", headers=auth).json()
        assert (old["age"], old["gender"], old["medical_history"]) == (60, "M", "Asma")
        predictions = client.get("/api/v1/predictions/patient/VIEJO", headers=auth).json()
        assert predictions[0]["diagnosis"] == "Asma"
        with db_engine.connect() as connection:
            stored = connection.execute(text("SELECT age FROM patients")).scalar()
        assert stored.startswith("enc:v1:")
