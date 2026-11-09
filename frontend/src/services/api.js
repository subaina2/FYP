import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const checkHealth = async () => {
  const response = await apiClient.get('/health');
  return response.data;
};

export const getIncidents = async () => {
  const response = await apiClient.get('/api/incidents');
  return response.data;
};

export const getMetrics = async () => {
  const response = await apiClient.get('/api/detection/metrics');
  return response.data;
};

export default apiClient;

