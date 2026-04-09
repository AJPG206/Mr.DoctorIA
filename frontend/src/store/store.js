// Store management using Zustand
import { create } from 'zustand';

export const usePatientStore = create((set) => ({
  patients: [],
  loading: false,
  error: null,
  currentPatient: null,
  
  setPatients: (patients) => set({ patients }),
  setCurrentPatient: (patient) => set({ currentPatient: patient }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
}));

export const usePredictionStore = create((set) => ({
  predictions: [],
  loading: false,
  error: null,
  
  setPredictions: (predictions) => set({ predictions }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
}));
