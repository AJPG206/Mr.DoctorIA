#!/usr/bin/env python
"""Test the prediction endpoint logic directly"""
import sys
sys.path.insert(0, '.')

from backend.app.services.ml_service import PredictionService

# Create a service instance
service = PredictionService()

# Test input: stomach pain
input_data = {
    'symptoms': ['dolor de estómago'],
    'age': 30,
    'gender': 'M',
    'severity': 5
}

print("Testing prediction with input:", input_data)
print("-" * 60)

try:
    # Get prediction
    result = service.make_prediction('Random Forest', input_data)
    
    print(f"Prediction Result:")
    print(f"  Diagnosis: {result['prediction_label']}")
    print(f"  Confidence: {result['confidence']:.2%}")
    print(f"  Classification: {result.get('clinical_significance', 'N/A')}")
    
    # Check if diagnosis is correct
    if result['prediction_label'] == 'Gastroenteritis':
        print("\n✅ SUCCESS: Correct diagnosis (Gastroenteritis)")
    elif result['prediction_label'].lower() in ['gastroenteritis', 'estómago', 'stomach']:
        print("\n✅ SUCCESS: Correct diagnosis recognized")
    else:
        print(f"\n❌ FAILED: Got '{result['prediction_label']}' instead of Gastroenteritis")
        
except Exception as e:
    print(f"Error during prediction: {e}")
    import traceback
    traceback.print_exc()
