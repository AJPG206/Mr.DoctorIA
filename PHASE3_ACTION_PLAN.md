# 📋 PLAN DE ACCIÓN - FASE 3: FRONTEND IMPLEMENTATION

**Documento**: Plan de ejecución paso a paso para Frontend React  
**Tiempo estimado**: 2-3 horas  
**Dificultad**: Intermedia (React conocimiento requerido)  
**Objetivo**: Sistema completo listo para Hackathon Demo  

---

## 📊 RESUMEN DE TAREAS

| # | Tarea | Tiempo | Prioridad | Status |
|---|-------|--------|-----------|--------|
| 1 | Setup API Service | 15 min | 🔴 CRÍTICA | 📦 TODO |
| 2 | Auth Store (Zustand) | 15 min | 🔴 CRÍTICA | 📦 TODO |
| 3 | Login Page | 30 min | 🔴 CRÍTICA | 📦 TODO |
| 4 | Prediction Store | 15 min | 🟠 ALTA | 📦 TODO |
| 5 | Dashboard Page | 30 min | 🟠 ALTA | 📦 TODO |
| 6 | Prediction Form | 45 min | 🟠 ALTA | 📦 TODO |
| 7 | Results Display | 30 min | 🟠 ALTA | 📦 TODO |
| 8 | Improvements | 30 min | 🟡 MEDIA | 📦 TODO |
| **TOTAL** | | **3 horas** | | |

---

## 1️⃣ API SERVICE LAYER (15 min)

**Ubicación**: `frontend/src/services/api.js`

**Propósito**: Configurar axios con JWT y manejo de errores

```javascript
// frontend/src/services/api.js

import axios from 'axios';

// Crear instancia de axios con baseURL
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1',
  timeout: 10000,
});

// ==================== INTERCEPTORS ====================

// Request interceptor - Agregar JWT token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('jwt_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - Manejo de errores
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      // Token expirado o inválido
      localStorage.removeItem('jwt_token');
      window.location.href = '/login';
    }
    
    const message = error.response?.data?.detail || error.message;
    console.error('API Error:', message);
    
    return Promise.reject({
      status: error.response?.status,
      message: message,
      data: error.response?.data,
    });
  }
);

// ==================== API CALLS ====================

export const authAPI = {
  // Login endpoint
  login: (username, password) =>
    api.post('/auth/login', { username, password }),
};

export const predictionsAPI = {
  // Create prediction
  create: (patientData) =>
    api.post('/predictions/', patientData),
  
  // Get prediction by ID
  getById: (predictionId) =>
    api.get(`/predictions/${predictionId}`),
  
  // Get patient prediction history
  getHistory: (patientId) =>
    api.get(`/predictions/patient/${patientId}`),
  
  // Validate/review prediction
  validate: (predictionId, notes) =>
    api.patch(`/predictions/${predictionId}/validate`, { notes }),
  
  // Get clinical metrics
  getMetrics: () =>
    api.get('/predictions/metrics/summary'),
};

export default api;
```

**✅ Checklist**:
- [ ] Crear archivo api.js en frontend/src/services/
- [ ] Configurar baseURL hacia backend (localhost:8000)
- [ ] Implementar JWT interceptor
- [ ] Implementar error handling (401 → logout)
- [ ] Exportar authAPI y predictionsAPI

---

## 2️⃣ ZUSTAND AUTH STORE (15 min)

**Ubicación**: `frontend/src/store/authStore.js`

**Propósito**: Gestionar estado global de autenticación

```javascript
// frontend/src/store/authStore.js

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { authAPI } from '../services/api';

export const useAuthStore = create(
  persist(
    (set) => ({
      // State
      token: null,
      user: null,
      isLoading: false,
      error: null,
      isAuthenticated: false,

      // Actions
      login: async (username, password) => {
        set({ isLoading: true, error: null });
        try {
          const response = await authAPI.login(username, password);
          const token = response.access_token;
          
          // Guardar token
          localStorage.setItem('jwt_token', token);
          
          // Extraer user info del JWT (opcional)
          const payload = JSON.parse(
            atob(token.split('.')[1])
          );
          
          set({
            token,
            user: {
              id: payload.sub,
              role: payload.role || 'user',
            },
            isAuthenticated: true,
            isLoading: false,
          });
          
          return true;
        } catch (error) {
          set({
            error: error.message,
            isLoading: false,
          });
          return false;
        }
      },

      logout: () => {
        localStorage.removeItem('jwt_token');
        set({
          token: null,
          user: null,
          isAuthenticated: false,
          error: null,
        });
      },

      setError: (error) => set({ error }),
      clearError: () => set({ error: null }),
    }),
    {
      name: 'auth-store',
      getStorage: () => localStorage,
    }
  )
);
```

