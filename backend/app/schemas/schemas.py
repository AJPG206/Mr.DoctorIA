"""
Pydantic schemas for request/response validation
Integrated with DDxPlus open diagnostic dataset
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# ==================== DDxPlus Schemas ====================

class EvidenceResponse(BaseModel):
    """Evidence (symptom/antecedent) response schema"""
    id: int
    evidence_id: str
    name: str
    evidence_type: str  # "symptom" or "antecedent"
    data_type: str  # B, C, M
    question_en: Optional[str] = None
    question_fr: Optional[str] = None
    is_antecedent: bool
    possible_values: Optional[Dict[str, str]] = None
    
    class Config:
        from_attributes = True


class ConditionResponse(BaseModel):
    """Condition/Diagnosis response schema"""
    id: int
    condition_name: str
    condition_name_fr: Optional[str] = None
    icd10_id: Optional[str] = None
    severity: Optional[int] = None
    description: Optional[str] = None
    symptoms: Optional[Dict[str, Any]] = None
    antecedents: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True


class ClinicalCaseResponse(BaseModel):
    """Clinical case response schema"""
    id: int
    case_id: str
    age: int
    gender: str
    race: Optional[str] = None
    ethnicity: Optional[str] = None
    pathology_name: str
    initial_evidence: Optional[str] = None
    differential_diagnosis: List[List[Any]]  # [[diagnosis, probability], ...]
    evidence_ids: List[str]
    data_split: str  # "train", "validation", "test"
    source: str = "ddxplus"
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Traditional Mr.DoctorIA Schemas ====================

class LoginRequest(BaseModel):
    """Sign-in credentials"""
    username: str
    password: str


class PatientBase(BaseModel):
    """Base patient schema"""
    age: Optional[int] = None
    gender: Optional[str] = None
    medical_history: Optional[str] = None

class PatientCreate(PatientBase):
    """Patient creation schema"""
    patient_id: str = Field(
        ..., min_length=1, max_length=50, description="De-identified patient ID"
    )
    age: Optional[int] = Field(default=None, ge=0, le=120)
    gender: Optional[str] = Field(default=None, max_length=10)
    clinical_case_id: Optional[int] = None  # Link to DDxPlus case

class PatientResponse(PatientBase):
    """Patient response schema"""
    id: int
    patient_id: str
    clinical_case_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None  # Empty until the first change
    
    class Config:
        from_attributes = True


class PredictionBase(BaseModel):
    """Base prediction schema"""
    model_name: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    prediction_text: Optional[str] = None


class PredictionRequest(BaseModel):
    """Request schema for making predictions"""
    patient_id: str  # String identifier for patient
    symptoms: List[str]
    age: int = Field(..., ge=0, le=120)
    gender: str = Field(..., pattern="^[MF]$")
    severity: Optional[float] = Field(default=5.0, ge=0.0, le=10.0)
    duration_days: Optional[int] = Field(default=0, ge=0)
    model_name: Optional[str] = Field(default="gradient_boosting")


class PredictionCreate(PredictionBase):
    """Prediction creation schema"""
    patient_id: int
    clinical_case_id: Optional[int] = None
    condition_id: Optional[int] = None
    prediction_data: dict

class PredictionResponse(PredictionBase):
    """Prediction response schema"""
    id: int
    patient_id: int
    clinical_case_id: Optional[int] = None
    condition_id: Optional[int] = None
    prediction_data: dict
    validated_by_clinician: bool
    clinician_notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None  # Empty until the first change
    
    class Config:
        from_attributes = True


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str
    service: str
    version: str
    database: str = "connected"
    dataset: Optional[str] = "ddxplus"


class DatasetStatsResponse(BaseModel):
    """Dataset statistics response"""
    total_evidences: int
    total_conditions: int
    total_clinical_cases: int
    train_cases: int
    validation_cases: int
    test_cases: int
    languages: List[str]
    last_updated: datetime
