FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Built from the project root (see docker-compose.yml)
# Copy requirements
COPY backend/requirements.txt ./backend/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy application code
COPY backend ./backend
COPY ml_models ./ml_models
COPY training_results_phase2.json .

# Expose port
EXPOSE 8000

# Run application
CMD ["python", "backend/main.py"]
