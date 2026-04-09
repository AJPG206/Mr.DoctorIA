"""
API Routes for DDxPlus dataset
Endpoints: /api/v1/dataset/*
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.schemas.schemas import (
    EvidenceResponse, ConditionResponse, ClinicalCaseResponse, DatasetStatsResponse
)
from backend.app.services.ddxplus_service import DDxPlusService
from backend.app.models.database_models import Evidence, Condition, ClinicalCase

router = APIRouter(
    prefix="/api/v1/dataset",
    tags=["dataset", "ddxplus"]
)


@router.get("/stats", response_model=DatasetStatsResponse)
def get_dataset_stats(db: Session = Depends(get_db)):
    """Get DDxPlus dataset statistics
    
    Returns:
        Dataset statistics (evidences, conditions, clinical cases, etc.)
    """
    stats = DDxPlusService.get_dataset_stats(db)
    
    return DatasetStatsResponse(
        total_evidences=stats['total_evidences'],
        total_conditions=stats['total_conditions'],
        total_clinical_cases=stats['total_clinical_cases'],
        train_cases=stats['train_cases'],
        validation_cases=stats['validation_cases'],
        test_cases=stats['test_cases'],
        languages=stats['languages'],
        last_updated=None
    )


@router.get("/clinical-case")
def get_random_clinical_case(
    data_split: str = Query("train", description="Data split: train, validation, or test"),
    db: Session = Depends(get_db)
):
    """Get a random clinical case from the dataset
    
    Args:
        data_split: Which dataset to select from (train, validation, test)
        
    Returns:
        Random clinical case with symptoms and differential diagnosis
    """
    case = DDxPlusService.get_random_clinical_case(db, data_split=data_split)
    
    if not case:
        raise HTTPException(
            status_code=404,
            detail=f"No clinical cases found for split '{data_split}'"
        )
    
    return case


@router.get("/evidences", response_model=list[EvidenceResponse])
def get_evidences(
    evidence_type: str = Query(None, description="Filter by type: symptom or antecedent"),
    data_type: str = Query(None, description="Filter by data type: B (binary), C (categorical), M (multi-choice)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Get all evidences (symptoms and antecedents)
    
    Args:
        evidence_type: Filter by type
        data_type: Filter by data type
        skip: Number of records to skip
        limit: Number of records to return
        
    Returns:
        List of evidences with questions and possible values
    """
    query = db.query(Evidence)
    
    if evidence_type:
        query = query.filter(Evidence.evidence_type == evidence_type)
    
    if data_type:
        query = query.filter(Evidence.data_type == data_type)
    
    evidences = query.offset(skip).limit(limit).all()
    return evidences


