"""
Backend Configuration - Loads from environment variables
NEVER hardcode secrets here
"""

import logging
import os
import secrets
from cryptography.fernet import Fernet
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load .env file
load_dotenv()

# ========== APP CONFIGURATION ==========
BACKEND_NAME = "Mr.DoctorIA Backend"
BACKEND_VERSION = "0.1.0"
API_VERSION = "v1"

# ========== DATABASE ==========
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost:5432/mr_doctoría_db"
)
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_NAME = os.getenv("DB_NAME", "mr_doctoría_db")
DB_USER = os.getenv("DB_USER", "mr_doctor")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")

# ========== SECURITY ==========
# Sample keys are public in the repository: anyone could sign valid tokens with them
SAMPLE_SECRET_KEYS = {
    "",
    "your-secret-key-change-in-production",
    "dev-secret-key-change-in-production",
}
SECRET_KEY = os.getenv("SECRET_KEY", "")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", "")

# ========== ENVIRONMENT ==========
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ========== PRIVACY ==========
ENABLE_AUDIT_LOG = os.getenv("ENABLE_AUDIT_LOG", "True").lower() == "true"
LOG_SENSITIVE_DATA = os.getenv("LOG_SENSITIVE_DATA", "False").lower() == "true"
REQUIRE_CLINICAL_REVIEW = os.getenv("REQUIRE_CLINICAL_REVIEW", "True").lower() == "true"

# ========== ML MODEL CONFIGURATION ==========
MODEL_BASE_PATH = os.getenv("MODEL_PATH", "ml_models/trained_models")
INFERENCE_BATCH_SIZE = int(os.getenv("INFERENCE_BATCH_SIZE", 32))
INFERENCE_TIMEOUT = int(os.getenv("INFERENCE_TIMEOUT", 300))

# ========== CLINICAL VALIDATION ==========
MIN_MODEL_SENSITIVITY = float(os.getenv("MIN_MODEL_SENSITIVITY", 0.95))
MIN_MODEL_SPECIFICITY = float(os.getenv("MIN_MODEL_SPECIFICITY", 0.95))

# ========== CORS ==========
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:5173"
).split(",")

# ========== VALIDATION ==========
def _is_fernet_key(key: str) -> bool:
    try:
        Fernet(key.encode())
        return True
    except ValueError:
        return False


if ENVIRONMENT == "production":
    _problems = [
        message for is_wrong, message in (
            (SECRET_KEY in SAMPLE_SECRET_KEYS, "SECRET_KEY must be set to a private value"),
            (not _is_fernet_key(ENCRYPTION_KEY), "ENCRYPTION_KEY must be a valid Fernet key"),
            (DEBUG, "DEBUG must be False"),
            (not REQUIRE_CLINICAL_REVIEW, "REQUIRE_CLINICAL_REVIEW must be True"),
        ) if is_wrong
    ]
    if _problems:
        raise RuntimeError("Unsafe production configuration: " + "; ".join(_problems))
elif SECRET_KEY in SAMPLE_SECRET_KEYS:
    SECRET_KEY = secrets.token_urlsafe(32)
    logger.warning(
        "SECRET_KEY is not set: using a temporary one, sessions end when the server restarts"
    )
