import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Intercept to add token if available
apiClient.interceptors.request.use((config) => {
  try {
    const saved = localStorage.getItem('sentra_user');
    if (saved) {
      const parsed = JSON.parse(saved);
      if (parsed.token) {
        config.headers.Authorization = `Bearer ${parsed.token}`;
      }
    }
  } catch (e) {
    // Ignore storage parse error
  }
  return config;
});

// 1. Health
export const checkHealth = async () => {
  const response = await apiClient.get('/health');
  return response.data;
};

// 2. Authentication API
export const authLogin = async (email, password) => {
  const response = await apiClient.post('/api/auth/login', { email, password });
  return response.data;
};

export const authRegister = async (name, email, password) => {
  const response = await apiClient.post('/api/auth/register', { name, email, password });
  return response.data;
};

// 3. Ingestion & Detection API
export const getDashboardSummary = async () => {
  const response = await apiClient.get('/api/detection/dashboard-summary');
  return response.data;
};

export const uploadLogsFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await apiClient.post('/api/detection/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

export const useSampleDataset = async () => {
  const response = await apiClient.post('/api/detection/use-sample');
  return response.data;
};

export const resetDataset = async () => {
  const response = await apiClient.post('/api/detection/reset');
  return response.data;
};

export const getDetectionMetrics = async () => {
  const response = await apiClient.get('/api/detection/metrics');
  return response.data;
};

// 4. Incidents API
export const getIncidents = async () => {
  const response = await apiClient.get('/api/incidents/');
  return response.data;
};

export const getIncidentDetails = async (incidentId) => {
  const response = await apiClient.get(`/api/incidents/${incidentId}`);
  return response.data;
};

export const getIncidentGraph = async (incidentId) => {
  const response = await apiClient.get(`/api/incidents/${incidentId}/graph`);
  return response.data;
};

// 5. Human-in-the-Loop Actions & Audit Log API
export const getPendingActions = async () => {
  const response = await apiClient.get('/api/actions/pending');
  return response.data;
};

export const decideAction = async ({ incidentId, decision, notes = '', analystName = '', analystEmail = '' }) => {
  const response = await apiClient.post('/api/actions/decide', {
    incident_id: incidentId,
    decision: decision,
    notes: notes,
    analyst_name: analystName,
    analyst_email: analystEmail
  });
  return response.data;
};

export const getAuditLog = async () => {
  const response = await apiClient.get('/api/actions/audit-log');
  return response.data;
};

export default apiClient;