**✅ Checklist**:
- [ ] Crear archivo authStore.js
- [ ] Implementar login action con JWT
- [ ] Implementar logout action
- [ ] Usar persist middleware (guardar en localStorage)
- [ ] Extraer user info del JWT payload

---

## 3️⃣ LOGIN PAGE (30 min)

**Ubicación**: `frontend/src/pages/LoginPage.jsx`

**Propósito**: Formulario JWT login

```javascript
// frontend/src/pages/LoginPage.jsx

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  TextField,
  Button,
  Box,
  Alert,
  CircularProgress,
  Typography,
} from '@mui/material';
import { useAuthStore } from '../store/authStore';

export default function LoginPage() {
  const navigate = useNavigate();
  const { login, isLoading, error } = useAuthStore();
  
  const [formData, setFormData] = useState({
    username: 'demo',
    password: 'demo',
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    const success = await login(
      formData.username,
      formData.password
    );
    
    if (success) {
      navigate('/dashboard');
    }
  };

  return (
    <Container maxWidth="sm">
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          alignItems: 'center',
          minHeight: '100vh',
        }}
      >
        <Paper
          elevation={3}
          sx={{
            padding: 4,
            width: '100%',
            borderRadius: 2,
          }}
        >
          <Typography
            variant="h4"
            component="h1"
            gutterBottom
            align="center"
            sx={{ marginBottom: 3, fontWeight: 'bold' }}
          >
            🏥 Mr.DoctorIA
          </Typography>

          <Typography
            variant="body2"
            color="textSecondary"
            align="center"
            sx={{ marginBottom: 3 }}
          >
            AI-Powered Healthcare Automation
          </Typography>

          {error && (
            <Alert severity="error" sx={{ marginBottom: 2 }}>
              {error}
            </Alert>
          )}

          <form onSubmit={handleSubmit}>
            <TextField
              fullWidth
              label="Username"
              name="username"
              type="text"
              value={formData.username}
              onChange={handleChange}
              margin="normal"
              disabled={isLoading}
              placeholder="demo"
            />

            <TextField
              fullWidth
              label="Password"
              name="password"
              type="password"
              value={formData.password}
              onChange={handleChange}
              margin="normal"
              disabled={isLoading}
              placeholder="demo"
            />

            <Button
              fullWidth
              variant="contained"
              color="primary"
              type="submit"
              sx={{ marginTop: 3, padding: '10px 0' }}
              disabled={isLoading}
            >
              {isLoading ? (
                <>
                  <CircularProgress size={20} sx={{ marginRight: 1 }} />
                  Logging in...
                </>
              ) : (
                'Login'
              )}
            </Button>
          </form>

          <Typography
            variant="caption"
            display="block"
            sx={{ marginTop: 2, textAlign: 'center', color: 'gray' }}
          >
            Demo credentials: demo / demo
          </Typography>
        </Paper>
      </Box>
    </Container>
  );
}
```

**✅ Checklist**:
- [ ] Crear LoginPage.jsx
- [ ] Form fields: username, password
- [ ] Conectar con useAuthStore
- [ ] Redirect to /dashboard on success
- [ ] Error display
- [ ] Loading state

---

## 4️⃣ PREDICTION STORE (15 min)

**Ubicación**: `frontend/src/store/predictionStore.js`

