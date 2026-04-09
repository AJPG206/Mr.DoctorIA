"""
Service to import and manage DDxPlus dataset
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.app.models.database_models import (
    Evidence, Condition, ClinicalCase, CaseEvidence, Patient, Prediction
)


class DDxPlusService:
    """Service for DDxPlus dataset management"""
    
    @staticmethod
    def load_evidences_from_json(db: Session, json_path: str) -> int:
        """Load evidences (symptoms/antecedents) from JSON file
        
        Args:
            db: Database session
            json_path: Path to release_evidences.json
            
        Returns:
            Number of evidences loaded
        """
        print(f"Loading evidences from {json_path}...")
        
        with open(json_path, 'r') as f:
            evidences_data = json.load(f)
        
        loaded_count = 0
        
        for evidence_id, data in evidences_data.items():
            # Check if already exists
            existing = db.query(Evidence).filter(
                Evidence.evidence_id == evidence_id
            ).first()
            
            if existing:
                continue
            
            # Determine type
            evidence_type = "antecedent" if data.get('is_antecedent') else "symptom"
            
            evidence = Evidence(
                evidence_id=evidence_id,
                name=data.get('name', evidence_id),
                evidence_type=evidence_type,
                data_type=data.get('data_type', 'B'),
                question_en=data.get('question_en'),
                question_fr=data.get('question_fr'),
                is_antecedent=data.get('is_antecedent', False),
                possible_values=data.get('possible-values'),
            )
            
            db.add(evidence)
            loaded_count += 1
            
            if loaded_count % 50 == 0:
                print(f"  Loaded {loaded_count}/{len(evidences_data)} evidences...")
        
        db.commit()
        print(f"✓ Loaded {loaded_count} new evidences")
        return loaded_count
    
    @staticmethod
    def load_conditions_from_json(db: Session, json_path: str) -> int:
        """Load conditions (diseases/diagnoses) from JSON file
        
        Args:
            db: Database session
            json_path: Path to release_conditions.json
            
        Returns:
            Number of conditions loaded
        """
        print(f"Loading conditions from {json_path}...")
        
        with open(json_path, 'r') as f:
            conditions_data = json.load(f)
        
        loaded_count = 0
        
        for condition_name, data in conditions_data.items():
            # Check if already exists
            existing = db.query(Condition).filter(
                Condition.condition_name == condition_name
            ).first()
            
            if existing:
                continue
            
            condition = Condition(
                condition_name=condition_name,
                condition_name_fr=data.get('cond-name-fr'),
                icd10_id=data.get('icd10-id'),
                severity=data.get('severity'),
                symptoms=data.get('symptoms', {}),
                antecedents=data.get('antecedents', {}),
            )
            
            db.add(condition)
            loaded_count += 1
            
            if loaded_count % 20 == 0:
                print(f"  Loaded {loaded_count}/{len(conditions_data)} conditions...")
        
        db.commit()
        print(f"✓ Loaded {loaded_count} new conditions")
        return loaded_count
    
    @staticmethod
    def load_patients_from_csv(
        db: Session,
        csv_path: str,
        data_split: str = "train",
        limit: Optional[int] = None
    ) -> int:
        """Load patient clinical cases from CSV file
        
        Args:
            db: Database session
            csv_path: Path to patients CSV
            data_split: "train", "validation", or "test"
            limit: Maximum number of patients to load (None = all)
            
        Returns:
            Number of clinical cases loaded
        """
        import csv
        
        print(f"Loading patients from {csv_path} ({data_split})...")
        
        loaded_count = 0
        
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row_idx, row in enumerate(reader):
                if limit and row_idx >= limit:
                    break
                
                # Parse JSON fields
                evidence_ids = json.loads(row['EVIDENCES'])
                diff_diagnosis = json.loads(row['DIFFERENTIAL_DIAGNOSIS'])
                
                # Create unique case ID
                case_id = f"DDX_{data_split}_{row_idx:05d}"
                
                # Check if already exists
                existing = db.query(ClinicalCase).filter(
                    ClinicalCase.case_id == case_id
                ).first()
                
                if existing:
                    continue
                
                # Create clinical case
                clinical_case = ClinicalCase(
                    case_id=case_id,
                    age=int(row['AGE']),
                    gender=row['SEX'],
                    race=row.get('RACE'),
                    ethnicity=row.get('ETHNICITY'),
                    pathology_name=row['PATHOLOGY'],
                    initial_evidence=row.get('INITIAL_EVIDENCE'),
                    differential_diagnosis=diff_diagnosis,
                    evidence_ids=evidence_ids,
                    data_split=data_split,
                    source="ddxplus"
                )
                
                db.add(clinical_case)
                db.flush()  # Get the ID
                
                # Add evidence relationships
                for evidence_id in evidence_ids:
                    # Handle evidence with values (e.g., "E_54_@_V_161")
                    base_evidence_id = evidence_id.split('_@_')[0]
                    
                    evidence = db.query(Evidence).filter(
                        Evidence.evidence_id == base_evidence_id
                    ).first()
                    
                    if evidence:
                        value = evidence_id.split('_@_')[1] if '_@_' in evidence_id else None
                        
                        case_evidence = CaseEvidence(
                            case_id=clinical_case.id,
                            evidence_id=evidence.id,
                            value=value
                        )
                        db.add(case_evidence)
                
                loaded_count += 1
                
                if loaded_count % 500 == 0:
                    print(f"  Loaded {loaded_count} clinical cases...")
        
        db.commit()
        print(f"✓ Loaded {loaded_count} new clinical cases")
        return loaded_count
    
    @staticmethod
    def get_dataset_stats(db: Session) -> Dict:
        """Get statistics about loaded DDxPlus data
        
        Args:
            db: Database session
            
        Returns:
            Dictionary with dataset statistics
        """
        total_evidences = db.query(func.count(Evidence.id)).scalar() or 0
        total_conditions = db.query(func.count(Condition.id)).scalar() or 0
        total_cases = db.query(func.count(ClinicalCase.id)).scalar() or 0
        
        train_cases = db.query(func.count(ClinicalCase.id)).filter(
            ClinicalCase.data_split == "train"
        ).scalar() or 0
        
        validation_cases = db.query(func.count(ClinicalCase.id)).filter(
            ClinicalCase.data_split == "validation"
        ).scalar() or 0
        
        test_cases = db.query(func.count(ClinicalCase.id)).filter(
            ClinicalCase.data_split == "test"
        ).scalar() or 0
        
        return {
            "total_evidences": total_evidences,
            "total_conditions": total_conditions,
            "total_clinical_cases": total_cases,
            "train_cases": train_cases,
            "validation_cases": validation_cases,
            "test_cases": test_cases,
            "languages": ["English", "French"],
        }
    
    @staticmethod
    def get_random_clinical_case(db: Session, data_split: str = "test") -> Optional[Dict]:
        """Get a random clinical case for testing
        
        Args:
            db: Database session
            data_split: Data split to select from
            
        Returns:
            Clinical case data or None
        """
        case = db.query(ClinicalCase).filter(
            ClinicalCase.data_split == data_split
        ).order_by(func.random()).first()
        
        if case:
            # Get evidences
            evidence_records = db.query(Evidence).join(
                CaseEvidence,
                Evidence.id == CaseEvidence.evidence_id
            ).filter(
                CaseEvidence.case_id == case.id
            ).all()
            
            return {
                "case_id": case.case_id,
                "age": case.age,
                "gender": case.gender,
                "race": case.race,
                "ethnicity": case.ethnicity,
                "pathology": case.pathology_name,
                "initial_evidence": case.initial_evidence,
                "evidences": [
                    {
                        "id": e.evidence_id,
                        "name": e.name,
                        "type": e.evidence_type,
                        "question": e.question_en
                    }
                    for e in evidence_records
                ],
                "differential_diagnosis": case.differential_diagnosis
            }
        
        return None
