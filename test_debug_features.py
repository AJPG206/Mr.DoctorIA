#!/usr/bin/env python
"""Debug test for feature preparation"""
import sys
sys.path.insert(0, '.')

from backend.app.services.ml_service import PredictionService

# Create service
service = PredictionService()

# Test symptom
input_data = {
    'symptoms': ['dolor de estómago'],
    'age': 30,
    'gender': 'M',
    'severity': 5
}

print("Input:", input_data)
print("-" * 60)

# Prepare features
features = service._prepare_features(input_data)
print(f"Features shape: {features.shape}")
print(f"Features: {features[0]}")
print()

# Parse diagnosis scores from features
feature_dump = features[0]
diagnosis_names = ['migraña', 'resfriado', 'influenza', 'bronquitis', 'neumonía', 
                   'faringitis', 'otitis', 'gastroenteritis', 'alergia', 'asma']

print("Diagnosis scores:")
for i, name in enumerate(diagnosis_names):
    score = feature_dump[i+2]  # Skip age and gender
    print(f"  {name:20s}: {score:.4f}")

print()
print(f"Max diagnosis index: {(feature_dump[2:12]).argmax()}")
print(f"Max diagnosis: {diagnosis_names[(feature_dump[2:12]).argmax()]}")

# Now check what the model predicts
print("\n" + "="*60)
print("Model prediction test:")
model = service.models.get('Random Forest')
if model:
    prediction = model.predict(features)[0]
    proba = model.predict_proba(features)[0]
    print(f"Raw prediction: {prediction}")
    print(f"Probabilities: {proba}")
    print(f"Max probability index: {proba.argmax()}")
    print(f"Max probability: {proba.max():.4f}")
    print(f"Predicted label: {service._get_diagnosis_label(int(prediction))}")
else:
    print("No Random Forest model found")
