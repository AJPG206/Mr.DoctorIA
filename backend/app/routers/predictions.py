"""
Prediction endpoints for ML model inference
All endpoints require authentication
"""

from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
import logging

from backend.app.database import get_db
from backend.app.schemas.schemas import PredictionRequest
from backend.app.models.database_models import Patient, Prediction
from backend.app.services.ml_service import PredictionService, DataService
from backend.app.utils.encryption import EncryptionError, require_encryption
from backend.app.utils.security import AuditLogger, get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/predictions",
    tags=["Predictions"],
    dependencies=[Depends(get_current_user), Depends(require_encryption)],
)

# Initialize ML service (singleton)
prediction_service = PredictionService()


def get_patient_or_404(db: Session, patient_id: str) -> Patient:
    """Find a patient by the identifier used in the API, not the database id"""
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    return patient


# ========== PROTECTED ENDPOINTS (ALL REQUIRE AUTH) ==========

@router.post("/", response_model=dict)
async def create_prediction(
    prediction: PredictionRequest,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """
    Create a new prediction using ML models
    REQUIRES: Authentication token and a registered patient
    
    Request body:
    {
        "patient_id": "P123",
        "symptoms": ["fever", "cough"],
        "age": 35,
        "gender": "M",
        "severity": 6,
        "model_name": "gradient_boosting"
    }
    """
    patient = get_patient_or_404(db, prediction.patient_id)
    
    try:
        # Log the prediction attempt
        AuditLogger.log_access(
            current_user,
            "CREATE_PREDICTION",
            "predictions",
            {"patient_id": prediction.patient_id}
        )
        
        # Preprocess patient data
        patient_data = DataService.preprocess_patient_data({
            "age": prediction.age,
            "gender": prediction.gender,
            "symptoms": prediction.symptoms,
            "severity": prediction.severity,
            "duration_days": prediction.duration_days
        })
        
        # Make prediction using ML model
        model_name = prediction.model_name or "gradient_boosting"
        
        ml_result = prediction_service.make_prediction(
            model_name=model_name,
            input_data=patient_data
        )
        
        # Validate clinical thresholds
        validation = prediction_service.validate_clinical_thresholds(ml_result)
        
        # Save to database
        db_prediction = Prediction(
            patient_id=patient.id,
            model_name=model_name,
            prediction_text=ml_result.get("prediction_label", "Unknown"),
            prediction_data=ml_result,
            confidence_score=ml_result.get("confidence", 0),
            validated_by_clinician=False
        )
        
        db.add(db_prediction)
        db.commit()
        db.refresh(db_prediction)
        
        # Log successful prediction
        AuditLogger.log_clinical_prediction(
            current_user,
            prediction.patient_id,
            model_name,
            ml_result.get("confidence", 0),
            ml_result.get("prediction_label", "Unknown")
        )
        
        # Return result with clinical validation
        return {
            "prediction_id": db_prediction.id,
            "patient_id": prediction.patient_id,
            "diagnosis": ml_result.get("prediction_label", "Unknown"),
            "confidence": ml_result.get("confidence_percentage", 0),
            "confidence_score": ml_result.get("confidence", 0),
            "clinical_significance": ml_result.get("clinical_significance", "UNKNOWN"),
            "model_used": model_name,
            "validation": validation,
            "requires_review": validation.get("requires_review", False),
            "created_by": current_user
        }
    
    except EncryptionError:
        raise
    except Exception as e:
        db.rollback()
        AuditLogger.log_error(current_user, type(e).__name__, {"type": "create_prediction"})
        logger.error(f"Prediction error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create prediction"
        )


@router.get("/{prediction_id}", response_model=dict)
async def get_prediction(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """
    Get prediction details
    REQUIRES: Authentication token
    """
    AuditLogger.log_access(
        current_user,
        "VIEW_PREDICTION",
        f"prediction/{prediction_id}"
    )
    
    prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found"
        )
    
    return {
        "id": prediction.id,
        "patient_id": prediction.patient.patient_id,
        "diagnosis": prediction.prediction_text,
        "confidence": prediction.confidence_score,
        "model": prediction.model_name,
        "validated": prediction.validated_by_clinician,
        "created_at": prediction.created_at.isoformat() if prediction.created_at else None,
        "notes": prediction.clinician_notes
    }


@router.get("/patient/{patient_id}")
async def get_patient_predictions(
    patient_id: str,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """
    Get all predictions for a patient
    REQUIRES: Authentication token
    """
    AuditLogger.log_data_access(
        current_user,
        patient_id,
        "VIEW_PREDICTIONS"
    )
    
    patient = get_patient_or_404(db, patient_id)
    predictions = db.query(Prediction).filter(
        Prediction.patient_id == patient.id
    ).order_by(Prediction.id).all()
    
    return [
        {
            "id": p.id,
            "diagnosis": p.prediction_text,
            "confidence": p.confidence_score,
            "model": p.model_name,
            "validated": p.validated_by_clinician,
            "created_at": p.created_at.isoformat() if p.created_at else None
        }
        for p in predictions
    ]


@router.patch("/{prediction_id}/validate")
async def validate_prediction(
    prediction_id: int,
    clinician_notes: Optional[str] = Body(default=None, embed=True),
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """
    Validate prediction by clinician
    REQUIRES: Authentication token
    """
    prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found"
        )
    
    # Log validation
    AuditLogger.log_access(
        current_user,
        "VALIDATE_PREDICTION",
        f"prediction/{prediction_id}",
        {"clinician": current_user}
    )
    
    prediction.validated_by_clinician = True
    if clinician_notes:
        prediction.clinician_notes = clinician_notes
    
    db.commit()
    
    return {
        "status": "Prediction validated",
        "prediction_id": prediction_id,
        "validated_by": current_user,
        "diagnosis": prediction.prediction_text,
        "confidence": prediction.confidence_score
    }


@router.get("/metrics/summary")
async def get_prediction_metrics(
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """
    Get clinical metrics summary
    REQUIRES: Authentication token
    """
    scores = db.query(Prediction.confidence_score).all()
    metrics = DataService.calculate_clinical_metrics([
        {"confidence": score}
        for (score,) in scores
    ])
    
    AuditLogger.log_access(current_user, "VIEW_METRICS", "predictions")
    
    return metrics