```javascript
// frontend/src/store/predictionStore.js

import { create } from 'zustand';
import { predictionsAPI } from '../services/api';

export const usePredictionStore = create((set, get) => ({
  // State
  predictions: [],
  currentPrediction: null,
  isLoading: false,
  error: null,

  // Actions
  createPrediction: async (patientData) => {
    set({ isLoading: true, error: null });
    try {
      const response = await predictionsAPI.create(patientData);
      
      set((state) => ({
        predictions: [response, ...state.predictions],
        currentPrediction: response,
        isLoading: false,
      }));
      
      return response;
    } catch (error) {
      set({
        error: error.message,
        isLoading: false,
      });
      throw error;
    }
  },

  getPredictionHistory: async (patientId) => {
    set({ isLoading: true, error: null });
    try {
      const response = await predictionsAPI.getHistory(patientId);
      
      set({
        predictions: response,
        isLoading: false,
      });
      
      return response;
    } catch (error) {
      set({
        error: error.message,
        isLoading: false,
      });
      throw error;
    }
  },

  setCurrentPrediction: (prediction) =>
    set({ currentPrediction: prediction }),

  clearError: () => set({ error: null }),
}));
```

**✅ Checklist**:
- [ ] Crear predictionStore.js
- [ ] Implementar createPrediction action
- [ ] Implementar getPredictionHistory action
- [ ] Manejo de estado loading/error

---

## 5️⃣ DASHBOARD PAGE (30 min)

**Ubicación**: `frontend/src/pages/DashboardPage.jsx`

```javascript
// frontend/src/pages/DashboardPage.jsx

import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Grid,
  Paper,
  Button,
  Typography,
  Box,
  Card,
  CardContent,
  Chip,
  Alert,
} from '@mui/material';
import { useAuthStore } from '../store/authStore';
import { usePredictionStore } from '../store/predictionStore';

export default function DashboardPage() {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const { predictions, getPredictionHistory } = usePredictionStore();
  const [patientId, setPatientId] = useState('PATIENT_001');

  useEffect(() => {
    // Cargar historial al montar
    getPredictionHistory(patientId);
  }, [patientId]);

  const getChipColor = (significance) => {
    switch (significance) {
      case 'HIGH':
        return 'error';
      case 'MODERATE':
        return 'warning';
      case 'LOW':
        return 'success';
      default:
        return 'default';
    }
  };

  return (
    <Container maxWidth="lg" sx={{ paddingY: 4 }}>
      {/* Header */}
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: 4,
        }}
      >
        <div>
          <Typography variant="h4" component="h1" sx={{ fontWeight: 'bold' }}>
            Dashboard
          </Typography>
          <Typography variant="body2" color="textSecondary">
            Welcome, {user?.id || 'User'}
          </Typography>
        </div>
        <Button
          variant="contained"
          color="error"
          onClick={() => {
            logout();
            navigate('/login');
          }}
        >
          Logout
        </Button>
      </Box>

      {/* Action Buttons */}
      <Grid container spacing={2} sx={{ marginBottom: 4 }}>
        <Grid item xs={12} sm={6}>
          <Button
            fullWidth
            variant="contained"
            color="primary"
            size="large"
            onClick={() => navigate('/predict')}
          >
            ➕ New Prediction
          </Button>
        </Grid>
        <Grid item xs={12} sm={6}>
          <Button
            fullWidth
            variant="outlined"
            size="large"
            onClick={() => navigate('/patients')}
          >
            👥 Patient Management
          </Button>
        </Grid>
      </Grid>

      {/* Recent Predictions */}
      <Paper sx={{ padding: 2 }}>
        <Typography variant="h6" sx={{ marginBottom: 2 }}>
          📊 Recent Predictions
        </Typography>

        {predictions.length === 0 ? (
          <Alert severity="info">
            No predictions yet. Create one to get started!
          </Alert>
        ) : (
          <Grid container spacing={2}>
            {predictions.slice(0, 6).map((prediction) => (
              <Grid item xs={12} sm={6} key={prediction.prediction_id}>
                <Card>
                  <CardContent>
                    <Typography color="textSecondary" gutterBottom>
                      Prediction #{prediction.prediction_id}
                    </Typography>

                    <Typography variant="h6" sx={{ marginBottom: 1 }}>
                      {prediction.diagnosis}
                    </Typography>

                    <Box sx={{ marginBottom: 2 }}>
                      <Chip
                        label={`${prediction.confidence.toFixed(1)}% Confidence`}
                        color="primary"
                        variant="outlined"
                      />
                      {' '}
                      <Chip
                        label={prediction.clinical_significance}
                        color={getChipColor(
                          prediction.clinical_significance
                        )}
                      />
                    </Box>

                    <Typography
                      variant="caption"
                      color="textSecondary"
                    >
                      {new Date(prediction.created_at).toLocaleString()}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        )}
      </Paper>
    </Container>
  );
}
```

