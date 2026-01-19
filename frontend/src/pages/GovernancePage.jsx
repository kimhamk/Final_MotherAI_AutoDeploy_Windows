import React, { useState, useEffect } from 'react';
import { governanceApi, orchestrationApi } from '../services/api';
import { useUniverse } from '../context/UniverseContext';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { ScrollArea } from '../components/ui/scroll-area';
import { Badge } from '../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Slider } from '../components/ui/slider';
import {
  Shield,
  Zap,
  Skull,
  Sparkles,
  Users,
  Play,
  Loader2,
  History,
  Brain,
  Target,
  AlertTriangle
} from 'lucide-react';
import { toast } from 'sonner';
import { cn } from '../lib/utils';

const EVENT_TYPES = [
  { id: 'energy_boost', name: 'Energy Boost', icon: Zap, color: 'text-emerald-400', description: 'Augmente l\'énergie de tous les agents' },
  { id: 'energy_drain', name: 'Energy Drain', icon: AlertTriangle, color: 'text-amber-400', description: 'Réduit l\'énergie de tous les agents' },
  { id: 'mutation_wave', name: 'Mutation Wave', icon: Sparkles, color: 'text-purple-400', description: 'Déclenche des mutations aléatoires' },
  { id: 'spawn_agents', name: 'Spawn Agents', icon: Users, color: 'text-cyan-400', description: 'Crée de nouveaux agents' },
  { id: 'cull_weak', name: 'Cull Weak', icon: Skull, color: 'text-red-400', description: 'Élimine les agents faibles' },
];

