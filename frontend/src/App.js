import React, { useEffect } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { UniverseProvider, useUniverse } from "./context/UniverseContext";
import { useWebSocket } from "./hooks/useWebSocket";
import { Layout } from "./components/layout/Layout";
import DashboardPage from "./pages/DashboardPage";
import Universe3DPage from "./pages/Universe3DPage";
import AgentsPage from "./pages/AgentsPage";
import ChatPage from "./pages/ChatPage";
import IntelligencePage from "./pages/IntelligencePage";
import GovernancePage from "./pages/GovernancePage";
import TimelinePage from "./pages/TimelinePage";
import ProjectsPage from "./pages/ProjectsPage";
import SocietiesPage from "./pages/SocietiesPage";
import LogsPage from "./pages/LogsPage";
import SettingsPage from "./pages/SettingsPage";
import OmnipotentPage from "./pages/OmnipotentPage";
import Dashboard3DPage from "./pages/Dashboard3DPage";
import RealUniversePage from "./pages/RealUniversePage";
import AutoEvolutionPage from "./pages/AutoEvolutionPage";
import TemporalAgentsPage from "./pages/TemporalAgentsPage";
import DivineSystemsPage from "./pages/DivineSystemsPage";

function AppContent() {
  const { isConnected, universeData } = useWebSocket();
  const { updateFromWebSocket } = useUniverse();

  useEffect(() => {
    if (universeData) {
      updateFromWebSocket({
        metrics: {
          ...universeData.metrics,
          tick: universeData.tick,
          is_running: universeData.isRunning,
        },
        agents: universeData.agents,
      });
    }
  }, [universeData, updateFromWebSocket]);

  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout isConnected={isConnected} />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/universe3d" element={<Universe3DPage />} />
          <Route path="/agents" element={<AgentsPage />} />
          <Route path="/chat" element={<ChatPage />} />
          <Route path="/intelligence" element={<IntelligencePage />} />
          <Route path="/governance" element={<GovernancePage />} />
          <Route path="/timeline" element={<TimelinePage />} />
          <Route path="/projects" element={<ProjectsPage />} />
          <Route path="/societies" element={<SocietiesPage />} />
          <Route path="/logs" element={<LogsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/omnipotent" element={<OmnipotentPage />} />
          <Route path="/dashboard-3d" element={<Dashboard3DPage />} />
          <Route path="/real-universe" element={<RealUniversePage />} />
          <Route path="/evolution" element={<AutoEvolutionPage />} />
          <Route path="/temporal" element={<TemporalAgentsPage />} />
          <Route path="/divine" element={<DivineSystemsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

function App() {
  return (
    <UniverseProvider>
      <AppContent />
    </UniverseProvider>
  );
}

export default App;
