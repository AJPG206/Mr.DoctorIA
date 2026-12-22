# Mr.DoctorIA - API Reference

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
All endpoints (except `/health`) require Bearer token in header:
```
Authorization: Bearer <token>
```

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
    "updated_at": "2026-03-29T10:00:00Z"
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
  "updated_at": "2026-03-29T10:00:00Z"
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
  "model_name": "diagnosis_model_v1",
  "prediction_data": {
    "diagnosis": "Type 2 Diabetes",
    "confidence": 0.92
  },
  "confidence_score": 0.92,
  "validated_by_clinician": false,
  "created_at": "2026-03-29T11:00:00Z"
}
```

#### Triage Symptoms (demo, no authentication)
```http
POST /predictions/demo
Content-Type: application/json

{
  "symptoms": ["me duele el pecho"],
  "age": 45,
  "severity": 6
}
```
`age` (0-120, 0 = under one year) and `severity` (0-10) are optional; leave them out when unknown.

**Response**:
```json
{
  "status": "emergency",
  "is_emergency": true,
  "triage_level": "emergency",
  "title": "Busca atención de urgencias ahora",
  "message": "Lo que describes puede ser una emergencia. ...",
  "red_flags": [{"code": "dolor_pecho", "message": "Dolor o presión en el pecho"}],
  "reasons": ["Dolor o presión en el pecho"],
  "emergency_phone": "123",
  "prediction": null,
  "prediction_label": null,
  "possible_conditions": [],
  "confidence": null,
  "confidence_percentage": null,
  "recognized_symptoms": [],
  "clinical_significance": "EMERGENCY",
  "requires_review": true,
  "disclaimer": "...",
  "model_name": "reglas_sintomas_v1",
  "patient_id": "demo_user"
}
```

| `status` | Meaning | `prediction_label` | `triage_level` |
|----------|---------|--------------------|----------------|
| `emergency` | Alarm sign found | `null` | `emergency` |
| `orientation` | Symptoms support a condition | name | `urgent` or `routine` |
| `insufficient_information` | Not enough basis | `null` | `urgent` or `undetermined` |

`confidence` is always `null`: nothing has been measured on patients.

#### Create Prediction
```http
POST /predictions/
Content-Type: application/json

{
  "patient_id": "PAT001",
  "symptoms": ["tos con flema"],
  "age": 45,
  "gender": "M",
  "severity": 4,
  "duration_days": 2
}
```
The response has the same triage fields, with `diagnosis` instead of `prediction_label`.
`prediction_id` is `null` if an emergency could not be saved: the alert is returned anyway.

#### Get Patient Predictions
```http
GET /predictions/patient/{patient_id}
```

#### Validate Prediction
```http
PATCH /predictions/{prediction_id}/validate
```
**Response**:
```json
{
  "status": "Prediction validated"
}
```

---

## Error Responses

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
