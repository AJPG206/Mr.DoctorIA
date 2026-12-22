"""
Mr.DoctorIA Backend - FastAPI Application
Main entry point for the healthcare automation system
"""

import logging
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import config
from backend.config import (
    ACCESS_TOKEN_EXPIRE_MINUTES, CORS_ORIGINS, ENVIRONMENT, DEBUG
)
from backend.app.database import get_db
from backend.app.schemas.schemas import LoginRequest
from backend.app.utils.encryption import EncryptionError
from backend.app.utils.security import (
    TokenManager,
    authenticate_user,
    get_current_user,
    AuditLogger
)

# Initialize FastAPI app with security settings
app = FastAPI(
    title="Mr.DoctorIA API",
    description="AI-powered Healthcare Automation System",
    version="0.1.0",
    docs_url="/docs" if DEBUG else None,  # Disable docs in production
    redoc_url="/redoc" if DEBUG else None,
    openapi_url="/openapi.json" if DEBUG else None,
)

# CORS middleware with restricted origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in CORS_ORIGINS],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["*"],
)

# ========== PUBLIC ENDPOINTS (NO AUTH REQUIRED) ==========

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for deployment monitoring - NO AUTH REQUIRED"""
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "service": "Mr.DoctorIA Backend",
            "version": "0.1.0",
            "environment": ENVIRONMENT
        }
    )

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information - NO AUTH REQUIRED"""
    return {
        "message": "Welcome to Mr.DoctorIA",
        "documentation": "/docs" if DEBUG else "Documentation disabled in production",
        "api_version": "v1",
        "status": "operational"
    }

# ========== AUTH ENDPOINTS ==========

@app.post("/api/v1/auth/login", tags=["Authentication"])
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    """
    Login endpoint - returns JWT token
    
    Users are created with: python -m backend.scripts.create_user <username>
    """
    if not authenticate_user(db, credentials.username, credentials.password):
        AuditLogger.log_error("unknown", "LOGIN_FAILED", {"username": credentials.username})
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    AuditLogger.log_access(credentials.username, "LOGIN", "authentication")
    
    return {
        "access_token": TokenManager.create_access_token({"sub": credentials.username}),
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

# ========== PUBLIC PREDICTION ENDPOINT (NO AUTH REQUIRED) ==========

# Pydantic model for prediction request
class PredictionRequest(BaseModel):
    symptoms: List[str]
    age: int = 30
    gender: str = "M"
    severity: int = 5

@app.post("/api/v1/predictions/demo", tags=["Predictions"])
async def predict_demo(request: PredictionRequest):
    """
    Make a prediction without authentication - FOR DEMO/TESTING ONLY
    
    Request body:
    {
        "symptoms": ["fiebre", "tos"],
        "age": 35,
        "gender": "M",
        "severity": 7
    }
    """
    try:
        from backend.app.services.ml_service import PredictionService, DataService
        
        # Initialize prediction service
        prediction_service = PredictionService()
        
        # Preprocess patient data
        patient_data = DataService.preprocess_patient_data({
            "age": request.age,
            "gender": request.gender,
            "symptoms": request.symptoms,
            "symptom_severity": request.severity
        })
        
        # Make prediction using best model
        ml_result = prediction_service.make_prediction(
            model_name="best",
            input_data=patient_data,
            patient_id="demo_user"
        )
        
        logger.info(f"Demo prediction: {ml_result.get('prediction_label')} ({ml_result.get('confidence_percentage')}%)")
        
        return ml_result
    
    except Exception as e:
        logger.error(f"Demo prediction error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Prediction error: {str(e)}"
        )

# ========== PROTECTED ENDPOINTS (AUTH REQUIRED) ==========

@app.get("/api/v1/user/profile", tags=["User"])
async def get_user_profile(user_id: str = Depends(get_current_user)):
    """Get current user profile - REQUIRES AUTH"""
    AuditLogger.log_access(user_id, "VIEW_PROFILE", "user")
    
    return {
        "user_id": user_id,
        "message": "Profile data"
    }

# ========== API ROUTERS ==========

from backend.app.routers import patients, predictions, dataset, voice
from backend.app.integrations import whatsapp_router, sms_router

# Include routers with auth protection
app.include_router(patients.router)
app.include_router(predictions.router)
app.include_router(dataset.router)
app.include_router(voice.router)

# Include integrations (some public, some protected)
if whatsapp_router:
    app.include_router(whatsapp_router)
if sms_router:
    app.include_router(sms_router)

# ========== ERROR HANDLERS ==========

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions with proper logging"""
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers
    )

@app.exception_handler(EncryptionError)
async def encryption_exception_handler(request, exc):
    """Patient data cannot be read or written without the right key"""
    logger.error(f"Encryption error: {exc}")
    
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": "Patient data encryption is not configured correctly"}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions - NEVER expose internals"""
    logger.error(f"Unhandled Exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=DEBUG,
        log_level="info"
    )
