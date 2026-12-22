# Mr.DoctorIA - API Reference

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
Patient, prediction and user endpoints require a Bearer token in the header:
```
Authorization: Bearer <token>
```
The exceptions are `/health`, `/auth/login`, `/predictions/demo` (stores nothing), the public
dataset, voice, and the messaging webhooks.

#### Login
```http
POST /auth/login
Content-Type: application/json

{"username": "<user>", "password": "<password>"}
```
**Response**: `{"access_token": "...", "token_type": "bearer", "expires_in": 1800}`

Users are created with `python -m backend.scripts.create_user <username>`.

---

## Endpoints

### Health Check
```http
GET /health
```
**Response**:
```json
{
  "status": "healthy",
  "service": "Mr.DoctorIA Backend",
  "version": "0.1.0"
}
```

---

### Patients

#### List Patients
```http
GET /patients/?skip=0&limit=100
```
**Response**:
```json
[
  {
    "id": 1,
    "patient_id": "PAT001",
    "age": 45,
    "gender": "M",
    "medical_history": "...",
    "created_at": "2026-03-29T10:00:00Z",
    "updated_at": null
  }
]
```

#### Get Patient
```http
GET /patients/{patient_id}
```
**Response**:
```json
{
  "id": 1,
  "patient_id": "PAT001",
  "age": 45,
  "gender": "M",
  "medical_history": "...",
  "created_at": "2026-03-29T10:00:00Z",
  "updated_at": null
}
```

#### Create Patient
```http
POST /patients/
Content-Type: application/json

{
  "patient_id": "PAT001",
  "age": 45,
  "gender": "M",
  "medical_history": "Type 2 Diabetes, Hypertension"
}
```

---

### Predictions

#### Get Prediction
```http
GET /predictions/{prediction_id}
```
**Response**:
```json
{
  "id": 1,
  "patient_id": "PAT001",
  "diagnosis": "Bronquitis",
  "confidence": 0.71,
  "model": "gradient_boosting",
  "validated": false,
  "created_at": "2026-03-29T11:00:00Z",
  "notes": null
}
```

#### Create Prediction
```http
POST /predictions/
Content-Type: application/json

{
  "patient_id": "PAT001",
  "symptoms": ["fiebre", "tos"],
  "age": 45,
  "gender": "M",
  "severity": 6
}
```
The patient must exist, otherwise the response is `404`.

#### Get Patient Predictions
```http
GET /predictions/patient/{patient_id}
```

#### Validate Prediction
```http
PATCH /predictions/{prediction_id}/validate
Content-Type: application/json

{"clinician_notes": "Optional"}
```
**Response**:
```json
{
  "status": "Prediction validated"
}
```

---

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token"
}
```

### 503 Service Unavailable
`ENCRYPTION_KEY` is missing or does not match the stored data.

### 400 Bad Request
```json
{
  "detail": "Invalid input data"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting
- 100 requests per minute per user
- 1000 requests per minute per IP

---

## Data Models

### Patient
- `id` (int): Unique identifier
- `patient_id` (str): De-identified patient ID
- `age` (int): Patient age
- `gender` (str): Patient gender
- `medical_history` (str): Clinical history
- `created_at` (datetime): Creation timestamp
- `updated_at` (datetime): Last update timestamp

### Prediction
- `id` (int): Unique identifier
- `patient_id` (str): Associated patient
- `model_name` (str): ML model used
- `prediction_data` (json): Prediction results
- `confidence_score` (float): 0.0 to 1.0
- `validated_by_clinician` (bool): Clinical review status
- `created_at` (datetime): Creation timestamp

---

**API Version**: 1.0  
**Last Updated**: March 2026