**✅ Checklist**:
- [ ] Crear DashboardPage.jsx
- [ ] Display recent predictions
- [ ] New Prediction button → /predict
- [ ] Logout button
- [ ] Patient Management link
- [ ] Color-coded significance badges

---

## 6️⃣ PREDICTION FORM PAGE (45 min)

**Ubicación**: `frontend/src/pages/PredictionPage.jsx`

**También necesita**: `frontend/src/components/SymptomForm.jsx`

```javascript
// frontend/src/pages/PredictionPage.jsx

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  Button,
  Box,
  Stepper,
  Step,
  StepLabel,
  Alert,
  CircularProgress,
  Typography,
} from '@mui/material';
import { usePredictionStore } from '../store/predictionStore';
import SymptomForm from '../components/SymptomForm';

const steps = ['Patient Info', 'Symptoms', 'Review'];

export default function PredictionPage() {
  const navigate = useNavigate();
  const { createPrediction, isLoading, error } = usePredictionStore();
  
  const [activeStep, setActiveStep] = useState(0);
  const [formData, setFormData] = useState({
    age: 45,
    gender: 'M',
    symptoms: [],
    severity: 5,
  });

  const handleNext = async () => {
    if (activeStep === steps.length - 1) {
      // Submit prediction
      try {
        const result = await createPrediction(formData);
        // Navigate to results
        navigate(`/results/${result.prediction_id}`, {
          state: { prediction: result },
        });
      } catch (err) {
        console.error('Prediction failed:', err);
      }
    } else {
      setActiveStep((prev) => prev + 1);
    }
  };

  const handleBack = () => {
    setActiveStep((prev) => prev - 1);
  };

  const handleFormChange = (field, value) => {
    setFormData((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  return (
    <Container maxWidth="md" sx={{ paddingY: 4 }}>
      <Typography variant="h4" sx={{ marginBottom: 4 }}>
        New Prediction
      </Typography>

      <Stepper activeStep={activeStep} sx={{ marginBottom: 4 }}>
        {steps.map((label) => (
          <Step key={label}>
            <StepLabel>{label}</StepLabel>
          </Step>
        ))}
      </Stepper>

      {error && (
        <Alert severity="error" sx={{ marginBottom: 2 }}>
          {error}
        </Alert>
      )}

      <Paper sx={{ padding: 3, marginBottom: 3 }}>
        <SymptomForm
          step={activeStep}
          formData={formData}
          onChange={handleFormChange}
        />
      </Paper>

      <Box sx={{ display: 'flex', gap: 1 }}>
        <Button
          disabled={activeStep === 0 || isLoading}
          onClick={handleBack}
        >
          Back
        </Button>
        <Button
          variant="contained"
          onClick={handleNext}
          disabled={isLoading}
        >
          {isLoading ? (
            <>
              <CircularProgress size={20} sx={{ marginRight: 1 }} />
              Processing...
            </>
          ) : activeStep === steps.length - 1 ? (
            'Submit Prediction'
          ) : (
            'Next'
          )}
        </Button>
      </Box>
    </Container>
  );
}
```

**Component**: SymptomForm

