import React, { useState } from 'react';
import { useUniverse } from '../context/UniverseContext';
import { Universe3D } from '../components/universe/Universe3D';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Switch } from '../components/ui/switch';
import { Label } from '../components/ui/label';
import { Badge } from '../components/ui/badge';
import { 
  Box, 
  Zap, 
  Users, 
  Layers,
  RotateCcw,
  Eye
} from 'lucide-react';

export default function Universe3DPage() {
  const { agents, metrics, selectedAgent, setSelectedAgent } = useUniverse();
  const [showConnections, setShowConnections] = useState(true);
  const [autoRotate, setAutoRotate] = useState(false);

  return (
    <div className="space-y-6" data-testid="universe3d-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">3D UNIVERSE</h1>
          <p className="text-sm text-slate-500 font-mono">
            Visualisation spatiale temps réel
          </p>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <Switch 
              id="connections" 
              checked={showConnections} 
              onCheckedChange={setShowConnections} 
            />
            <Label htmlFor="connections" className="text-xs text-slate-400">
              Connexions
            </Label>
          </div>
          <div className="flex items-center gap-2">
            <Switch 
              id="autorotate" 
              checked={autoRotate} 
              onCheckedChange={setAutoRotate} 
            />
            <Label htmlFor="autorotate" className="text-xs text-slate-400">
              Auto-rotation
            </Label>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* 3D View */}
        <div className="lg:col-span-3">
          <Card className="card-cyber overflow-hidden">
            <CardContent className="p-0 h-[600px]">
              <Universe3D
                agents={agents}
                onSelectAgent={setSelectedAgent}
                selectedAgentId={selectedAgent?.id}
                showConnections={showConnections}
                autoRotate={autoRotate}
              />
            </CardContent>
          </Card>
        </div>

        {/* Side Panel */}
        <div className="space-y-4">
          {/* Quick Stats */}
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase flex items-center gap-2">
                <Box className="w-4 h-4" />
                Stats Univers
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400 flex items-center gap-2">
                  <Users className="w-3 h-3" />
                  Agents
                </span>
                <span className="text-emerald-400 font-mono">
                  {metrics?.alive_agents || 0}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400 flex items-center gap-2">
                  <Zap className="w-3 h-3" />
                  Énergie Moy.
                </span>
                <span className="text-amber-400 font-mono">
                  {(metrics?.avg_energy || 0).toFixed(2)}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400 flex items-center gap-2">
                  <Layers className="w-3 h-3" />
                  Gen Max
                </span>
                <span className="text-purple-400 font-mono">
                  {metrics?.max_generation || 0}
                </span>
              </div>
            </CardContent>
          </Card>

          {/* Selected Agent */}
          {selectedAgent ? (
            <Card className="card-cyber glow-primary">
              <CardHeader className="border-b border-cyan-500/20 pb-3">
                <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase flex items-center gap-2">
                  <Eye className="w-4 h-4" />
                  Agent Sélectionné
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 space-y-3">
                <div>
                  <p className="text-cyan-400 font-mono">{selectedAgent.marker}</p>
                  <p className="text-xs text-slate-500">{selectedAgent.id}</p>
                </div>
                
                <div className="grid grid-cols-2 gap-2 text-xs font-mono">
                  <div className="p-2 bg-slate-900/50 rounded">
                    <span className="text-slate-500">Gen</span>
                    <p className="text-purple-400">{selectedAgent.generation}</p>
                  </div>
                  <div className="p-2 bg-slate-900/50 rounded">
                    <span className="text-slate-500">Energy</span>
                    <p className="text-amber-400">{(selectedAgent.energy || 0).toFixed(2)}</p>
                  </div>
                </div>
                
                <div className="space-y-2 text-xs">
                  <div className="flex justify-between">
                    <span className="text-slate-500">Agressivité</span>
                    <span className="text-red-400">
                      {((selectedAgent.aggressiveness || 0) * 100).toFixed(0)}%
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">Coopération</span>
                    <span className="text-emerald-400">
                      {((selectedAgent.cooperativeness || 0) * 100).toFixed(0)}%
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">Intelligence</span>
                    <span className="text-blue-400">
                      {((selectedAgent.intelligence || 0) * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>

                <div className="text-[10px] font-mono text-slate-600 pt-2 border-t border-white/5">
                  Position: ({(selectedAgent.x || 0).toFixed(3)}, {(selectedAgent.y || 0).toFixed(3)}, {(selectedAgent.z || 0).toFixed(3)})
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card className="card-cyber">
              <CardContent className="p-6 text-center">
                <Eye className="w-8 h-8 text-slate-600 mx-auto mb-2" />
                <p className="text-sm text-slate-500 font-mono">
                  Cliquez sur un agent
                </p>
              </CardContent>
            </Card>
          )}

          {/* Legend */}
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-2">
              <CardTitle className="text-xs font-rajdhani text-slate-400 uppercase">
                Légende
              </CardTitle>
            </CardHeader>
            <CardContent className="p-3 space-y-2 text-xs">
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-full bg-cyan-400" />
                <span className="text-slate-400">Génération 0</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-full bg-purple-400" />
                <span className="text-slate-400">Génération élevée</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-slate-400" />
                <span className="text-slate-400">Énergie basse</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-4 h-4 rounded-full bg-slate-400" />
                <span className="text-slate-400">Énergie haute</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-6 h-px bg-cyan-400/50" />
                <span className="text-slate-400">Proximité</span>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