@router.get("/evidences/{evidence_id}", response_model=EvidenceResponse)
def get_evidence_by_id(
    evidence_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific evidence by ID
    
    Args:
        evidence_id: Evidence ID (e.g., 'E_130')
        
    Returns:
        Evidence details with questions and values
    """
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    
    if not evidence:
        raise HTTPException(
            status_code=404,
            detail=f"Evidence '{evidence_id}' not found"
        )
    
    return evidence


@router.get("/conditions", response_model=list[ConditionResponse])
def get_conditions(
    min_severity: int = Query(None, ge=1, le=5, description="Minimum severity level"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Get all medical conditions (diseases/diagnoses)
    
    Args:
        min_severity: Filter by minimum severity
        skip: Number of records to skip
        limit: Number of records to return
        
    Returns:
        List of conditions with ICD10 codes and associated symptoms
    """
    query = db.query(Condition)
    
    if min_severity:
        query = query.filter(Condition.severity >= min_severity)
    
    conditions = query.offset(skip).limit(limit).all()
    return conditions


@router.get("/conditions/{condition_id}", response_model=ConditionResponse)
def get_condition_by_id(
    condition_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific condition by ID
    
    Args:
        condition_id: Condition database ID
        
    Returns:
        Condition details with symptoms and antecedents
    """
    condition = db.query(Condition).filter(Condition.id == condition_id).first()
    
    if not condition:
        raise HTTPException(
            status_code=404,
            detail=f"Condition with ID {condition_id} not found"
        )
    
    return condition


@router.get("/conditions/by-name/{condition_name}", response_model=ConditionResponse)
def get_condition_by_name(
    condition_name: str,
    db: Session = Depends(get_db)
):
    """Get condition by name
    
    Args:
        condition_name: Name of the condition
        
    Returns:
        Condition details
    """
    condition = db.query(Condition).filter(
        Condition.condition_name == condition_name
    ).first()
    
    if not condition:
        raise HTTPException(
            status_code=404,
            detail=f"Condition '{condition_name}' not found"
        )
    
    return condition


@router.get("/clinical-cases", response_model=list[ClinicalCaseResponse])
def get_clinical_cases(
    data_split: str = Query("train", description="Data split: train, validation, or test"),
    age_min: int = Query(None, ge=0, le=120),
    age_max: int = Query(None, ge=0, le=120),
    gender: str = Query(None, description="M or F"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Get clinical cases from the dataset
    
    Args:
        data_split: Which dataset (train, validation, test)
        age_min: Minimum patient age
        age_max: Maximum patient age
        gender: Patient gender filter
        skip: Number to skip
        limit: Number to return
        
    Returns:
        List of clinical cases with symptoms and differential diagnosis
    """
    query = db.query(ClinicalCase).filter(ClinicalCase.data_split == data_split)
    
    if age_min is not None:
        query = query.filter(ClinicalCase.age >= age_min)
    
    if age_max is not None:
        query = query.filter(ClinicalCase.age <= age_max)
    
    if gender:
        query = query.filter(ClinicalCase.gender == gender)
    
    cases = query.offset(skip).limit(limit).all()
    return cases


@router.get("/clinical-cases/{case_id}", response_model=ClinicalCaseResponse)
def get_clinical_case_by_id(
    case_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific clinical case by ID
    
    Args:
        case_id: Clinical case ID
        
    Returns:
        Clinical case details
    """
    case = db.query(ClinicalCase).filter(ClinicalCase.case_id == case_id).first()
    
    if not case:
        raise HTTPException(
            status_code=404,
            detail=f"Clinical case '{case_id}' not found"
        )
    
    return case


@router.get("/search")
def search_cases(
    pathology: str = Query(None, description="Search by pathology/diagnosis"),
    age: int = Query(None, ge=0, le=120, description="Search by age"),
    gender: str = Query(None, description="Search by gender (M/F)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Search clinical cases with filters
    
    Args:
        pathology: Filter by pathology name
        age: Search by age
        gender: Filter by gender
        skip: Pagination offset
        limit: Results limit
        
    Returns:
        List of matching clinical cases
    """
    query = db.query(ClinicalCase)
    
    if pathology:
        query = query.filter(
            ClinicalCase.pathology_name.ilike(f"%{pathology}%")
        )
    
    if age is not None:
        # Search ±5 years
        query = query.filter(
            ClinicalCase.age.between(age - 5, age + 5)
        )
    
    if gender:
        query = query.filter(ClinicalCase.gender == gender)
    
    cases = query.offset(skip).limit(limit).all()
    
    return {
        "total": query.count(),
        "results": cases
    }


@router.get("/info")
def get_dataset_info():
    """Get general information about DDxPlus dataset
    
    Returns:
        Dataset information, documentation URL, and features
    """
    return {
        "name": "DDxPlus",
        "description": "Diagnostic Dataset from Retrospective Clinical Records",
        "source": "MILA (Montreal Institute for Learning Algorithms)",
        "paper": "https://github.com/mila-iqia/ddxplus",
        "figshare": "https://figshare.com/articles/dataset/DDXPlus_Dataset_English_/22687585",
        "features": {
            "total_evidences": 223,
            "symptoms": 110,
            "antecedents": 113,
            "total_conditions": "100+",
            "languages": ["English", "French"],
            "patient_datasets": {
                "training": "~4,700 cases",
                "validation": "~1,600 cases",
                "test": "Variable"
            }
        },
        "use_case": "Training AI models for diagnostic decision support systems",
        "license": "Open Access"
    }