```javascript
// frontend/src/components/SymptomForm.jsx

import {
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Slider,
  Box,
  Typography,
  FormGroup,
  FormControlLabel,
  Checkbox,
} from '@mui/material';

const symptoms = [
  { id: 'E_65', name: 'Headache' },
  { id: 'E_63', name: 'Fever' },
  { id: 'E_28', name: 'Cough' },
  { id: 'E_48', name: 'Fatigue' },
  { id: 'E_130', name: 'Chills' },
];

export default function SymptomForm({ step, formData, onChange }) {
  if (step === 0) {
    // Patient Info
    return (
      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
        <TextField
          label="Patient Age"
          type="number"
          value={formData.age}
          onChange={(e) => onChange('age', parseInt(e.target.value))}
          inputProps={{ min: 0, max: 150 }}
          fullWidth
        />

        <FormControl fullWidth>
          <InputLabel>Gender</InputLabel>
          <Select
            value={formData.gender}
            label="Gender"
            onChange={(e) => onChange('gender', e.target.value)}
          >
            <MenuItem value="M">Male</MenuItem>
            <MenuItem value="F">Female</MenuItem>
            <MenuItem value="O">Other</MenuItem>
          </Select>
        </FormControl>
      </Box>
    );
  }

  if (step === 1) {
    // Symptoms Selection
    return (
      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
        <Typography variant="subtitle1">Select Symptoms</Typography>

        <FormGroup>
          {symptoms.map((symptom) => (
            <FormControlLabel
              key={symptom.id}
              control={
                <Checkbox
                  checked={formData.symptoms.includes(symptom.id)}
                  onChange={(e) => {
                    const newSymptoms = e.target.checked
                      ? [...formData.symptoms, symptom.id]
                      : formData.symptoms.filter((s) => s !== symptom.id);
                    onChange('symptoms', newSymptoms);
                  }}
                />
              }
              label={symptom.name}
            />
          ))}
        </FormGroup>

        <Box sx={{ marginTop: 2 }}>
          <Typography gutterBottom>
            Severity: {formData.severity}/10
          </Typography>
          <Slider
            value={formData.severity}
            onChange={(e, value) => onChange('severity', value)}
            min={1}
            max={10}
            marks
            valueLabelDisplay="auto"
          />
        </Box>
      </Box>
    );
  }

  // Review
  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
      <Typography variant="subtitle1">Review Information</Typography>

      <Box sx={{ padding: 2, backgroundColor: '#f5f5f5', borderRadius: 1 }}>
        <Typography>
          <strong>Age:</strong> {formData.age} years
        </Typography>
        <Typography>
          <strong>Gender:</strong> {formData.gender}
        </Typography>
        <Typography>
          <strong>Symptoms:</strong> {formData.symptoms.length} selected
        </Typography>
        <Typography>
          <strong>Severity:</strong> {formData.severity}/10
        </Typography>
      </Box>

      <Typography variant="body2" color="textSecondary">
        Click "Submit Prediction" to process with our ML model.
      </Typography>
    </Box>
  );
}
```

**✅ Checklist**:
- [ ] Crear PredictionPage.jsx (stepper form)
- [ ] Crear SymptomForm.jsx (reusable component)
- [ ] Step 0: Patient info (age, gender)
- [ ] Step 1: Symptom selection
- [ ] Step 2: Review before submit
- [ ] Conectar con createPrediction action

---

## 7️⃣ RESULTS DISPLAY (30 min)

**Ubicación**: `frontend/src/pages/ResultsPage.jsx`

**También necesita**: `frontend/src/components/ResultsChart.jsx`

