import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API_BASE = `${BACKEND_URL}/api`;

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Universe API
export const universeApi = {
  getMetrics: () => api.get('/universe/metrics'),
  getSnapshot: (limit = 100) => api.get(`/universe/snapshot?limit=${limit}`),
  start: () => api.post('/universe/start'),
  stop: () => api.post('/universe/stop'),
  reset: (count = 25) => api.post(`/universe/reset?count=${count}`),
  step: () => api.post('/universe/step'),
};

// Agents API
export const agentsApi = {
  list: (aliveOnly = true, limit = 100) => 
    api.get(`/agents?alive_only=${aliveOnly}&limit=${limit}`),
  get: (id) => api.get(`/agents/${id}`),
  create: (data) => api.post('/agents', data),
  update: (id, data) => api.patch(`/agents/${id}`, data),
  delete: (id) => api.delete(`/agents/${id}`),
};

// Chat API (Mother AI)
export const chatApi = {
  send: (message, sessionId = 'default') => 
    api.post('/chat', { message, session_id: sessionId }),
  getHistory: (sessionId = 'default', limit = 50) =>
    api.get(`/chat/history?session_id=${sessionId}&limit=${limit}`),
  clearHistory: (sessionId = 'default') =>
    api.delete(`/chat/history?session_id=${sessionId}`),
};

// Projects API
export const projectsApi = {
  list: () => api.get('/projects'),
  get: (id) => api.get(`/projects/${id}`),
  create: (data) => api.post('/projects', data),
  delete: (id) => api.delete(`/projects/${id}`),
};

// Societies API
export const societiesApi = {
  list: () => api.get('/societies'),
  get: (id) => api.get(`/societies/${id}`),
  create: (data) => api.post('/societies', data),
  addMember: (societyId, agentId) =>
    api.post(`/societies/${societyId}/members?agent_id=${agentId}`),
};

// Events API
export const eventsApi = {
  list: (eventType = null, limit = 100) => {
    let url = `/events?limit=${limit}`;
    if (eventType) url += `&event_type=${eventType}`;
    return api.get(url);
  },
  clear: () => api.delete('/events'),
};

// Health check
export const healthApi = {
  check: () => api.get('/health'),
};

export default api;
