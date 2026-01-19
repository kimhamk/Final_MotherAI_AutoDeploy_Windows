import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API_BASE = `${BACKEND_URL}/api`;

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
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
  list: (aliveOnly = true, limit = 100) => api.get(`/agents?alive_only=${aliveOnly}&limit=${limit}`),
  get: (id) => api.get(`/agents/${id}`),
  create: (data) => api.post('/agents', data),
  update: (id, data) => api.patch(`/agents/${id}`, data),
  delete: (id) => api.delete(`/agents/${id}`),
};

// Chat API (Mother AI)
export const chatApi = {
  send: (message, sessionId = 'default') => api.post('/chat', { message, session_id: sessionId }),
  getHistory: (sessionId = 'default', limit = 50) => api.get(`/chat/history?session_id=${sessionId}&limit=${limit}`),
  clearHistory: (sessionId = 'default') => api.delete(`/chat/history?session_id=${sessionId}`),
};

// Memory API
export const memoryApi = {
  getStats: () => api.get('/memory/stats'),
  createSnapshot: (label, notes) => api.post(`/memory/snapshot?label=${encodeURIComponent(label || '')}&notes=${encodeURIComponent(notes || '')}`),
  listSnapshots: (limit = 50, type = null) => {
    let url = `/memory/snapshots?limit=${limit}`;
    if (type) url += `&snapshot_type=${type}`;
    return api.get(url);
  },
  getSnapshot: (id) => api.get(`/memory/snapshots/${id}`),
  getTimeline: (params = {}) => {
    const query = new URLSearchParams();
    if (params.startTick) query.append('start_tick', params.startTick);
    if (params.endTick) query.append('end_tick', params.endTick);
    if (params.categories) query.append('categories', params.categories);
    if (params.minImportance) query.append('min_importance', params.minImportance);
    if (params.limit) query.append('limit', params.limit);
    return api.get(`/memory/timeline?${query.toString()}`);
  },
  getEpochs: (limit = 20) => api.get(`/memory/epochs?limit=${limit}`),
  getCurrentEpoch: () => api.get('/memory/epochs/current'),
  startEpoch: (name, description = '') => api.post(`/memory/epochs?name=${encodeURIComponent(name)}&description=${encodeURIComponent(description)}`),
  searchMemory: (query, type, tags, limit = 20) => {
    const params = new URLSearchParams();
    if (query) params.append('query', query);
    if (type) params.append('memory_type', type);
    if (tags) params.append('tags', tags);
    params.append('limit', limit);
    return api.get(`/memory/search?${params.toString()}`);
  },
  storeMemory: (type, title, content, importance = 0.5, tags = '') => 
    api.post(`/memory/store?memory_type=${type}&title=${encodeURIComponent(title)}&content=${encodeURIComponent(content)}&importance=${importance}&tags=${tags}`),
};

// Replay API
export const replayApi = {
  getRange: () => api.get('/replay/range'),
  getFrame: (tick) => api.get(`/replay/frame/${tick}`),
  createSession: (startTick, endTick = null) => {
    let url = `/replay/session?start_tick=${startTick}`;
    if (endTick) url += `&end_tick=${endTick}`;
    return api.post(url);
  },
};

// Alerts API
export const alertsApi = {
  list: (unresolvedOnly = true, limit = 50) => api.get(`/alerts?unresolved_only=${unresolvedOnly}&limit=${limit}`),
  acknowledge: (id) => api.post(`/alerts/${id}/acknowledge`),
  resolve: (id, notes = '') => api.post(`/alerts/${id}/resolve?notes=${encodeURIComponent(notes)}`),
};

// Intelligence API
export const intelligenceApi = {
  analyzePopulation: () => api.post('/intelligence/analyze/population'),
  analyzeAgent: (agentId) => api.post(`/intelligence/analyze/agent/${agentId}`),
  detectPatterns: () => api.post('/intelligence/patterns'),
  predict: (ticksAhead = 100) => api.post(`/intelligence/predict?ticks_ahead=${ticksAhead}`),
  generateReport: () => api.post('/intelligence/report'),
  ask: (question) => api.post(`/intelligence/ask?question=${encodeURIComponent(question)}`),
};

// Orchestration API (Phase 4)
export const orchestrationApi = {
  getStats: () => api.get('/orchestration/stats'),
  routeTask: (taskType, prompt, forceAgent = null) => {
    let url = `/orchestration/route?task_type=${taskType}&prompt=${encodeURIComponent(prompt)}`;
    if (forceAgent) url += `&force_agent=${forceAgent}`;
    return api.post(url);
  },
  getConsensus: (prompt, requireAuditor = false) => 
    api.post(`/orchestration/consensus?prompt=${encodeURIComponent(prompt)}&require_auditor=${requireAuditor}`),
  getAutoReports: (limit = 20) => api.get(`/orchestration/auto-reports?limit=${limit}`),
  compareEpochs: (epoch1Id, epoch2Id) => 
    api.post(`/orchestration/compare-epochs?epoch1_id=${epoch1Id}&epoch2_id=${epoch2Id}`),
};

// Governance API (Phase 6)
export const governanceApi = {
  injectEvent: (eventType, params = {}) => 
    api.post('/governance/inject', { event_type: eventType, params }),
  getInterventions: (limit = 50) => api.get(`/governance/interventions?limit=${limit}`),
  createScenario: (name, description, events) => 
    api.post(`/governance/scenario?name=${encodeURIComponent(name)}&description=${encodeURIComponent(description)}&events=${encodeURIComponent(JSON.stringify(events))}`),
  getScenarios: () => api.get('/governance/scenarios'),
  executeScenario: (scenarioId) => api.post(`/governance/scenario/${scenarioId}/execute`),
  getRecommendation: (context) => api.post(`/governance/recommend?context=${encodeURIComponent(context)}`),
};

// Decisions API
export const decisionsApi = {
  list: (limit = 50) => api.get(`/decisions?limit=${limit}`),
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
  addMember: (societyId, agentId) => api.post(`/societies/${societyId}/members?agent_id=${agentId}`),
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
