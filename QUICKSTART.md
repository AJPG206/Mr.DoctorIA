# Quick Start Guide - Mr.DoctorIA

## 🚀 Getting Started (5 minutes)

### Prerequisites
- Python 3.9 a 3.11
- Node.js 16+
- PostgreSQL 13+
- Docker & Docker Compose (optional, for containerized setup)

### Option 1: Local Development

#### 1. Backend Setup
```bash
cd backend
python3.11 -m venv venv   # On Windows: py -3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
Backend will run on `http://localhost:8000`

#### 2. Database Setup
```bash
# Create PostgreSQL database
psql -U postgres
CREATE DATABASE mr_doctoría_db;
CREATE USER mr_doctor WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE mr_doctoría_db TO mr_doctor;
```

#### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Frontend will run on `http://localhost:5173`

#### 4. Access the Application
- Frontend: http://localhost:5173
- API Docs: http://localhost:8000/docs
- API Redoc: http://localhost:8000/redoc

---

### Option 2: Docker Setup (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Services will be available at:
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Database: localhost:5432

---

## 📋 Running Tests

```bash
# Install test dependencies
cd backend
pip install pytest pytest-cov pytest-asyncio

# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_api.py
```

---

## 🏗️ Project Structure

```
Mr.DoctorIA/
├── backend/          # FastAPI application
├── frontend/         # React application
├── ml_models/        # ML training & inference
├── tests/            # Test suite
├── docs/             # Documentation
└── docker-compose.yml
```

---

## 📚 Documentation

- **[Architecture](docs/ARCHITECTURE.md)** - System design and components
- **[API Reference](docs/API.md)** - All available endpoints
- **[Clinical Validation](docs/CLINICAL_VALIDATION.md)** - ML metrics and validation
- **[Deployment](docs/DEPLOYMENT.md)** - Production deployment guide

---

## 🔧 Development Workflow

1. Create a feature branch
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make changes following code style guidelines
   - **Python**: Follow PEP 8 (use `black` for formatting)
   - **JavaScript**: Follow ESLint rules

3. Format code
   ```bash
   # Backend
   black backend/
   isort backend/
   
   # Frontend
   npm run format
   ```

4. Run tests
   ```bash
   pytest
   npm run test
   ```

5. Push and create pull request

---

## 🐛 Common Issues

### Port Already in Use
```bash
# Find and kill process on port 8000
lsof -i :8000
kill -9 <PID>
```

### Database Connection Error
```bash
# Check PostgreSQL is running
psql -U postgres  # Should connect successfully

# Reset connection
docker-compose restart postgres
```

### Node Modules Issues
```bash
rm -rf node_modules package-lock.json
npm install
```

---

## 🛠️ Environment Variables

Copy `.env.example` to `.env` and update values:
```bash
cp .env.example .env
```

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT secret (change in production!)
- `VITE_API_URL` - Backend API URL

---

## 📞 Need Help?

1. Check the documentation in `/docs` folder
2. Review test files for usage examples
3. Check API documentation at `/docs` (Swagger UI)

---

## 🎯 Next Steps

1. Install dependencies and run locally
2. Explore the API documentation
3. Review the architecture diagram
4. Start implementing clinical features
5. Add ML models for your use case

---

**Ready to build? Let's go!** 🏥🤖

Last Updated: March 2026