```javascript
// frontend/src/pages/ResultsPage.jsx

import { useLocation, useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  Button,
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  Chip,
  Alert,
  Tabs,
  Tab,
} from '@mui/material';
import { useState } from 'react';
import ResultsChart from '../components/ResultsChart';

export default function ResultsPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const prediction = location.state?.prediction;
  const [tabValue, setTabValue] = useState(0);

  if (!prediction) {
    return (
      <Container>
        <Alert severity="error">
          No prediction data found. Please create a new prediction.
        </Alert>
      </Container>
    );
  }

  const getSignificanceColor = (sig) => {
    switch (sig) {
      case 'HIGH':
        return 'error';
      case 'MODERATE':
        return 'warning';
      case 'LOW':
        return 'success';
      default:
        return 'info';
    }
  };

  return (
    <Container maxWidth="lg" sx={{ paddingY: 4 }}>
      <Typography variant="h4" sx={{ marginBottom: 2 }}>
        Prediction Results
      </Typography>

      {/* Summary Card */}
      <Paper sx={{ padding: 3, marginBottom: 3 }}>
        <Grid container spacing={2}>
          <Grid item xs={12} sm={6}>
            <Typography color="textSecondary" gutterBottom>
              Predicted Diagnosis
            </Typography>
            <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
              {prediction.diagnosis}
            </Typography>
          </Grid>

          <Grid item xs={12} sm={6}>
            <Typography color="textSecondary" gutterBottom>
              Confidence Score
            </Typography>
            <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
              {prediction.confidence.toFixed(1)}%
            </Typography>
          </Grid>

          <Grid item xs={12} sm={4}>
            <Chip
              label={`Significance: ${prediction.clinical_significance}`}
              color={getSignificanceColor(prediction.clinical_significance)}
              sx={{ width: '100%', padding: 2 }}
            />
          </Grid>

          <Grid item xs={12} sm={4}>
            <Chip
              label={`Status: ${prediction.validation?.is_valid ? '✅ VALID' : '⚠️ REVIEW'}`}
              color={prediction.validation?.is_valid ? 'success' : 'warning'}
              sx={{ width: '100%', padding: 2 }}
            />
          </Grid>

          <Grid item xs={12} sm={4}>
            <Typography variant="body2" color="textSecondary">
              Model: {prediction.model_used}
            </Typography>
          </Grid>
        </Grid>
      </Paper>

      {/* Tabs */}
      <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
        <Tab label="Chart" />
        <Tab label="Metrics" />
        <Tab label="Details" />
      </Tabs>

      {/* Tab Content */}
      <Paper sx={{ padding: 2, marginTop: 2 }}>
        {tabValue === 0 && <ResultsChart prediction={prediction} />}

        {tabValue === 1 && (
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6}>
              <Card>
                <CardContent>
                  <Typography color="textSecondary" gutterBottom>
                    Sensitivity
                  </Typography>
                  <Typography variant="h6">
                    {prediction.metrics?.sensitivity?.toFixed(1)}%
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6}>
              <Card>
                <CardContent>
                  <Typography color="textSecondary" gutterBottom>
                    Specificity
                  </Typography>
                  <Typography variant="h6">
                    {prediction.metrics?.specificity?.toFixed(1)}%
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6}>
              <Card>
                <CardContent>
                  <Typography color="textSecondary" gutterBottom>
                    PPV
                  </Typography>
                  <Typography variant="h6">
                    {prediction.metrics?.ppv?.toFixed(1)}%
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6}>
              <Card>
                <CardContent>
                  <Typography color="textSecondary" gutterBottom>
                    NPV
                  </Typography>
                  <Typography variant="h6">
                    {prediction.metrics?.npv?.toFixed(1)}%
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        )}

        {tabValue === 2 && (
          <Box sx={{ whiteSpace: 'pre-wrap', fontFamily: 'monospace' }}>
            {JSON.stringify(prediction, null, 2)}
          </Box>
        )}
      </Paper>

      {/* Actions */}
      <Box sx={{ marginTop: 3, display: 'flex', gap: 1 }}>
        <Button
          variant="contained"
          color="primary"
          onClick={() => navigate('/dashboard')}
        >
          Back to Dashboard
        </Button>
        <Button
          variant="outlined"
          onClick={() => navigate('/predict')}
        >
          New Prediction
        </Button>
      </Box>
    </Container>
  );
}
```

**Component**: ResultsChart

```javascript
// frontend/src/components/ResultsChart.jsx

import { Box, Paper, Typography } from '@mui/material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  LineChart,
  Line,
} from 'recharts';

export default function ResultsChart({ prediction }) {
  const data = [
    {
      name: prediction.diagnosis,
      confidence: prediction.confidence,
      threshold: 85,
    },
  ];

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
      <Paper sx={{ padding: 2 }}>
        <Typography variant="subtitle1" sx={{ marginBottom: 2 }}>
          Confidence vs. Clinical Threshold
        </Typography>

        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis domain={[0, 100]} />
            <Tooltip />
            <Legend />
            <Bar dataKey="confidence" fill="#1976d2" name="Confidence" />
            <Bar dataKey="threshold" fill="#d32f2f" name="Threshold (85%)" />
          </BarChart>
        </ResponsiveContainer>
      </Paper>

      <Paper sx={{ padding: 2, textAlign: 'center' }}>
        {prediction.confidence >= 85 ? (
          <Box sx={{ color: 'green' }}>
            <Typography variant="h6">✅ ABOVE THRESHOLD</Typography>
            <Typography variant="body2">
              This prediction meets clinical validation requirements
            </Typography>
          </Box>
        ) : (
          <Box sx={{ color: 'red' }}>
            <Typography variant="h6">⚠️ BELOW THRESHOLD</Typography>
            <Typography variant="body2">
              Review recommended - confidence below 85%
            </Typography>
          </Box>
        )}
      </Paper>
    </Box>
  );
}
```

