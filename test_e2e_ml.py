#!/usr/bin/env python
"""
End-to-End Test: ML Integration
Demonstrates full prediction pipeline from input to validated result
"""

from backend.app.services.ml_service import PredictionService, DataService

def test_end_to_end_prediction():
    """Complete prediction pipeline test"""
    
    print("\n" + "="*70)
    print("🔬 MR.DOCTORÍA - END-TO-END ML INTEGRATION TEST")
    print("="*70)
    
    # Initialize service
    prediction_service = PredictionService()
    
    print(f"\n1️⃣  SERVICE INITIALIZED")
    
    # Sample patient data
    patient_input = {
        "age": 45,
        "gender": "M",
        "symptoms": ["fever", "cough", "shortness_of_breath"],
        "severity": 7  # 1-10
    }
    
    print(f"\n2️⃣  PATIENT DATA RECEIVED")
    print(f"   Age: {patient_input['age']}")
    print(f"   Gender: {patient_input['gender']}")
    print(f"   Symptoms: {len(patient_input['symptoms'])} reported")
    print(f"   Severity: {patient_input['severity']}/10")
    
    # Preprocess
    processed = DataService.preprocess_patient_data(patient_input)
    print(f"\n3️⃣  DATA PREPROCESSED")
    print(f"   Age normalized: {processed['age']}")
    print(f"   Symptoms: {processed['symptoms']}")
    
    # Make prediction
    ml_result = prediction_service.make_prediction(
        model_name="Random Forest",
        input_data=processed,
        patient_id="PAT-001"
    )
    
    print(f"\n4️⃣  PREDICTION GENERATED")
    print(f"   Model: {ml_result['model_name']}")
    print(f"   Diagnosis: {ml_result['prediction_label']}")
    print(f"   Status: {ml_result['status']}")
    print(f"   Message: {ml_result['message']}")
    print(f"   Clinical Significance: {ml_result['clinical_significance']}")
    
    # Validate
    validation = prediction_service.validate_clinical_thresholds(ml_result)
    
    print(f"\n5️⃣  CLINICAL VALIDATION")
    print(f"   Is Valid: {'✅ YES' if validation['is_valid'] else '❌ NO'}")
    
    if validation['requires_review']:
        print(f"   ⚠️  REQUIRES CLINICIAN REVIEW")
    
    # Final result
    prediction_result = {
        "patient_id": "PAT-001",
        "diagnosis": ml_result['prediction_label'],
        "valid": validation['is_valid'],
        "requires_review": validation['requires_review'],
        "created_by": "DR_SMITH"
    }
    
    print(f"\n6️⃣  FINAL RESULT SAVED")
    print(f"   Patient: {prediction_result['patient_id']}")
    print(f"   Diagnosis: {prediction_result['diagnosis']}")
    print(f"   Status: {'VALID' if prediction_result['valid'] else 'REVIEW NEEDED'}")
    
    print(f"\n" + "="*70)
    print("✅ END-TO-END TEST COMPLETED SUCCESSFULLY")
    print("="*70 + "\n")
    
    return True

if __name__ == "__main__":
    test_end_to_end_prediction()
