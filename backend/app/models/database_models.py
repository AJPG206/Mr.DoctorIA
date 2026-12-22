"""
Database models for Mr.DoctorIA
Integrated with DDxPlus - Open Diagnostic Dataset
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float, ForeignKey, JSON, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.app.database import Base
from backend.app.utils.encryption import Encrypted

# ==================== DDxPlus Models ====================

class Evidence(Base):
    """Clinical evidence (symptoms, antecedents) from DDxPlus"""
    __tablename__ = "evidences"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True)
    evidence_id = Column(String(50), unique=True, nullable=False)  # E_130, E_48, etc.
    name = Column(String(255), nullable=False)
    evidence_type = Column(String(50))  # "symptom" or "antecedent"
    data_type = Column(String(10))  # B=binary, C=categorical, M=multi-choice
    question_en = Column(Text)
    question_fr = Column(Text)
    is_antecedent = Column(Boolean, default=False)
    possible_values = Column(JSON)  # {"V_11": "NA", "V_86": "dark", ...}
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    clinical_cases = relationship("ClinicalCase", secondary="case_evidences", back_populates="evidences")


class Condition(Base):
    """Medical condition/diagnosis from DDxPlus"""
    __tablename__ = "conditions"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True)
    condition_name = Column(String(255), unique=True, nullable=False)
    condition_name_fr = Column(String(255))
    icd10_id = Column(String(20))
    severity = Column(Integer)  # 1-5 scale
    description = Column(Text)
    symptoms = Column(JSON)  # {"E_65": {}, "E_63": {}, ...}
    antecedents = Column(JSON)  # {"E_28": {}, "E_204": {}, ...}
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    predictions = relationship("Prediction", back_populates="condition")


class ClinicalCase(Base):
    """Clinical case from DDxPlus dataset"""
    __tablename__ = "clinical_cases"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True)
    case_id = Column(String(100), unique=True, nullable=False)  # From DDxPlus
    age = Column(Integer, nullable=False)
    gender = Column(String(10), nullable=False)  # M, F
    race = Column(String(50))
    ethnicity = Column(String(50))
    
    # Clinical data
    pathology_id = Column(Integer, ForeignKey('conditions.id'))
    pathology_name = Column(String(255))
    initial_evidence = Column(String(50))
    
    # Differential diagnosis (list of [diagnosis, probability])
    differential_diagnosis = Column(JSON)
    
    # Evidence collected
    evidence_ids = Column(JSON)  # ["E_48", "E_50", "E_53", ...]
    
    # Metadata
    data_split = Column(String(20))  # "train", "validation", "test"
    source = Column(String(20), default="ddxplus")  # Source dataset
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    evidences = relationship("Evidence", secondary="case_evidences", back_populates="clinical_cases")
    predictions = relationship("Prediction", back_populates="clinical_case")


class CaseEvidence(Base):
    """Junction table for ClinicalCase-Evidence many-to-many relationship"""
    __tablename__ = "case_evidences"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey('clinical_cases.id'), nullable=False)
    evidence_id = Column(Integer, ForeignKey('evidences.id'), nullable=False)
    value = Column(String(255))  # Value for this evidence (e.g., "V_161" for categorical)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# ==================== Traditional Mr.DoctorIA Models ====================

class User(Base):
    """Person who can sign in. Created with backend/scripts/create_user.py"""
    __tablename__ = "users"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(60), nullable=False)  # bcrypt
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Patient(Base):
    """Patient model - De-identified wrapper for clinical cases"""
    __tablename__ = "patients"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True)
    patient_id = Column(String(50), unique=True, nullable=False)  # De-identified ID
    clinical_case_id = Column(Integer, ForeignKey('clinical_cases.id'))  # Link to DDxPlus case
    age = Column(Encrypted)
    gender = Column(Encrypted)
    medical_history = Column(Encrypted)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    clinical_case = relationship("ClinicalCase")
    predictions = relationship("Prediction", back_populates="patient")


class Prediction(Base):
    """AI Predictions model"""
    __tablename__ = "predictions"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey('patients.id'), nullable=False)
    clinical_case_id = Column(Integer, ForeignKey('clinical_cases.id'))
    condition_id = Column(Integer, ForeignKey('conditions.id'))
    
    model_name = Column(String(100), nullable=False)
    prediction_text = Column(Encrypted)  # Predicted diagnosis
    prediction_data = Column(Encrypted)  # Full prediction data with probabilities
    confidence_score = Column(Float)
    validated_by_clinician = Column(Boolean, default=False)
    clinician_notes = Column(Encrypted)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    patient = relationship("Patient", back_populates="predictions")
    clinical_case = relationship("ClinicalCase", back_populates="predictions")
    condition = relationship("Condition", back_populates="predictions")


class AuditLog(Base):
    """Audit log"""
    __tablename__ = "audit_logs"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True)
    user_id = Column(String(50))
    action = Column(String(100))
    resource = Column(String(100))
    resource_id = Column(Integer)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    details = Column(JSON)
    ip_address = Column(String(50))
    status = Column(String(20))  # success, failure
