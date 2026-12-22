// API Service for backend communication
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Patient endpoints
export const patientService = {
  getAll: (skip = 0, limit = 100) =>
    apiClient.get('/api/v1/patients/', { params: { skip, limit } }),
  getById: (patientId) =>
    apiClient.get(`/api/v1/patients/${patientId}`),
  create: (patientData) =>
    apiClient.post('/api/v1/patients/', patientData),
};

// Prediction endpoints
export const predictionService = {
  getAll: () =>
    apiClient.get('/api/v1/predictions/'),
  getById: (predictionId) =>
    apiClient.get(`/api/v1/predictions/${predictionId}`),
  getByPatient: (patientId) =>
    apiClient.get(`/api/v1/predictions/patient/${patientId}`),
  create: (predictionData) =>
    apiClient.post('/api/v1/predictions/', predictionData),
  validate: (predictionId) =>
    apiClient.patch(`/api/v1/predictions/${predictionId}/validate`),
};

// Voice transcription endpoint
export const transcriptionService = {
  create: (audio) => {
    const form = new FormData();
    form.append('audio', audio, 'voz');
    return apiClient.post('/api/v1/transcriptions', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

// Health check
export const healthCheck = () =>
  apiClient.get('/health');

export default apiClient;
