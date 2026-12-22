"""
Pytest configuration and fixtures

The API tests use SQLite unless TEST_DATABASE_URL points to a disposable
PostgreSQL database. Its tables are dropped and recreated for every test.
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest
from cryptography.fernet import Fernet

# These must be set before any backend module is imported.
_tmp_dir = tempfile.mkdtemp(prefix="mrdoctoria-tests-")
os.environ["DATABASE_URL"] = (
    os.environ.get("TEST_DATABASE_URL") or f"sqlite:///{_tmp_dir}/test.db"
)
os.environ["ENVIRONMENT"] = "development"
os.environ["SECRET_KEY"] = "only-for-tests-" + "x" * 32
os.environ["ENCRYPTION_KEY"] = Fernet.generate_key().decode()
os.environ["LOG_SENSITIVE_DATA"] = "false"

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

TEST_USER = "dra.prueba"
TEST_PASSWORD = "clave-solo-de-prueba"


@pytest.fixture
def db_engine():
    """Engine with freshly created tables"""
    from backend.app.database import Base, engine
    from backend.app.models import database_models  # noqa: F401 - registers tables

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)


@pytest.fixture
def client(db_engine):
    """API client without credentials"""
    from fastapi.testclient import TestClient
    from backend.main import app

    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture
def user(db_engine):
    """A registered, active user"""
    from backend.app.database import SessionLocal
    from backend.app.models.database_models import User
    from backend.app.utils.security import PasswordManager

    with SessionLocal() as db:
        db.add(User(
            username=TEST_USER,
            password_hash=PasswordManager.hash_password(TEST_PASSWORD),
        ))
        db.commit()
    return TEST_USER


@pytest.fixture
def auth(client, user):
    """Authorization header obtained through the real login"""
    response = client.post(
        "/api/v1/auth/login",
        json={"username": TEST_USER, "password": TEST_PASSWORD},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
