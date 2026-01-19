import React from 'react';
import { useUniverse } from '../../context/UniverseContext';
import { UniverseView } from '../../components/universe/UniverseView';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Progress } from '../../components/ui/progress';
import { 
  Users, 
  Zap, 
  TrendingUp, 
  Heart,
  Skull,
  Baby,
  Activity,
  Layers
} from 'lucide-react';

function MetricCard({ icon: Icon, label, value, subValue, color = "cyan" }) {
  const colorClasses = {
    cyan: "text-cyan-400",
    emerald: "text-emerald-400",
    amber: "text-amber-400",
    purple: "text-purple-400",
    red: "text-red-400",
    blue: "text-blue-400",
  };

  return (
    <div className="metric-card">
      <div className="flex items-start justify-between">
        <div>
          <p className="metric-label">{label}</p>
          <p className={`metric-value ${colorClasses[color]}`}>
            {typeof value === 'number' ? value.toLocaleString() : value}
          </p>
          {subValue && (
            <p className="text-xs text-slate-500 mt-1 font-mono">{subValue}</p>
          )}
        </div>
        <Icon className={`w-5 h-5 ${colorClasses[color]} opacity-50`} />
      </div>
    </div>
  );
}

function TraitBar({ label, value, color }) {
  const percentage = (value || 0) * 100;
  
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-xs font-mono">
        <span className="text-slate-400">{label}</span>
        <span className={color}>{percentage.toFixed(1)}%</span>
      </div>
      <Progress value={percentage} className="h-1.5" />
    </div>
  );
}

export default function DashboardPage() {
  const { metrics, agents, selectedAgent, setSelectedAgent } = useUniverse();

  return (
    <div className="space-y-6" data-testid="dashboard-page">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">
            UNIVERSE DASHBOARD
          </h1>
          <p className="text-sm text-slate-500 font-mono">
            Real-time monitoring • Central Cognitive Organism
          </p>
        </div>
        <div className="flex items-center gap-2">
          <div className={`status-dot ${metrics?.is_running ? 'online' : 'offline'}`} />
          <span className="text-xs font-mono text-slate-400">
            {metrics?.is_running ? 'SIMULATION ACTIVE' : 'PAUSED'}
          </span>
        </div>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-8 gap-4">
        <MetricCard 
          icon={Users} 
          label="Alive Agents" 
          value={metrics?.alive_agents || 0}
          color="emerald"
        />
        <MetricCard 
          icon={Skull} 
          label="Dead" 
          value={metrics?.dead_agents || 0}
          color="red"
        />
        <MetricCard 
          icon={Baby} 
          label="Total Births" 
          value={metrics?.total_births || 0}
          color="cyan"
        />
        <MetricCard 
          icon={Heart} 
          label="Total Deaths" 
          value={metrics?.total_deaths || 0}
          color="amber"
        />
        <MetricCard 
          icon={Zap} 
          label="Avg Energy" 
          value={(metrics?.avg_energy || 0).toFixed(2)}
          color="amber"
        />
        <MetricCard 
          icon={Layers} 
          label="Avg Gen" 
          value={(metrics?.avg_generation || 0).toFixed(1)}
          color="purple"
        />
        <MetricCard 
          icon={TrendingUp} 
          label="Max Gen" 
          value={metrics?.max_generation || 0}
          color="purple"
        />
        <MetricCard 
          icon={Activity} 
          label="Tick" 
          value={metrics?.tick || 0}
          color="blue"
        />
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Universe View */}
        <div className="lg:col-span-2">
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-slate-300 uppercase tracking-wider">
                Universe View
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4">
              <UniverseView 
                agents={agents} 
                onSelectAgent={setSelectedAgent}
                selectedAgentId={selectedAgent?.id}
              />
            </CardContent>
          </Card>
        </div>

        {/* Selected Agent / Population Traits */}
        <div className="space-y-6">
          {/* Selected Agent Panel */}
          {selectedAgent ? (
            <Card className="card-cyber glow-primary">
              <CardHeader className="border-b border-cyan-500/20 pb-3">
                <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase tracking-wider flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse" />
                  Selected Agent
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 space-y-4">
                <div className="font-mono">
                  <p className="text-cyan-400 text-lg">{selectedAgent.marker}</p>
                  <p className="text-xs text-slate-500">ID: {selectedAgent.id}</p>
                </div>
                
                <div className="grid grid-cols-2 gap-3 text-xs font-mono">
                  <div>
                    <span className="text-slate-500">Generation</span>
                    <p className="text-purple-400 text-lg">{selectedAgent.generation}</p>
                  </div>
                  <div>
                    <span className="text-slate-500">Energy</span>
                    <p className="text-amber-400 text-lg">{(selectedAgent.energy || 0).toFixed(2)}</p>
                  </div>
                </div>

                <div className="space-y-3">
                  <TraitBar 
                    label="Aggressiveness" 
                    value={selectedAgent.aggressiveness}
                    color="text-red-400"
                  />
                  <TraitBar 
                    label="Cooperativeness" 
                    value={selectedAgent.cooperativeness}
                    color="text-emerald-400"
                  />
                  <TraitBar 
                    label="Intelligence" 
                    value={selectedAgent.intelligence}
                    color="text-blue-400"
                  />
                </div>

                <div className="text-xs font-mono text-slate-500 space-y-1">
                  <p>Position: ({(selectedAgent.x || 0).toFixed(3)}, {(selectedAgent.y || 0).toFixed(3)}, {(selectedAgent.z || 0).toFixed(3)})</p>
                  {selectedAgent.parent_id && (
                    <p>Parent: {selectedAgent.parent_id}</p>
                  )}
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card className="card-cyber">
              <CardContent className="p-8 text-center">
                <Users className="w-8 h-8 text-slate-600 mx-auto mb-2" />
                <p className="text-sm text-slate-500 font-mono">
                  Click an agent to view details
                </p>
              </CardContent>
            </Card>
          )}

          {/* Population Traits */}
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-slate-300 uppercase tracking-wider">
                Population Traits (Avg)
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4 space-y-4">
              <TraitBar 
                label="Aggressiveness" 
                value={metrics?.avg_aggressiveness || 0.5}
                color="text-red-400"
              />
              <TraitBar 
                label="Cooperativeness" 
                value={metrics?.avg_cooperativeness || 0.5}
                color="text-emerald-400"
              />
              <TraitBar 
                label="Intelligence" 
                value={metrics?.avg_intelligence || 0.5}
                color="text-blue-400"
              />
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
