"""
Test diagnosis predictions with different symptoms
Verifies that the ML service now properly diagnoses based on symptoms
"""

import json
import os
import requests
import time

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/auth/login"
PREDICT_URL = f"{BASE_URL}/api/v1/predictions"

# Test cases with expected diagnoses
TEST_CASES = [
    {
        "symptoms": ["fever", "cough", "body aches", "chills"],
        "expected": ["Influenza", "Gripe"],
        "name": "Síntomas de Influenza"
    },
    {
        "symptoms": ["severe headache", "migraine", "light sensitivity"],
        "expected": ["Migraña"],
        "name": "Síntomas de Migraña"
    },
    {
        "symptoms": ["sore throat", "difficulty swallowing"],
        "expected": ["Faringitis"],
        "name": "Síntomas de Faringitis"
    },
    {
        "symptoms": ["runny nose", "nasal congestion", "sneezing"],
        "expected": ["Resfriado", "Cold"],
        "name": "Síntomas de Resfriado Común"
    },
    {
        "symptoms": ["persistent cough", "phlegm", "chest pain"],
        "expected": ["Bronquitis", "Neumonía"],
        "name": "Síntomas Respiratorios"
    },
    {
        "symptoms": ["ear pain", "hearing loss"],
        "expected": ["Otitis"],
        "name": "Síntomas de Otitis Media"
    },
    {
        "symptoms": ["nausea", "vomiting", "diarrhea", "stomach pain"],
        "expected": ["Gastroenteritis"],
        "name": "Síntomas Gastrointestinales"
    },
    {
        "symptoms": ["asthma", "wheezing", "shortness of breath"],
        "expected": ["Asma"],
        "name": "Síntomas de Asma"
    }
]

def login():
    """Get authentication token"""
    print("🔐 Autenticando...")
    response = requests.post(
        LOGIN_URL,
        json={
            "username": os.environ["DOCTORIA_USER"],
            "password": os.environ["DOCTORIA_PASSWORD"],
        }
    )
    
    if response.status_code != 200:
        print(f"❌ Error de autenticación: {response.text}")
        return None
    
    token = response.json().get("access_token")
    print(f"✅ Autenticado")
    return token

def test_prediction(token, symptoms, test_name):
    """Test a prediction with given symptoms"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "patient_id": f"TEST_{time.time_ns()}",
        "symptoms": symptoms,
        "age": 35,
        "gender": "M",
        "severity": 6,
        "model_name": "gradient_boosting"
    }
    
    requests.post(
        f"{BASE_URL}/api/v1/patients/",
        json={"patient_id": payload["patient_id"]},
        headers=headers
    )
    
    response = requests.post(
        PREDICT_URL,
        json=payload,
        headers=headers
    )
    
    if response.status_code != 200:
        print(f"  ❌ Error: {response.text}")
        return None
    
    result = response.json()
    return result

def main():
    print("=" * 70)
    print("🧪 PRUEBA DE DIAGNÓSTICOS - Mr.DoctorIA")
    print("=" * 70)
    print()
    
    # Get token
    token = login()
    if not token:
        return
    
    print()
    print("-" * 70)
    
    # Run test cases
    passed = 0
    failed = 0
    
    for test_case in TEST_CASES:
        print(f"\n📋 {test_case['name']}")
        print(f"   Síntomas: {', '.join(test_case['symptoms'])}")
        
        result = test_prediction(token, test_case['symptoms'], test_case['name'])
        
        if result:
            diagnosis = result.get("prediction_label", "Desconocido")
            confidence = result.get("confidence_percentage", 0)
            demo_mode = result.get("demo_mode", False)
            
            # Check if diagnosis matches expected
            matched = any(exp.lower() in diagnosis.lower() for exp in test_case['expected'])
            
            status = "✅ CORRECTO" if matched else "⚠️ INCORRECTO"
            mode_str = "(DEMO)" if demo_mode else "(REAL)"
            
            print(f"   → Diagnóstico: {diagnosis} ({confidence}%) {mode_str}")
            print(f"   → Resultado: {status}")
            
            if matched:
                passed += 1
            else:
                failed += 1
        else:
            print(f"   ❌ Error en predicción")
            failed += 1
    
    print()
    print("=" * 70)
    print(f"📊 RESULTADOS: {passed} correctas, {failed} incorrectas")
    print("=" * 70)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Error: {e}")
