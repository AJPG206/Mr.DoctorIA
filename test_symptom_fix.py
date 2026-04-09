#!/usr/bin/env python
"""Quick test of symptom matching fix"""
import sys
sys.path.insert(0, '.')

from backend.app.services.ml_service import PredictionService
import numpy as np

# Create service instance
service = PredictionService()

# Test 1: Spanish stomach pain symptom
print("Test 1: Spanish stomach pain ('dolor de estómago')")
input_data = {
    'symptoms': ['dolor de estómago'],
    'age': 30,
    'gender': 'M',
    'severity': 5
}
try:
    features = service._prepare_features(input_data)
    print(f"Features shape: {features.shape}")
    print(f"Features: {features}")
    
    # The feature vector should have diagnosis scores at positions 2-11
    # Position 7 should be gastroenteritis (index 7 = 0th diagnosis in scores dict)
    feature_dump = features[0]
    print(f"\nFeature breakdown (age, gender, migraña, resfriado, influenza, bronquitis, neumonía, faringitis, otitis, gastroenteritis, alergia, asma, severity):")
    print(f"  Age: {feature_dump[0]:.2f}")
    print(f"  Gender: {feature_dump[1]:.2f}")
    print(f"  Migraña: {feature_dump[2]:.4f}")
    print(f"  Resfriado: {feature_dump[3]:.4f}")
    print(f"  Influenza: {feature_dump[4]:.4f}")
    print(f"  Bronquitis: {feature_dump[5]:.4f}")
    print(f"  Neumonía: {feature_dump[6]:.4f}")
    print(f"  Faringitis: {feature_dump[7]:.4f}")
    print(f"  Otitis: {feature_dump[8]:.4f}")
    print(f"  Gastroenteritis: {feature_dump[9]:.4f}")
    print(f"  Alergia: {feature_dump[10]:.4f}")
    print(f"  Asma: {feature_dump[11]:.4f}")
    print(f"  Severity: {feature_dump[12]:.4f}")
    
    if feature_dump[9] > 0:  # Gastroenteritis
        print("✅ SUCCESS: Gastroenteritis score is > 0")
    else:
        print("❌ FAILED: Gastroenteritis score is 0")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

# Test 2: English stomach pain
print("\n\nTest 2: English stomach pain ('stomach pain')")
input_data = {
    'symptoms': ['stomach pain'],
    'age': 30,
    'gender': 'M',
    'severity': 5
}
try:
    features = service._prepare_features(input_data)
    feature_dump = features[0]
    print(f"Gastroenteritis score: {feature_dump[9]:.4f}")
    if feature_dump[9] > 0:
        print("✅ SUCCESS: Gastroenteritis score is > 0")
    else:
        print("❌ FAILED: Gastroenteritis score is 0")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Nausea
print("\n\nTest 3: Nausea ('nausea')")
input_data = {
    'symptoms': ['nausea'],
    'age': 30,
    'gender': 'M',
    'severity': 5
}
try:
    features = service._prepare_features(input_data)
    feature_dump = features[0]
    print(f"Gastroenteritis score: {feature_dump[9]:.4f}")
    if feature_dump[9] > 0:
        print("✅ SUCCESS: Gastroenteritis score is > 0")
    else:
        print("❌ FAILED: Gastroenteritis score is 0")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n\nAll tests completed!")