export default function GovernancePage() {
  const { metrics } = useUniverse();
  const [activeTab, setActiveTab] = useState('actions');
  const [isLoading, setIsLoading] = useState(false);
  const [interventions, setInterventions] = useState([]);
  const [scenarios, setScenarios] = useState([]);
  const [autoReports, setAutoReports] = useState([]);
  const [orchestrationStats, setOrchestrationStats] = useState(null);
  const [recommendation, setRecommendation] = useState(null);
  const [contextInput, setContextInput] = useState('');
  
  // Event params
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [eventAmount, setEventAmount] = useState(0.5);
  const [spawnCount, setSpawnCount] = useState(5);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [interventionsRes, scenariosRes, reportsRes, statsRes] = await Promise.all([
        governanceApi.getInterventions(30),
        governanceApi.getScenarios(),
        orchestrationApi.getAutoReports(20),
        orchestrationApi.getStats(),
      ]);
      setInterventions(interventionsRes.data || []);
      setScenarios(scenariosRes.data || []);
      setAutoReports(reportsRes.data || []);
      setOrchestrationStats(statsRes.data);
    } catch (err) {
      console.error('Failed to load governance data:', err);
    }
  };

  const executeEvent = async (eventType) => {
    setIsLoading(true);
    try {
      let params = {};
      if (eventType === 'energy_boost' || eventType === 'energy_drain') {
        params.amount = eventAmount;
      } else if (eventType === 'spawn_agents') {
        params.count = spawnCount;
      } else if (eventType === 'cull_weak') {
        params.threshold = eventAmount;
      }
      
      const res = await governanceApi.injectEvent(eventType, params);
      if (res.data.success) {
        toast.success(res.data.message);
      } else {
        toast.error('Échec de l\'intervention');
      }
      loadData();
    } catch (err) {
      toast.error('Erreur lors de l\'intervention');
    } finally {
      setIsLoading(false);
      setSelectedEvent(null);
    }
  };

  const getRecommendation = async () => {
    if (!contextInput.trim()) return;
    setIsLoading(true);
    try {
      const res = await governanceApi.getRecommendation(contextInput);
      setRecommendation(res.data);
    } catch (err) {
      toast.error('Erreur lors de la recommandation');
    } finally {
      setIsLoading(false);
    }
  };

  const getEventColor = (type) => {
    const event = EVENT_TYPES.find(e => e.id === type);
    return event?.color || 'text-slate-400';
  };

  return (
    <div className="space-y-6" data-testid="governance-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">GOUVERNANCE</h1>
          <p className="text-sm text-slate-500 font-mono">
            Pilotage supérieur • Interventions • Expérimentations
          </p>
        </div>
        <Badge variant="outline" className="text-cyan-400 border-cyan-500/50">
          <Shield className="w-3 h-3 mr-1" />
          Phase 6 Active
        </Badge>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="bg-slate-900/50 border border-white/10">
          <TabsTrigger value="actions" className="data-[state=active]:bg-cyan-500/20">
            <Zap className="w-4 h-4 mr-2" />
            Actions
          </TabsTrigger>
          <TabsTrigger value="ai-advisor" className="data-[state=active]:bg-cyan-500/20">
            <Brain className="w-4 h-4 mr-2" />
            Conseiller IA
          </TabsTrigger>
          <TabsTrigger value="history" className="data-[state=active]:bg-cyan-500/20">
            <History className="w-4 h-4 mr-2" />
            Historique
          </TabsTrigger>
          <TabsTrigger value="orchestration" className="data-[state=active]:bg-cyan-500/20">
            <Target className="w-4 h-4 mr-2" />
            Multi-IA
          </TabsTrigger>
        </TabsList>

        {/* Actions Tab */}
        <TabsContent value="actions" className="space-y-6">
          {/* Current State */}
          <Card className="card-cyber">
            <CardContent className="p-4">
              <div className="grid grid-cols-4 gap-4 text-center">
                <div>
                  <p className="text-2xl font-bold text-emerald-400">{metrics?.alive_agents || 0}</p>
                  <p className="text-xs text-slate-500">Agents</p>
                </div>
                <div>
                  <p className="text-2xl font-bold text-amber-400">{(metrics?.avg_energy || 0).toFixed(2)}</p>
                  <p className="text-xs text-slate-500">Énergie Moy.</p>
                </div>
                <div>
                  <p className="text-2xl font-bold text-purple-400">{metrics?.max_generation || 0}</p>
                  <p className="text-xs text-slate-500">Gen Max</p>
                </div>
                <div>
                  <p className="text-2xl font-bold text-cyan-400">{metrics?.tick || 0}</p>
                  <p className="text-xs text-slate-500">Tick</p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Event Actions */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {EVENT_TYPES.map((event) => {
              const Icon = event.icon;
              const isSelected = selectedEvent === event.id;
              
              return (
                <Card 
                  key={event.id}
                  className={cn(
                    "card-cyber cursor-pointer transition-all",
                    isSelected && "border-cyan-500/50 glow-primary"
                  )}
                  onClick={() => setSelectedEvent(isSelected ? null : event.id)}
                >
                  <CardContent className="p-4">
                    <div className="flex items-start gap-3">
                      <div className={cn("p-2 rounded bg-slate-900", event.color)}>
                        <Icon className="w-5 h-5" />
                      </div>
                      <div className="flex-1">
                        <h3 className={cn("font-rajdhani font-bold", event.color)}>
                          {event.name}
                        </h3>
                        <p className="text-xs text-slate-500 mt-1">
                          {event.description}
                        </p>
                      </div>
                    </div>
                    
                    {isSelected && (
                      <div className="mt-4 space-y-3">
                        {(event.id === 'energy_boost' || event.id === 'energy_drain' || event.id === 'cull_weak') && (
                          <div>
                            <label className="text-xs text-slate-400">
                              {event.id === 'cull_weak' ? 'Seuil' : 'Montant'}: {eventAmount}
                            </label>
                            <Slider
                              value={[eventAmount]}
                              onValueChange={([v]) => setEventAmount(v)}
                              min={0.1}
                              max={1}
                              step={0.1}
                              className="mt-2"
                            />
                          </div>
                        )}
                        {event.id === 'spawn_agents' && (
                          <div>
                            <label className="text-xs text-slate-400">Nombre: {spawnCount}</label>
                            <Slider
                              value={[spawnCount]}
                              onValueChange={([v]) => setSpawnCount(v)}
                              min={1}
                              max={20}
                              step={1}
                              className="mt-2"
                            />
                          </div>
                        )}
                        <Button
                          onClick={(e) => {
                            e.stopPropagation();
                            executeEvent(event.id);
                          }}
                          disabled={isLoading}
                          className={cn("w-full btn-cyber", event.color.replace('text-', 'bg-').replace('-400', '-500/20'))}
                        >
                          {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4 mr-2" />}
                          EXÉCUTER
                        </Button>
                      </div>
                    )}
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </TabsContent>

        {/* AI Advisor Tab */}
        <TabsContent value="ai-advisor" className="space-y-6">
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase flex items-center gap-2">
                <Brain className="w-4 h-4" />
                Conseiller IA de Gouvernance
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4 space-y-4">
              <div>
                <label className="text-xs text-slate-400">Décrivez la situation ou votre objectif:</label>
                <Textarea
                  value={contextInput}
                  onChange={(e) => setContextInput(e.target.value)}
                  placeholder="Ex: La population stagne, je veux stimuler la reproduction..."
                  className="input-cyber mt-2"
                  rows={3}
                />
              </div>
              <Button
                onClick={getRecommendation}
                disabled={isLoading || !contextInput.trim()}
                className="btn-cyber bg-cyan-500 text-black"
              >
                {isLoading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Brain className="w-4 h-4 mr-2" />}
                Obtenir Recommandation
              </Button>
              
              {recommendation && (
                <div className="mt-4 p-4 bg-slate-900/50 rounded border border-cyan-500/20">
                  <h4 className="text-cyan-400 font-rajdhani mb-2">Recommandation ({recommendation.model})</h4>
                  <pre className="whitespace-pre-wrap text-sm text-slate-300">
                    {recommendation.recommendation}
                  </pre>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Auto Reports */}
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-slate-300 uppercase">
                Rapports Automatiques
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="h-[300px]">
                {autoReports.length === 0 ? (
                  <div className="p-8 text-center text-slate-500 font-mono">
                    Aucun rapport automatique
                  </div>
                ) : (
                  <div className="divide-y divide-white/5">
                    {autoReports.map((report, idx) => (
                      <div key={idx} className="p-4">
                        <div className="flex items-center gap-2 mb-2">
                          <Badge variant="outline" className="text-xs">T:{report.tick}</Badge>
                          <span className="text-xs text-slate-500">{report.generated_by}</span>
                        </div>
                        <p className="text-sm text-slate-300">{report.summary}</p>
                      </div>
                    ))}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        {/* History Tab */}
        <TabsContent value="history">
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-amber-400 uppercase">
                Historique des Interventions
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="h-[500px]">
                {interventions.length === 0 ? (
                  <div className="p-8 text-center text-slate-500 font-mono">
                    Aucune intervention
                  </div>
                ) : (
                  <div className="divide-y divide-white/5">
                    {interventions.map((int, idx) => (
                      <div key={idx} className="p-4">
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex items-center gap-2">
                            <Badge 
                              variant="outline" 
                              className={cn("text-xs", getEventColor(int.event_type))}
                            >
                              {int.event_type}
                            </Badge>
                            <span className="text-xs text-slate-500">T:{int.tick}</span>
                          </div>
                          <Badge 
                            variant="outline" 
                            className={int.success ? "text-emerald-400" : "text-red-400"}
                          >
                            {int.success ? 'SUCCESS' : 'FAILED'}
                          </Badge>
                        </div>
                        <p className="text-sm text-slate-400">{int.message}</p>
                        {int.params && Object.keys(int.params).length > 0 && (
                          <p className="text-xs text-slate-600 mt-1">
                            Params: {JSON.stringify(int.params)}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Orchestration Tab */}
        <TabsContent value="orchestration">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Stats */}
            <Card className="card-cyber">
              <CardHeader className="border-b border-white/5 pb-3">
                <CardTitle className="text-sm font-rajdhani text-purple-400 uppercase">
                  Orchestration Multi-IA
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 space-y-4">
                {orchestrationStats?.agents && Object.entries(orchestrationStats.agents).map(([role, agent]) => (
                  <div key={role} className="p-3 bg-slate-900/50 rounded border border-white/5">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-rajdhani text-cyan-400 uppercase">{role}</span>
                      <Badge variant="outline" className={agent.initialized ? "text-emerald-400" : "text-red-400"}>
                        {agent.initialized ? 'ACTIVE' : 'OFFLINE'}
                      </Badge>
                    </div>
                    <p className="text-xs text-slate-500">{agent.provider}/{agent.model}</p>
                    <p className="text-xs text-slate-600">Requests: {agent.request_count}</p>
                  </div>
                ))}
              </CardContent>
            </Card>

            {/* Task History */}
            <Card className="card-cyber">
              <CardHeader className="border-b border-white/5 pb-3">
                <CardTitle className="text-sm font-rajdhani text-slate-300 uppercase">
                  Tâches Récentes
                </CardTitle>
              </CardHeader>
              <CardContent className="p-0">
                <ScrollArea className="h-[300px]">
                  {orchestrationStats?.recent_tasks?.length === 0 ? (
                    <div className="p-8 text-center text-slate-500 font-mono">
                      Aucune tâche
                    </div>
                  ) : (
                    <div className="divide-y divide-white/5">
                      {orchestrationStats?.recent_tasks?.map((task, idx) => (
                        <div key={idx} className="p-3">
                          <div className="flex items-center gap-2">
                            <Badge variant="outline" className="text-xs">
                              {task.task_type}
                            </Badge>
                            <span className="text-xs text-slate-500">→ {task.target_role}</span>
                            <Badge 
                              variant="outline" 
                              className={task.success ? "text-emerald-400 text-xs" : "text-red-400 text-xs"}
                            >
                              {task.success ? '✓' : '✗'}
                            </Badge>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </ScrollArea>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
