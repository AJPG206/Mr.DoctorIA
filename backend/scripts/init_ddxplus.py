"""
DDxPlus Database Seeding Script
Downloads and initializes DDxPlus dataset into Mr.DoctorIA
Run: python backend/scripts/init_ddxplus.py
"""

import sys
from pathlib import Path
import asyncio

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.models.database_models import Base
from backend.app.database import DATABASE_URL
from backend.app.services.ddxplus_service import DDxPlusService
from scripts.download_ddxplus import DDxPlusDownloader


async def initialize_ddxplus_database(
    download: bool = True,
    load_train: bool = True,
    load_validation: bool = True,
    load_test: bool = False,
    patient_limit: int = None
):
    """Initialize DDxPlus dataset in database
    
    Args:
        download: Download files from Figshare if True
        load_train: Load training set
        load_validation: Load validation set
        load_test: Load test set
        patient_limit: Limit number of patients per set (for testing)
    """
    
    print("\n" + "=" * 70)
    print("DDxPlus Database Initialization for Mr.DoctorIA")
    print("=" * 70)
    
    # Setup database
    print("\n[1/6] Connecting to database...")
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Create tables
        print("[2/6] Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print("✓ Tables created")
        
        # Download DDxPlus
        if download:
            print("\n[3/6] Downloading DDxPlus dataset...")
            downloader = DDxPlusDownloader()
            files = downloader.download_all()
        else:
            print("\n[3/6] Using existing DDxPlus files...")
            data_dir = Path(__file__).parent.parent.parent / "data" / "ddxplus"
            files = {
                'evidences': str(data_dir / 'release_evidences.json'),
                'conditions': str(data_dir / 'release_conditions.json'),
                'train': str(data_dir / 'release_train_patients.csv'),
                'validate': str(data_dir / 'release_validate_patients.csv'),
                'test': str(data_dir / 'release_test_patients.csv'),
            }
        
        # Load metadata
        print("\n[4/6] Loading evidences and conditions metadata...")
        DDxPlusService.load_evidences_from_json(db, files['evidences'])
        DDxPlusService.load_conditions_from_json(db, files['conditions'])
        
        # Load patient data
        print("\n[5/6] Loading patient clinical cases...")
        
        if load_train:
            DDxPlusService.load_patients_from_csv(
                db,
                files['train'],
                data_split="train",
                limit=patient_limit
            )
        
        if load_validation:
            DDxPlusService.load_patients_from_csv(
                db,
                files['validate'],
                data_split="validation",
                limit=patient_limit
            )
        
        if load_test:
            DDxPlusService.load_patients_from_csv(
                db,
                files['test'],
                data_split="test",
                limit=patient_limit
            )
        
        # Display statistics
        print("\n[6/6] Database statistics...")
        stats = DDxPlusService.get_dataset_stats(db)
        
        print("\n" + "=" * 70)
        print("✓ DDxPlus Database Initialization Complete!")
        print("=" * 70)
        print(f"\n📊 Dataset Statistics:")
        print(f"   Total Evidences (Symptoms/Antecedents): {stats['total_evidences']}")
        print(f"   Total Conditions (Diagnoses):          {stats['total_conditions']}")
        print(f"   Total Clinical Cases:                  {stats['total_clinical_cases']}")
        print(f"   - Training cases:                      {stats['train_cases']}")
        print(f"   - Validation cases:                    {stats['validation_cases']}")
        print(f"   - Test cases:                          {stats['test_cases']}")
        print(f"   Languages:                             {', '.join(stats['languages'])}")
        print("=" * 70)
        
        # Show sample
        print("\n📋 Sample Clinical Case:")
        sample = DDxPlusService.get_random_clinical_case(db, data_split="train")
        if sample:
            print(f"\n   Case ID: {sample['case_id']}")
            print(f"   Patient: {sample['age']} year old {sample['gender']}")
            print(f"   True Diagnosis: {sample['pathology']}")
            print(f"   Initial Evidence: {sample['initial_evidence']}")
            print(f"   Total Evidences: {len(sample['evidences'])}")
            print(f"\n   Evidence Examples:")
            for i, evidence in enumerate(sample['evidences'][:3]):
                print(f"      - {evidence['name']} ({evidence['type']})")
            print(f"\n   Differential Diagnosis (Top 3):")
            for i, (diagnosis, prob) in enumerate(sample['differential_diagnosis'][:3]):
                print(f"      - {diagnosis}: {prob:.2%}")
        
        print("\n" + "=" * 70)
        print("🚀 Ready to use! Access via:")
        print("   - /api/v1/dataset/stats         - Dataset statistics")
        print("   - /api/v1/dataset/clinical-case - Random clinical case")
        print("   - /api/v1/evidences             - List all symptoms/antecedents")
        print("   - /api/v1/conditions            - List all diagnoses")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Initialize DDxPlus dataset in Mr.DoctorIA database"
    )
    parser.add_argument(
        "--no-download",
        action="store_true",
        help="Use existing DDxPlus files instead of downloading"
    )
    parser.add_argument(
        "--training-only",
        action="store_true",
        help="Load only training set"
    )
    parser.add_argument(
        "--with-test",
        action="store_true",
        help="Also load test set"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of patients per set (for testing)"
    )
    
    args = parser.parse_args()
    
    asyncio.run(initialize_ddxplus_database(
        download=not args.no_download,
        load_train=True,
        load_validation=not args.training_only,
        load_test=args.with_test,
        patient_limit=args.limit
    ))
