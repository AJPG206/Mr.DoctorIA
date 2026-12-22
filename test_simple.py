"""Simple diagnosis test script"""
import json
import os
import requests
import time

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/auth/login"
PREDICT_URL = f"{BASE_URL}/api/v1/predictions"

# Test case
test_name = "Influenza symptoms"
symptoms = ["fever", "cough", "body aches", "chills"]

print("Testing diagnosis system...")
print(f"Test: {test_name}")
print(f"Symptoms: {', '.join(symptoms)}")
print()

# Login
print("Authenticating...")
response = requests.post(LOGIN_URL, json={
            "username": os.environ["DOCTORIA_USER"],
            "password": os.environ["DOCTORIA_PASSWORD"],
        })

if response.status_code != 200:
    print(f"Error: {response.text}")
    exit(1)

token = response.json().get("access_token")
print(f"Success: Token obtained")
print()

# Make prediction
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

payload = {
    "patient_id": f"TEST_{int(time.time())}",
    "symptoms": symptoms,
    "age": 35,
    "gender": "M",
    "severity": 6,
    "model_name": "gradient_boosting"
}

requests.post(
    f"{BASE_URL}/api/v1/patients/",
    json={"patient_id": payload["patient_id"]},
    headers=headers,
)

print(f"Making prediction with payload:")
print(json.dumps(payload, indent=2))
print()

response = requests.post(PREDICT_URL, json=payload, headers=headers)

print(f"Response Status: {response.status_code}")
print(f"Response Body:")
print(json.dumps(response.json(), indent=2))
