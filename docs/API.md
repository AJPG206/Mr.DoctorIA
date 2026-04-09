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

#### Create Prediction
```http
POST /predictions/
Content-Type: application/json

{
  "patient_id": "PAT001",
  "model_name": "diagnosis_model_v1",
  "confidence_score": 0.92,
  "prediction_data": {
    "diagnosis": "Type 2 Diabetes",
    "probability": 0.92
  }
}
```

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