**✅ Checklist**:
- [ ] Crear ResultsPage.jsx
- [ ] Crear ResultsChart.jsx
- [ ] Display diagnosis y confidence
- [ ] Tabbed view (Chart, Metrics, Details)
- [ ] Clinical metrics display
- [ ] Back to Dashboard button

---

## 8️⃣ APP ROUTING (20 min)

**Ubicación**: `frontend/src/App.jsx`

```javascript
// frontend/src/App.jsx

import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from './store/authStore';

// Pages
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import PredictionPage from './pages/PredictionPage';
import ResultsPage from './pages/ResultsPage';

// Protected Route Component
function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuthStore();
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  
  return children;
}

function App() {
  const { isAuthenticated } = useAuthStore();

  return (
    <BrowserRouter>
      <Routes>
        {/* Public Routes */}
        <Route
          path="/login"
          element={isAuthenticated ? <Navigate to="/dashboard" /> : <LoginPage />}
        />

        {/* Protected Routes */}
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/predict"
          element={
            <ProtectedRoute>
              <PredictionPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/results/:predictionId"
          element={
            <ProtectedRoute>
              <ResultsPage />
            </ProtectedRoute>
          }
        />

        {/* Redirect */}
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
```

**✅ Checklist**:
- [ ] Crear routing con React Router
- [ ] ProtectedRoute component
- [ ] Redirect to login if not authenticated
- [ ] Redirect to dashboard on login

---

## 9️⃣ ACTUALIZAR MAIN.JSX (5 min)

**Ubicación**: `frontend/src/main.jsx`

```javascript
// frontend/src/main.jsx

import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

---

## 🔟 TESTING & DEPLOYMENT

### Test Frontend
```bash
cd frontend
npm run dev

# Esperado:
# ✓ Vite dev server running on http://localhost:5173
# ✓ Client connected
```

### Flujo Completo Test

1. **Login**
   ```
   Navigate to http://localhost:5173
   → Login with: demo / demo
   → Should redirect to /dashboard
   ```

2. **Create Prediction**
   ```
   → Click "New Prediction"
   → Fill PatientInfo (Age 45, Gender M)
   → Select symptoms (Headache, Fever)
   → Set severity 7/10
   → Click "Submit"
   ```

3. **View Results**
   ```
   → Should show diagnosis with confidence
   → Display chart and metrics
   → Show validation status
   ```

4. **Logout**
   ```
   → Click Logout
   → Should redirect to /login
   ```

---

## ✅ FINAL CHECKLIST

### Archivos a Crear
- [ ] `frontend/src/services/api.js` (150 lines)
- [ ] `frontend/src/store/authStore.js` (80 lines)
- [ ] `frontend/src/store/predictionStore.js` (80 lines)
- [ ] `frontend/src/pages/LoginPage.jsx` (100 lines)
- [ ] `frontend/src/pages/DashboardPage.jsx` (120 lines)
- [ ] `frontend/src/pages/PredictionPage.jsx` (100 lines)
- [ ] `frontend/src/pages/ResultsPage.jsx` (150 lines)
- [ ] `frontend/src/components/SymptomForm.jsx` (120 lines)
- [ ] `frontend/src/components/ResultsChart.jsx` (80 lines)
- [ ] Actualizar `frontend/src/App.jsx` (50 lines)

### Total: ~1100 líneas de código

### Verificación
- [ ] npm run dev ejecuta sin errores
- [ ] Frontend en http://localhost:5173 accesible
- [ ] Backend en http://localhost:8000/health responde
- [ ] Login funciona con JWT
- [ ] Prediction form funciona
- [ ] Results display correctamente
- [ ] Logout funciona

---

## 🎉 RESULTADO FINAL

**Después de completar este plan**:

✅ Sistema completo funcional
✅ 6 páginas React implementadas
✅ JWT authentication integrado
✅ ML predictions funcionando
✅ HIPAA audit logging activo
✅ Listo para Hackathon Demo
✅ Producción ready (con ajustes menores)

**Tiempo total**: 2-3 horas (dependiendo experiencia React)

**Next**: Deploy a producción o FASE 3B (ML improvement)

---

**¡Adelante! 🚀**

