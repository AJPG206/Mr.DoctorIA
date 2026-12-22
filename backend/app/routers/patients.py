"""
Patient endpoints - all of them require authentication
"""


from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.schemas.schemas import PatientCreate, PatientResponse
from backend.app.models.database_models import Patient
from backend.app.utils.encryption import require_encryption
from backend.app.utils.security import AuditLogger, get_current_user


router = APIRouter(
    prefix="/api/v1/patients",
    tags=["Patients"],
    dependencies=[Depends(get_current_user), Depends(require_encryption)],
)

@router.post("/", response_model=PatientResponse)
async def create_patient(
    patient: PatientCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """Create a new patient record"""
    # Check if patient already exists
    existing = db.query(Patient).filter(Patient.patient_id == patient.patient_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Patient already exists")
    
    db_patient = Patient(**patient.model_dump())
    db.add(db_patient)
    try:
        db.commit()
    except IntegrityError:
        # Created by another request meanwhile, or the clinical case does not exist
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Patient already exists or clinical_case_id is not valid"
        )
    db.refresh(db_patient)
    AuditLogger.log_data_access(current_user, patient.patient_id, "CREATE_PATIENT")
    return db_patient

@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: str,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """Get patient information"""
    AuditLogger.log_data_access(current_user, patient_id, "VIEW_PATIENT")
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient

@router.get("/", response_model=list[PatientResponse])
async def list_patients(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """List all patients"""
    AuditLogger.log_access(current_user, "LIST_PATIENTS", "patients")
    return db.query(Patient).order_by(Patient.id).offset(skip).limit(limit).all()
