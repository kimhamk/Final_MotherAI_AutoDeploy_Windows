import React, { useState, useEffect, useRef, useMemo, useCallback, Suspense } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Switch } from '../components/ui/switch';
import { Label } from '../components/ui/label';
import { useUniverse } from '../context/UniverseContext';
import { Box, Zap, Users, Layers, Eye, AlertCircle, RefreshCw } from 'lucide-react';

// Lazy load Three.js components
const Universe3DCanvas = React.lazy(() => import('../components/universe/Universe3D'));

// 2D Canvas Fallback View
function Universe2DCanvas({ agents, selectedAgentId, onSelectAgent }) {
  const canvasRef = useRef(null);
  const [hoveredAgent, setHoveredAgent] = useState(null);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;
    
    // Clear
    ctx.fillStyle = '#030712';
    ctx.fillRect(0, 0, width, height);
    
    // Draw grid
    ctx.strokeStyle = '#164e63';
    ctx.lineWidth = 0.5;
    const gridSize = 20;
    for (let i = 0; i <= width; i += gridSize) {
      ctx.beginPath();
      ctx.moveTo(i, 0);
      ctx.lineTo(i, height);
      ctx.stroke();
    }
    for (let i = 0; i <= height; i += gridSize) {
      ctx.beginPath();
      ctx.moveTo(0, i);
      ctx.lineTo(width, i);
      ctx.stroke();
    }
    
    // Draw agents
    agents.slice(0, 100).forEach(agent => {
      const x = (agent.x || 0.5) * width;
      const y = (agent.y || 0.5) * height;
      const size = 4 + Math.min((agent.energy || 1), 3) * 3;
      
      // Color based on generation
      const genRatio = Math.min((agent.generation || 0) / 10, 1);
      const hue = 180 + genRatio * 100;
      
      ctx.beginPath();
      ctx.arc(x, y, size, 0, Math.PI * 2);
      
      if (agent.id === selectedAgentId || agent.id === hoveredAgent) {
        ctx.fillStyle = `hsla(${hue}, 70%, 60%, 1)`;
        ctx.strokeStyle = '#06b6d4';
        ctx.lineWidth = 2;
        ctx.stroke();
      } else {
        ctx.fillStyle = `hsla(${hue}, 70%, 50%, 0.8)`;
      }
      ctx.fill();
    });
    
  }, [agents, selectedAgentId, hoveredAgent]);
  
  const handleCanvasClick = (e) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left) / rect.width;
    const y = (e.clientY - rect.top) / rect.height;
    
    // Find closest agent
    let closest = null;
    let minDist = 0.05;
    
    agents.forEach(agent => {
      const dx = (agent.x || 0.5) - x;
      const dy = (agent.y || 0.5) - y;
      const dist = Math.sqrt(dx*dx + dy*dy);
      if (dist < minDist) {
        minDist = dist;
        closest = agent;
      }
    });
    
    if (closest) {
      onSelectAgent?.(closest);
    }
  };
  
  return (
    <div className="w-full h-full bg-slate-950 rounded-sm overflow-hidden relative">
      <canvas
        ref={canvasRef}
        width={600}
        height={600}
        className="w-full h-full cursor-crosshair"
        onClick={handleCanvasClick}
        data-testid="universe-2d-canvas"
      />
      <div className="absolute bottom-4 left-4 text-xs font-mono text-slate-500">
        Vue 2D (X,Y) | Agents: {agents.length}
      </div>
    </div>
  );
}

// Loading component
function LoadingView() {
  return (
    <div className="w-full h-full bg-slate-950 rounded-sm flex items-center justify-center">
      <div className="text-center">
        <div className="w-12 h-12 border-4 border-cyan-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
        <div className="text-cyan-400 font-mono text-sm">Chargement 3D...</div>
      </div>
    </div>
  );
}

// Error boundary wrapper
class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }
  
  static getDerivedStateFromError(error) {
    return { hasError: true };
  }
  
  componentDidCatch(error, errorInfo) {
    console.error('3D View Error:', error, errorInfo);
  }
  
  render() {
    if (this.state.hasError) {
      return this.props.fallback;
    }
    return this.props.children;
  }
}

export default function Universe3DPage() {
  const { agents, metrics, selectedAgent, setSelectedAgent } = useUniverse();
  const [showConnections, setShowConnections] = useState(true);
  const [autoRotate, setAutoRotate] = useState(false);
  const [use3D, setUse3D] = useState(false); // Default to 2D for stability
  const [webglSupported, setWebglSupported] = useState(true);

  // Check WebGL support
  useEffect(() => {
    try {
      const canvas = document.createElement('canvas');
      const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
      setWebglSupported(!!gl);
    } catch (e) {
      setWebglSupported(false);
    }
  }, []);

  const fallback2D = (
    <Universe2DCanvas
      agents={agents}
      selectedAgentId={selectedAgent?.id}
      onSelectAgent={setSelectedAgent}
    />
  );

  return (
    <div className="space-y-6" data-testid="universe3d-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">
            {use3D ? '3D UNIVERSE' : '2D UNIVERSE'}
          </h1>
          <p className="text-sm text-slate-500 font-mono">
            Visualisation spatiale temps réel
          </p>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <Switch 
              id="view-mode" 
              checked={use3D} 
              onCheckedChange={setUse3D}
              disabled={!webglSupported}
            />
            <Label htmlFor="view-mode" className="text-xs text-slate-400">
              {use3D ? '3D' : '2D'}
            </Label>
          </div>
          {use3D && (
            <>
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
            </>
          )}
        </div>
      </div>

      {!webglSupported && (
        <div className="flex items-center gap-2 p-3 bg-amber-500/10 border border-amber-500/30 rounded text-amber-400 text-sm">
          <AlertCircle className="w-4 h-4" />
          WebGL non disponible. Vue 2D activée par défaut.
        </div>
      )}

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* View */}
        <div className="lg:col-span-3">
          <Card className="card-cyber overflow-hidden">
            <CardContent className="p-0 h-[600px]">
              {use3D && webglSupported ? (
                <ErrorBoundary fallback={fallback2D}>
                  <Suspense fallback={<LoadingView />}>
                    <Universe3DCanvas
                      agents={agents}
                      onSelectAgent={setSelectedAgent}
                      selectedAgentId={selectedAgent?.id}
                      showConnections={showConnections}
                      autoRotate={autoRotate}
                    />
                  </Suspense>
                </ErrorBoundary>
              ) : (
                fallback2D
              )}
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
                  {metrics?.alive_agents || agents.length || 0}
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
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
