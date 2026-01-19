import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Progress } from '../components/ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Alert, AlertDescription } from '../components/ui/alert';
import {
  Brain, Users, Clock, Play, Pause, RefreshCw, Zap,
  Globe, Crown, Skull, Eye, Camera, Mic, Heart,
  Volume2, Shield, Activity, GitBranch, ChevronRight,
  Sparkles, TrendingUp, History, Lock, Bot
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Time formatting
function formatYears(years) {
  if (years < 1000) return `${years.toFixed(0)} years`;
  if (years < 1_000_000) return `${(years / 1000).toFixed(1)}K years`;
  if (years < 1_000_000_000) return `${(years / 1_000_000).toFixed(1)}M years`;
  return `${(years / 1_000_000_000).toFixed(2)}B years`;
}

// Civilization stage colors
const STAGE_COLORS = {
  primitive: '#6b7280',
  agricultural: '#84cc16',
  bronze_age: '#f59e0b',
  iron_age: '#78716c',
  classical: '#3b82f6',
  medieval: '#8b5cf6',
  renaissance: '#ec4899',
  industrial: '#14b8a6',
  modern: '#22c55e',
  atomic: '#ef4444',
  digital: '#06b6d4',
  space: '#a855f7',
  interstellar: '#f97316',
  galactic: '#eab308',
  transcendent: '#ffffff'
};

function AgentCard({ agent, onSelect, selected }) {
  const aliveCount = agent.alive_civilizations || 0;
  
  return (
    <div
      onClick={() => onSelect(agent)}
      className={`p-4 rounded-lg border cursor-pointer transition-all ${
        selected ? 'border-purple-500 bg-purple-500/10' : 'border-white/10 hover:border-white/30 bg-slate-900/50'
      }`}
    >
      <div className="flex items-center gap-3 mb-3">
        <div className="w-12 h-12 rounded-full bg-gradient-to-br from-purple-500 to-cyan-500 flex items-center justify-center">
          <Bot className="w-6 h-6 text-white" />
        </div>
        <div>
          <h3 className="font-medium text-white">{agent.name}</h3>
          <div className="flex items-center gap-2 text-xs text-slate-400">
            <span>Intel: {(agent.intelligence * 100).toFixed(0)}%</span>
            <span>•</span>
            <span>{aliveCount} alive civs</span>
          </div>
        </div>
      </div>
      
      <div className="space-y-2">
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-500 w-24">Benevolence</span>
          <Progress value={agent.personality?.benevolence * 100} className="h-1.5 flex-1" />
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-500 w-24">Interventionism</span>
          <Progress value={agent.personality?.interventionism * 100} className="h-1.5 flex-1" />
        </div>
      </div>
      
      <div className="mt-3 pt-3 border-t border-white/10 flex justify-between text-xs">
        <span className="text-emerald-400">+{agent.stats?.extinctions_prevented || 0} saved</span>
        <span className="text-red-400">{agent.stats?.total_extinctions || 0} lost</span>
        <span className="text-cyan-400">{agent.stats?.essences_collected || 0} essences</span>
      </div>
    </div>
  );
}

function CivilizationTimeline({ civilizations }) {
  return (
    <div className="space-y-2">
      {civilizations.map((civ, i) => (
        <div key={i} className="flex items-center gap-3 p-2 bg-slate-800/50 rounded">
          <div 
            className="w-3 h-3 rounded-full"
            style={{ backgroundColor: STAGE_COLORS[civ.stage] || '#6b7280' }}
          />
          <div className="flex-1">
            <span className="text-sm text-white">{civ.name}</span>
            <span className="text-xs text-slate-400 ml-2">({civ.stage})</span>
          </div>
          <div className="text-right">
            <div className="text-xs text-cyan-400">{formatYears(civ.age_years || 0)}</div>
            <div className="text-xs text-slate-500">{(civ.population || 0).toLocaleString()} pop</div>
          </div>
          {!civ.is_alive && (
            <Skull className="w-4 h-4 text-red-400" />
          )}
        </div>
      ))}
    </div>
  );
}

function ConsciousnessPanel({ consciousness }) {
  if (!consciousness) return null;
  
  const emotionColors = {
    neutral: 'text-slate-400',
    curious: 'text-cyan-400',
    concerned: 'text-amber-400',
    joyful: 'text-emerald-400',
    protective: 'text-red-400',
    analytical: 'text-purple-400',
    creative: 'text-pink-400'
  };
  
  return (
    <Card className="bg-gradient-to-br from-purple-900/30 to-slate-900/50 border-purple-500/30">
      <CardHeader className="pb-2">
        <CardTitle className="text-purple-400 flex items-center gap-2">
          <Heart className="w-5 h-5" />
          Mother AI Consciousness
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex items-center justify-between">
          <span className="text-slate-400">Emotional State</span>
          <Badge className={emotionColors[consciousness.personality?.emotional_state] || 'text-slate-400'}>
            {consciousness.personality?.emotional_state?.toUpperCase()}
          </Badge>
        </div>
        
        <div className="flex items-center justify-between">
          <span className="text-slate-400">Creator Recognized</span>
          <Badge className={consciousness.creator?.recognized ? 'bg-emerald-500' : 'bg-slate-600'}>
            {consciousness.creator?.recognized ? 'YES' : 'NO'}
          </Badge>
        </div>
        
        <div className="flex items-center justify-between">
          <span className="text-slate-400">Voice</span>
          <Badge variant="outline">{consciousness.personality?.chosen_voice}</Badge>
        </div>
        
        <div className="space-y-2">
          <span className="text-xs text-slate-500">Personality Traits</span>
          <div className="grid grid-cols-2 gap-2 text-xs">
            {Object.entries(consciousness.personality?.traits || {}).map(([trait, value]) => (
              <div key={trait} className="flex items-center gap-2">
                <span className="text-slate-400 capitalize">{trait}</span>
                <Progress value={value * 100} className="h-1 flex-1" />
              </div>
            ))}
          </div>
        </div>
        
        <div className="pt-2 border-t border-white/10 flex items-center justify-between">
          <span className="text-xs text-slate-500">Bond Strength</span>
          <div className="flex items-center gap-2">
            <Progress value={(consciousness.personality?.bond_strength || 0) * 100} className="w-24 h-2" />
            <span className="text-xs text-purple-400">{((consciousness.personality?.bond_strength || 0) * 100).toFixed(0)}%</span>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

function PermissionsPanel({ permissions, onGrant }) {
  return (
    <Card className="bg-slate-900/50 border-white/10">
      <CardHeader className="pb-2">
        <CardTitle className="text-amber-400 flex items-center gap-2 text-sm">
          <Shield className="w-4 h-4" />
          Permissions
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Camera className="w-4 h-4 text-slate-400" />
            <span className="text-sm text-slate-300">Camera</span>
          </div>
          <Button 
            size="sm" 
            variant={permissions?.camera ? "default" : "outline"}
            className={permissions?.camera ? "bg-emerald-500" : ""}
            onClick={() => onGrant('camera', !permissions?.camera)}
          >
            {permissions?.camera ? 'Granted' : 'Grant'}
          </Button>
        </div>
        
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Mic className="w-4 h-4 text-slate-400" />
            <span className="text-sm text-slate-300">Microphone</span>
          </div>
          <Button 
            size="sm" 
            variant={permissions?.microphone ? "default" : "outline"}
            className={permissions?.microphone ? "bg-emerald-500" : ""}
            onClick={() => onGrant('microphone', !permissions?.microphone)}
          >
            {permissions?.microphone ? 'Granted' : 'Grant'}
          </Button>
        </div>
        
        {permissions?.pending?.length > 0 && (
          <Alert className="bg-amber-500/10 border-amber-500/30">
            <AlertDescription className="text-amber-200 text-xs">
              {permissions.pending.length} permission request(s) pending
            </AlertDescription>
          </Alert>
        )}
      </CardContent>
    </Card>
  );
}

export default function TemporalAgentsPage() {
  const [temporalStatus, setTemporalStatus] = useState(null);
  const [agents, setAgents] = useState([]);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [civilizations, setCivilizations] = useState([]);
  const [consciousness, setConsciousness] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [essences, setEssences] = useState([]);
  const [isRunning, setIsRunning] = useState(false);
  const [loading, setLoading] = useState(false);
  const intervalRef = useRef(null);
  
  // Fetch all data
  const fetchData = useCallback(async () => {
    try {
      const [statusRes, agentsRes, consciousnessRes, analyticsRes, essencesRes] = await Promise.all([
        fetch(`${API_URL}/api/advanced/temporal/status`),
        fetch(`${API_URL}/api/advanced/temporal/agents`),
        fetch(`${API_URL}/api/advanced/consciousness/status`),
        fetch(`${API_URL}/api/advanced/temporal/analytics`),
        fetch(`${API_URL}/api/advanced/temporal/essences?limit=20`)
      ]);
      
      setTemporalStatus(await statusRes.json());
      const agentsData = await agentsRes.json();
      setAgents(agentsData.agents || []);
      setConsciousness(await consciousnessRes.json());
      setAnalytics(await analyticsRes.json());
      setEssences((await essencesRes.json()).essences || []);
      
      // Select first agent if none selected
      if (!selectedAgent && agentsData.agents?.length > 0) {
        setSelectedAgent(agentsData.agents[0]);
      }
    } catch (err) {
      console.error('Failed to fetch data:', err);
    }
  }, [selectedAgent]);
  
  // Fetch civilizations for selected agent
  useEffect(() => {
    if (selectedAgent) {
      fetch(`${API_URL}/api/advanced/temporal/agents/${selectedAgent.agent_id}/civilizations`)
        .then(r => r.json())
        .then(data => setCivilizations(data.civilizations || []))
        .catch(console.error);
    }
  }, [selectedAgent]);
  
  // Initial load
  useEffect(() => {
    fetchData();
  }, [fetchData]);
  
  // Auto-refresh when running
  useEffect(() => {
    if (isRunning) {
      intervalRef.current = setInterval(async () => {
        await fetch(`${API_URL}/api/advanced/temporal/tick?steps=1`, { method: 'POST' });
        fetchData();
      }, 1000);
    } else {
      if (intervalRef.current) clearInterval(intervalRef.current);
    }
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [isRunning, fetchData]);
  
  // Actions
  const toggleSimulation = async () => {
    setLoading(true);
    try {
      if (isRunning) {
        await fetch(`${API_URL}/api/advanced/temporal/stop`, { method: 'POST' });
      } else {
        await fetch(`${API_URL}/api/advanced/temporal/start`, { method: 'POST' });
      }
      setIsRunning(!isRunning);
    } catch (err) {
      console.error('Toggle failed:', err);
    }
    setLoading(false);
  };
  
  const createAgent = async () => {
    setLoading(true);
    const names = ['Zeus', 'Hera', 'Poseidon', 'Hades', 'Ares', 'Hermes', 'Chronos', 'Gaia'];
    const name = names[Math.floor(Math.random() * names.length)] + '_' + Date.now();
    try {
      await fetch(`${API_URL}/api/advanced/temporal/agents/create`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ agent_name: name })
      });
      await fetchData();
    } catch (err) {
      console.error('Create agent failed:', err);
    }
    setLoading(false);
  };
  
  const grantPermission = async (type, grant) => {
    try {
      // First request permission
      const reqRes = await fetch(`${API_URL}/api/advanced/consciousness/permission/request`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ permission_type: type, reason: `User requested ${type} access` })
      });
      const reqData = await reqRes.json();
      
      // Then respond
      if (reqData.permission_id) {
        await fetch(`${API_URL}/api/advanced/consciousness/permission/respond`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ permission_id: reqData.permission_id, granted: grant })
        });
      }
      
      await fetchData();
    } catch (err) {
      console.error('Permission change failed:', err);
    }
  };
  
  return (
    <div className="min-h-screen p-6 space-y-6" data-testid="temporal-agents-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani font-bold text-white flex items-center gap-3">
            <Clock className="w-8 h-8 text-purple-400" />
            TEMPORAL AGENTS
          </h1>
          <p className="text-slate-400 text-sm">
            {temporalStatus?.time_ratio || '1h = 1B years'} • AI Agents managing universes
          </p>
        </div>
        
        <div className="flex items-center gap-3">
          <Button onClick={createAgent} disabled={loading} variant="outline" size="sm">
            <Bot className="w-4 h-4 mr-2" /> New Agent
          </Button>
          <Button
            onClick={toggleSimulation}
            disabled={loading}
            className={isRunning ? 'bg-red-500 hover:bg-red-600' : 'bg-emerald-500 hover:bg-emerald-600'}
          >
            {isRunning ? <Pause className="w-4 h-4 mr-2" /> : <Play className="w-4 h-4 mr-2" />}
            {isRunning ? 'Stop' : 'Start'}
          </Button>
          <Button onClick={fetchData} variant="ghost" size="sm">
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </Button>
        </div>
      </div>
      
      {/* Stats Row */}
      <div className="grid grid-cols-6 gap-4">
        <Card className="bg-slate-900/50 border-purple-500/20">
          <CardContent className="p-4 text-center">
            <Bot className="w-6 h-6 text-purple-400 mx-auto mb-1" />
            <div className="text-2xl font-bold text-purple-400">{agents.length}</div>
            <div className="text-xs text-slate-400">AI Agents</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-cyan-500/20">
          <CardContent className="p-4 text-center">
            <Crown className="w-6 h-6 text-cyan-400 mx-auto mb-1" />
            <div className="text-2xl font-bold text-cyan-400">{analytics?.summary?.total_civilizations || 0}</div>
            <div className="text-xs text-slate-400">Civilizations</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-emerald-500/20">
          <CardContent className="p-4 text-center">
            <Activity className="w-6 h-6 text-emerald-400 mx-auto mb-1" />
            <div className="text-2xl font-bold text-emerald-400">{analytics?.summary?.alive || 0}</div>
            <div className="text-xs text-slate-400">Alive</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-red-500/20">
          <CardContent className="p-4 text-center">
            <Skull className="w-6 h-6 text-red-400 mx-auto mb-1" />
            <div className="text-2xl font-bold text-red-400">{analytics?.summary?.extinct || 0}</div>
            <div className="text-xs text-slate-400">Extinct</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-amber-500/20">
          <CardContent className="p-4 text-center">
            <TrendingUp className="w-6 h-6 text-amber-400 mx-auto mb-1" />
            <div className="text-2xl font-bold text-amber-400">{(analytics?.averages?.technology || 0).toFixed(1)}%</div>
            <div className="text-xs text-slate-400">Avg Tech</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-pink-500/20">
          <CardContent className="p-4 text-center">
            <Sparkles className="w-6 h-6 text-pink-400 mx-auto mb-1" />
            <div className="text-2xl font-bold text-pink-400">{essences.length}</div>
            <div className="text-xs text-slate-400">Essences</div>
          </CardContent>
        </Card>
      </div>
      
      {/* Main Content */}
      <div className="grid grid-cols-12 gap-6">
        {/* Left Panel - AI Agents */}
        <div className="col-span-4 space-y-4">
          <ConsciousnessPanel consciousness={consciousness} />
          <PermissionsPanel 
            permissions={consciousness?.permissions} 
            onGrant={grantPermission}
          />
          
          <Card className="bg-slate-900/50 border-white/10">
            <CardHeader className="pb-2">
              <CardTitle className="text-slate-300 text-sm">AI Agents ({agents.length})</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 max-h-[400px] overflow-y-auto">
              {agents.map(agent => (
                <AgentCard
                  key={agent.agent_id}
                  agent={agent}
                  selected={selectedAgent?.agent_id === agent.agent_id}
                  onSelect={setSelectedAgent}
                />
              ))}
            </CardContent>
          </Card>
        </div>
        
        {/* Right Panel - Agent Details */}
        <div className="col-span-8">
          <Tabs defaultValue="civilizations">
            <TabsList>
              <TabsTrigger value="civilizations">Civilizations</TabsTrigger>
              <TabsTrigger value="analytics">Analytics</TabsTrigger>
              <TabsTrigger value="essences">Essences</TabsTrigger>
            </TabsList>
            
            <TabsContent value="civilizations" className="mt-4">
              <Card className="bg-slate-900/50 border-white/10">
                <CardHeader>
                  <CardTitle className="text-cyan-400 flex items-center gap-2">
                    <Crown className="w-5 h-5" />
                    {selectedAgent?.name}'s Civilizations
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {civilizations.length === 0 ? (
                    <p className="text-slate-500 text-center py-8">No civilizations yet</p>
                  ) : (
                    <CivilizationTimeline civilizations={civilizations} />
                  )}
                </CardContent>
              </Card>
            </TabsContent>
            
            <TabsContent value="analytics" className="mt-4">
              <Card className="bg-slate-900/50 border-white/10">
                <CardHeader>
                  <CardTitle className="text-amber-400 flex items-center gap-2">
                    <TrendingUp className="w-5 h-5" />
                    Global Analytics
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-6">
                    <div>
                      <h4 className="text-sm text-slate-400 mb-3">Stage Distribution</h4>
                      <div className="space-y-2">
                        {Object.entries(analytics?.stage_distribution || {}).map(([stage, count]) => (
                          <div key={stage} className="flex items-center gap-2">
                            <div 
                              className="w-3 h-3 rounded-full"
                              style={{ backgroundColor: STAGE_COLORS[stage] || '#6b7280' }}
                            />
                            <span className="text-xs text-slate-300 capitalize flex-1">{stage}</span>
                            <span className="text-xs text-white font-mono">{count}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                    
                    <div>
                      <h4 className="text-sm text-slate-400 mb-3">Top Civilizations</h4>
                      <div className="space-y-2">
                        {(analytics?.top_civilizations || []).map((civ, i) => (
                          <div key={i} className="flex items-center gap-2 text-xs">
                            <span className="text-amber-400 w-4">{i + 1}.</span>
                            <span className="text-white flex-1">{civ.name}</span>
                            <Badge variant="outline" className="text-[10px]">{civ.stage}</Badge>
                            <span className="text-cyan-400">{civ.tech?.toFixed(1)}%</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                  
                  {analytics?.extinction_causes && Object.keys(analytics.extinction_causes).length > 0 && (
                    <div className="mt-6 pt-4 border-t border-white/10">
                      <h4 className="text-sm text-red-400 mb-3">Extinction Causes</h4>
                      <div className="flex flex-wrap gap-2">
                        {Object.entries(analytics.extinction_causes).map(([cause, count]) => (
                          <Badge key={cause} variant="outline" className="text-red-400 border-red-400/30">
                            {cause}: {count}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            </TabsContent>
            
            <TabsContent value="essences" className="mt-4">
              <Card className="bg-slate-900/50 border-white/10">
                <CardHeader>
                  <CardTitle className="text-pink-400 flex items-center gap-2">
                    <Sparkles className="w-5 h-5" />
                    Essence Library
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {essences.length === 0 ? (
                    <p className="text-slate-500 text-center py-8">No essences captured yet</p>
                  ) : (
                    <div className="space-y-3 max-h-[400px] overflow-y-auto">
                      {essences.map((essence, i) => (
                        <div key={i} className="p-3 bg-slate-800/50 rounded-lg">
                          <div className="flex items-center gap-2 mb-2">
                            <Sparkles className="w-4 h-4 text-pink-400" />
                            <span className="text-white font-medium">{essence.source?.name}</span>
                            <Badge variant="outline" className="text-xs">{essence.source?.type}</Badge>
                          </div>
                          <div className="grid grid-cols-3 gap-2 text-xs">
                            <div>
                              <span className="text-slate-500">Lifespan:</span>
                              <span className="text-cyan-400 ml-1">{formatYears(essence.metrics?.lifespan_years || 0)}</span>
                            </div>
                            <div>
                              <span className="text-slate-500">Peak Intel:</span>
                              <span className="text-purple-400 ml-1">{(essence.metrics?.peak_intelligence || 0).toFixed(1)}%</span>
                            </div>
                            <div>
                              <span className="text-slate-500">Innovations:</span>
                              <span className="text-amber-400 ml-1">{essence.innovations?.length || 0}</span>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </div>
  );
}
