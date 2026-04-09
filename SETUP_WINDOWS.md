# Mr.DoctorIA - Setup Guide (Windows)

## Quick Start

### Option 1: Automatic Setup (Recommended)
Run the complete setup script from PowerShell:

```powershell
cd "C:\Users\Usuario\OneDrive - Universidad de los Andes\Escritorio\Mr.DoctorIA"
.\SETUP_AND_RUN.ps1
```

This will:
- ✓ Setup npm wrapper (fixes Node.js PATH issues)
- ✓ Install backend Python dependencies
- ✓ Install frontend npm dependencies
- ✓ Start FastAPI backend on http://localhost:8000
- ✓ Start Vite dev server on http://localhost:5173

---

### Option 2: Manual Setup

#### Prerequisites
- Python 3.14+ (already installed in .venv)
- Node.js 20+ (required in PATH)
- PostgreSQL 13+ (for production)

#### Step 1: Setup Backend
```powershell
cd backend
.\..\\.venv\\Scripts\\python.exe main.py
```
Backend runs on http://localhost:8000

#### Step 2: Setup Frontend (in another terminal)
```powershell
cd frontend
..\npm_wrapper.bat install --legacy-peer-deps
..\npm_wrapper.bat run dev
```
Frontend runs on http://localhost:5173

---

## Troubleshooting

### npm Command Not Found
If you get "npm is not recognized":
- Run `npm_wrapper.bat` instead of `npm` directly
- Or run: `.npm_wrapper.bat [command]`

### Python Not Found in PATH
- Use Python from venv: `.\.venv\Scripts\python.exe`
- Or activate manually: `.\\.venv\\Scripts\\Activate.ps1`

### PostgreSQL Connection Error
- Ensure PostgreSQL is running
- Check connection string in `.env`
- Update DATABASE_URL if needed

---

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
# Backend
DATABASE_URL=postgresql://user:password@localhost/mr_doctoria
OPENAI_API_KEY=your_key_here
JWT_SECRET=your_secret_key

# Frontend
VITE_API_URL=http://localhost:8000
```

---

## Available Commands

### Backend
```powershell
# Run tests
.\.venv\Scripts\python.exe -m pytest

# Train ML models
.\.venv\Scripts\python.exe run_training.py

# Run migrations
.\.venv\Scripts\python.exe -m alembic upgrade head
```

### Frontend
```powershell
# Production build
..\npm_wrapper.bat run build

# Preview build
..\npm_wrapper.bat run preview

# Run tests
..\npm_wrapper.bat run test
```

---

## API Documentation

Once backend is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## Architecture Links

- [System Architecture](docs/ARCHITECTURE.md)
- [API Specification](docs/API.md)
- [Clinical Validation](docs/CLINICAL_VALIDATION.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

---

## Support & Debugging

See individual logs:
- Backend logs: Terminal where you ran `main.py`
- Frontend logs: Browser console (F12)

For detailed troubleshooting, check:
- `PROGRESS_SUMMARY.md` - Progress & known issues
- `ACTION_PLAN_OPCION_A.md` - Development roadmap
