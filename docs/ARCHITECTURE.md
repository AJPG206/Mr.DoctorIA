# Mr.DoctorIA Architecture

## System Design Overview

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│              User Interface & Visualization              │
└─────────────────────────┬───────────────────────────────┘
                          │ HTTP/WebSocket
                          ↓
┌─────────────────────────────────────────────────────────┐
│              Backend API (FastAPI)                       │
│  ┌────────────────────────────────────────────────┐     │
│  │  Authentication | RBAC | HIPAA Compliance     │     │
│  └────────────────────────────────────────────────┘     │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────┐    │
│  │   Routers    │  │  Services    │  │  Utilities │    │
│  │              │  │              │  │            │    │
│  │ Patients     │  │ Predictions  │  │ Security   │    │
│  │ Predictions  │  │ Data Process │  │ HIPAA Logs │    │
│  │ Reports      │  │              │  │            │    │
│  └──────────────┘  └──────────────┘  └────────────┘    │
│                          ↓                               │
│  ┌──────────────────────────────────────────────────┐   │
│  │      ML Pipeline Integration                     │   │
│  │  ┌─────────────────┐  ┌────────────────────┐   │   │
│  │  │  Model Loading  │  │  Inference Engine  │   │   │
│  │  │  & Management   │  │  & Predictions     │   │   │
│  │  └─────────────────┘  └────────────────────┘   │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────┬──────────────────────┬────────────────┘
                  │                      │
                  ↓                      ↓
        ┌──────────────────┐   ┌──────────────────┐
        │  PostgreSQL DB   │   │  ML Models       │
        │  ┌────────────┐  │   │  ┌────────────┐  │
        │  │ Patients   │  │   │  │ Trained    │  │
        │  │ Predictions│  │   │  │ Models     │  │
        │  │ Audit Logs │  │   │  │ (TF/PyTorch)  │
        │  └────────────┘  │   │  └────────────┘  │
        └──────────────────┘   └──────────────────┘
```

## Component Architecture

### 1. Frontend (React)
- **Dashboard**: Overview and quick stats
- **Patient Management**: Create, view, and manage patient records
- **Predictions Interface**: Display and validate AI predictions
- **Real-time Visualization**: Charts and graphs for monitoring
- **User Authentication**: Secure login based on roles

### 2. Backend API (FastAPI)
- **Authentication**: JWT tokens with HIPAA compliance
- **RBAC**: Role-Based Access Control (Admin, Doctor, Lab Tech)
- **API Endpoints**:
  - `/api/v1/patients/` - Patient CRUD operations
  - `/api/v1/predictions/` - Prediction management
  - `/api/v1/models/` - Model metadata and info
- **Database Models**: SQLAlchemy ORM

### 3. Database (PostgreSQL)
- **Patient Table**: De-identified patient information
- **Prediction Table**: Model predictions with validation status
- **Audit Log Table**: HIPAA-compliant activity logging
- **Encryption**: All PHI encrypted at rest

### 4. ML Pipeline
- **Training Pipeline**: Data preprocessing, model training, validation
- **Inference Engine**: Real-time predictions with confidence scores
- **Model Registry**: Version control and model metadata
- **Clinical Metrics**: Sensitivity, Specificity, NPV, PPV calculations

## Data Flow

### Prediction Flow
```
1. Patient Data Input (Frontend)
                ↓
2. API Validation & HIPAA Check (Backend)
                ↓
3. Data Preprocessing (ML Service)
                ↓
4. Model Inference (Inference Engine)
                ↓
5. Clinical Validation Check (Backend)
                ↓
6. Confidence Score Calculation
                ↓
7. Response to Frontend for Clinician Review
                ↓
8. Audit Log Entry (HIPAA)
```

## Security Architecture

- **End-to-End Encryption**: All data in transit and at rest
- **RBAC**: Different permissions for doctors, admins, lab techs
- **Audit Logging**: Every operation logged with timestamp and user
- **Data Anonymization**: Patient names and identifiers never stored
- **Session Management**: Token expiration and refresh
- **Compliance**: HIPAA-compliant data handling

## Deployment Architecture

```
┌──────────────────────────────────────────────┐
│           Docker Container Stack             │
│                                              │
│  ┌─────────────┐  ┌─────────────────┐     │
│  │   Backend   │  │    Frontend     │     │
│  │  (FastAPI)  │  │    (React)      │     │
│  │  Port 8000  │  │  Port 5173      │     │
│  └──────┬──────┘  └────────┬────────┘     │
│         │                   │               │
│         └─────────┬─────────┘               │
│                   ↓                         │
│          ┌──────────────────┐              │
│          │  PostgreSQL 13   │              │
│          │  Port 5432       │              │
│          └──────────────────┘              │
└──────────────────────────────────────────────┘
```

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Material-UI, Zustand |
| Backend | FastAPI, SQLAlchemy, Pydantic |
| Database | PostgreSQL 13+ |
| ML Frameworks | TensorFlow 2.14, PyTorch 2.1, scikit-learn |
| Authentication | JWT, Python-Jose |
| Containerization | Docker, Docker Compose |
| Testing | Pytest, Coverage |

---

**Last Updated**: March 2026
