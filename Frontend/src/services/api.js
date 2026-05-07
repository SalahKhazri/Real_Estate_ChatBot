import axios from 'axios';

const API_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const sendMessage = async (message, history = [], sessionId = 'default') => {
  const response = await api.post('/chat', {
    message,
    conversation_history: history,
    session_id: sessionId,
  });
  return response.data;
};

export const getProperties = async (filters = {}) => {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null) {
      params.append(key, value);
    }
  });
  const response = await api.get(`/properties?${params.toString()}`);
  return response.data;
};

export const getAgenceInfo = async () => {
  const response = await api.get('/agence');
  return response.data;
};

export default api;