import React, { createContext, useContext, useState, useCallback } from 'react';

const UniverseContext = createContext(null);

export function UniverseProvider({ children }) {
  const [metrics, setMetrics] = useState({
    total_agents: 0,
    alive_agents: 0,
    dead_agents: 0,
    avg_energy: 0,
    avg_generation: 0,
    max_generation: 0,
    total_births: 0,
    total_deaths: 0,
    tick: 0,
    is_running: false,
  });
  const [agents, setAgents] = useState([]);
  const [selectedAgent, setSelectedAgent] = useState(null);

  const updateFromWebSocket = useCallback((data) => {
    if (data.metrics) {
      setMetrics(prev => ({ ...prev, ...data.metrics }));
    }
    if (data.agents) {
      setAgents(data.agents);
    }
    if (data.tick !== undefined) {
      setMetrics(prev => ({ ...prev, tick: data.tick }));
    }
    if (data.is_running !== undefined) {
      setMetrics(prev => ({ ...prev, is_running: data.is_running }));
    }
  }, []);

  const value = {
    metrics,
    agents,
    selectedAgent,
    setSelectedAgent,
    setMetrics,
    setAgents,
    updateFromWebSocket,
  };

  return (
    <UniverseContext.Provider value={value}>
      {children}
    </UniverseContext.Provider>
  );
}

export function useUniverse() {
  const context = useContext(UniverseContext);
  if (!context) {
    throw new Error('useUniverse must be used within UniverseProvider');
  }
  return context;
}

export default UniverseContext;
