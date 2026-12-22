"""
Security utilities for hashing, JWT management and audit logging
"""

import os
import hashlib
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional, Any, Dict

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from starlette.requests import Request
from jwt import encode, decode, ExpiredSignatureError, InvalidTokenError
from sqlalchemy.orm import Session
import bcrypt

logger = logging.getLogger(__name__)

from backend.config import (
    SECRET_KEY,
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    LOG_SENSITIVE_DATA,
)
from backend.app.database import get_db
from backend.app.models.database_models import User

# ========== PASSWORD HASHING ==========
class PasswordManager:
    """
    Secure password hashing using bcrypt
    Never store plain text passwords
    """

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode(), salt)
        return hashed.decode()

    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verify password against hash"""
        try:
            return bcrypt.checkpw(password.encode(), hashed.encode())
        except Exception as e:
            logger.error(f"Password verification error: {str(e)}")
            return False


# ========== JWT TOKEN MANAGEMENT ==========
class TokenManager:
    """
    JWT token generation and validation
    Handles user authentication for FastAPI endpoints
    """

    @staticmethod
    def create_access_token(
        data: Dict[str, Any],
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create JWT access token
        
        Args:
            data: Payload data to encode in token
            expires_delta: Custom expiration time
            
        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(
                minutes=ACCESS_TOKEN_EXPIRE_MINUTES
            )
        
        to_encode.update({"exp": expire})
        
        try:
            encoded_jwt = encode(
                to_encode,
                SECRET_KEY,
                algorithm=ALGORITHM
            )
            return encoded_jwt
        except Exception as e:
            logger.error(f"Token creation error: {str(e)}")
            raise

    @staticmethod
    def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """
        Verify and decode JWT token
        
        Args:
            token: JWT token to verify
            
        Returns:
            Decoded token payload or None if invalid
        """
        try:
            payload = decode(
                token,
                SECRET_KEY,
                algorithms=[ALGORITHM]
            )
            return payload
        except ExpiredSignatureError:
            logger.warning("Token expired")
            return None
        except InvalidTokenError as e:
            logger.warning(f"Invalid token: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Token verification error: {str(e)}")
            return None


# ========== AUTHENTICATION DEPENDENCIES ==========
async def verify_token(
    request: Request
) -> dict[str, any]:
    """
    Dependency for verifying JWT token in requests
    Add to any endpoint that requires authentication
    
    Usage:
        @app.get("/protected")
        async def protected_endpoint(current_user = Depends(verify_token)):
            return {"user": current_user}
    """
    # Get token from Authorization header
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Extract bearer token
    try:
        scheme, token = auth_header.split()
        if scheme.lower() != "bearer":
            raise ValueError("Invalid auth scheme")
    except (ValueError, IndexError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = TokenManager.verify_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return payload


def authenticate_user(db: Session, username: str, password: str) -> bool:
    """Check credentials against the users table"""
    user = db.query(User).filter(User.username == username, User.is_active).first()
    # Always check a hash, so response time does not reveal which users exist
    password_hash = user.password_hash if user else _UNKNOWN_USER_HASH
    return PasswordManager.verify_password(password, password_hash) and user is not None


_UNKNOWN_USER_HASH = PasswordManager.hash_password("unknown user")


async def get_current_user(
    token_data: Dict[str, Any] = Depends(verify_token),
    db: Session = Depends(get_db)
) -> str:
    """
    Get current username from token. The account must still be active
    
    Usage:
        @app.get("/user/profile")
        async def get_profile(user_id: str = Depends(get_current_user)):
            return {"user_id": user_id}
    """
    user_id = token_data.get("sub")
    if not db.query(User.id).filter(User.username == user_id, User.is_active).first():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user_id


# ========== AUDIT LOGGING ==========
class AuditLogger:
    """
    Audit logging
    Logs all sensitive operations with timestamp and user info
    """

    @staticmethod
    def log_access(user_id: str, action: str, resource: str, details: Optional[Dict] = None):
        """Log user access to resources"""
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "action": action,
            "resource": resource,
            "details": details or {},
        }
        
        if LOG_SENSITIVE_DATA:
            logger.info(f"AUDIT: {log_data}")
        else:
            logger.info(f"AUDIT: {action} by {user_id} on {resource}")

    @staticmethod
    def log_clinical_prediction(
        user_id: str,
        patient_id: str,
        model_name: str,
        confidence: float,
        result: Any
    ):
        """Log clinical prediction with full audit trail"""
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "patient_id": patient_id if LOG_SENSITIVE_DATA else "REDACTED",
            "model": model_name,
            "confidence": confidence,
            "result": result if LOG_SENSITIVE_DATA else "REDACTED",
        }
        
        logger.info(f"CLINICAL_PREDICTION: {log_data}")

    @staticmethod
    def log_data_access(
        user_id: str,
        patient_id: str,
        access_type: str,
        timestamp: Optional[str] = None
    ):
        """Log patient data access for the audit trail"""
        log_data = {
            "timestamp": timestamp or datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "patient_id": patient_id if LOG_SENSITIVE_DATA else "REDACTED",
            "access_type": access_type,
        }
        
        logger.info(f"DATA_ACCESS: {log_data}")

    @staticmethod
    def log_error(user_id: str, error: str, context: Optional[Dict] = None):
        """Log errors while protecting sensitive information"""
        safe_context = {
            k: v for k, v in (context or {}).items()
            if k not in ["password", "token", "secret", "key"]
        }
        
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "error": error,
            "context": safe_context,
        }
        
        logger.error(f"ERROR_LOG: {log_data}")


# ========== ANONYMIZATION ==========
class Anonymizer:
    """Anonymization utilities"""
    
    @staticmethod
    def anonymize_patient_data(patient_data: dict) -> dict:
        """Remove PHI from patient data"""
        sensitive_fields = ['name', 'SSN', 'medical_record_number', 'address', 'phone']
        anonymized = {k: v for k, v in patient_data.items() if k not in sensitive_fields}
        return anonymized
    
    @staticmethod
    def hash_sensitive_data(data: str) -> str:
        """Hash sensitive information"""
        return hashlib.sha256(data.encode()).hexdigest()


# ========== DATA VALIDATION ==========
class DataValidator:
    """Validate data integrity and format"""
    
    @staticmethod
    def validate_patient_id(patient_id: str) -> bool:
        """Validate patient ID format"""
        # De-identified patient IDs should be alphanumeric
        return patient_id.isalnum() and len(patient_id) >= 5
    
    @staticmethod
    def validate_prediction_data(data: dict) -> bool:
        """Validate prediction data format"""
        required_fields = ['model_name', 'confidence_score']
        return all(field in data for field in required_fields)


# ========== UTILITY FUNCTIONS ==========
def anonymize_patient_id(patient_id: str) -> str:
    """
    Anonymize patient ID for logging
    Returns first 4 chars + hash
    """
    if len(patient_id) <= 4:
        return "REDACTED"
    prefix = patient_id[:4]
    hash_suffix = hashlib.sha256(patient_id.encode()).hexdigest()[:4]
    return f"{prefix}***{hash_suffix}"


def mask_email(email: str) -> str:
    """Mask email for secure logging"""
    parts = email.split("@")
    if len(parts) == 2:
        username = parts[0]
        domain = parts[1]
        masked_username = username[0] + "*" * (len(username) - 2) + username[-1]
        return f"{masked_username}@{domain}"
    return "REDACTED"
