import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { useUniverse } from '../context/UniverseContext';
import { 
  Brain, Cpu, Globe, Shield, Zap, Activity, 
  Download, Eye, Settings, Play, Pause, RefreshCw,
  Database, Wifi, Lock, GitBranch
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Canvas-based 3D-like visualization
function CentralVisualization({ systemData, onSystemClick }) {
  const canvasRef = useRef(null);
  const animationRef = useRef(null);
  const [hoveredSystem, setHoveredSystem] = useState(null);
  const angleRef = useRef(0);
  
  const systems = [
    { id: 'quantum', label: 'Quantum', color: '#a78bfa', angle: 0 },
    { id: 'security', label: 'Security', color: '#ef4444', angle: Math.PI * 0.25 },
    { id: 'multiverse', label: 'Multiverse', color: '#22c55e', angle: Math.PI * 0.5 },
    { id: 'awareness', label: 'Awareness', color: '#f59e0b', angle: Math.PI * 0.75 },
    { id: 'evolution', label: 'Evolution', color: '#ec4899', angle: Math.PI },
    { id: 'trading', label: 'Trading', color: '#06b6d4', angle: Math.PI * 1.25 },
    { id: 'github', label: 'GitHub', color: '#8b5cf6', angle: Math.PI * 1.5 },
    { id: 'desktop', label: 'Desktop', color: '#14b8a6', angle: Math.PI * 1.75 },
  ];
  
  const draw = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;
    
    // Clear
    ctx.fillStyle = '#030712';
    ctx.fillRect(0, 0, width, height);
    
    // Draw stars
    for (let i = 0; i < 100; i++) {
      const x = (Math.sin(i * 0.5 + angleRef.current * 0.1) + 1) * width / 2;
      const y = (Math.cos(i * 0.7 + angleRef.current * 0.05) + 1) * height / 2;
      ctx.fillStyle = `rgba(255, 255, 255, ${0.2 + Math.sin(i + angleRef.current) * 0.2})`;
      ctx.beginPath();
      ctx.arc(x, y, 1, 0, Math.PI * 2);
      ctx.fill();
    }
    
    // Draw connection rings
    ctx.strokeStyle = '#22d3ee30';
    ctx.lineWidth = 1;
    [80, 120, 160].forEach(radius => {
      ctx.beginPath();
      ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
      ctx.stroke();
    });
    
    // Draw connections to center
    systems.forEach(sys => {
      const x = centerX + Math.cos(sys.angle + angleRef.current * 0.2) * 140;
      const y = centerY + Math.sin(sys.angle + angleRef.current * 0.2) * 140;
      
      ctx.strokeStyle = sys.color + '40';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(centerX, centerY);
      ctx.lineTo(x, y);
      ctx.stroke();
    });
    
    // Draw center core
    const coreGradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, 50);
    coreGradient.addColorStop(0, '#22d3ee');
    coreGradient.addColorStop(0.5, '#22d3ee80');
    coreGradient.addColorStop(1, 'transparent');
    ctx.fillStyle = coreGradient;
    ctx.beginPath();
    ctx.arc(centerX, centerY, 50, 0, Math.PI * 2);
    ctx.fill();
    
    // Inner core
    ctx.fillStyle = '#030712';
    ctx.beginPath();
    ctx.arc(centerX, centerY, 25, 0, Math.PI * 2);
    ctx.fill();
    
    ctx.fillStyle = '#22d3ee';
    ctx.beginPath();
    ctx.arc(centerX, centerY, 20, 0, Math.PI * 2);
    ctx.fill();
    
    // Core label
    ctx.fillStyle = '#fff';
    ctx.font = 'bold 10px monospace';
    ctx.textAlign = 'center';
    ctx.fillText('MOTHER', centerX, centerY - 3);
    ctx.fillText('AI', centerX, centerY + 8);
    
    // Draw system nodes
    systems.forEach(sys => {
      const x = centerX + Math.cos(sys.angle + angleRef.current * 0.2) * 140;
      const y = centerY + Math.sin(sys.angle + angleRef.current * 0.2) * 140;
      const isHovered = hoveredSystem === sys.id;
      const radius = isHovered ? 25 : 20;
      
      // Glow
      const glow = ctx.createRadialGradient(x, y, 0, x, y, radius + 10);
      glow.addColorStop(0, sys.color + '60');
      glow.addColorStop(1, 'transparent');
      ctx.fillStyle = glow;
      ctx.beginPath();
      ctx.arc(x, y, radius + 10, 0, Math.PI * 2);
      ctx.fill();
      
      // Node
      ctx.fillStyle = sys.color;
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, Math.PI * 2);
      ctx.fill();
      
      // Inner circle
      ctx.fillStyle = '#030712';
      ctx.beginPath();
      ctx.arc(x, y, radius - 5, 0, Math.PI * 2);
      ctx.fill();
      
      // Label
      ctx.fillStyle = sys.color;
      ctx.font = '10px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(sys.label, x, y + radius + 15);
      
      // Value
      if (systemData && systemData[sys.id]) {
        ctx.fillStyle = '#fff';
        ctx.font = '8px monospace';
        ctx.fillText(systemData[sys.id], x, y + radius + 25);
      }
    });
    
    // Rotating particles
    for (let i = 0; i < 20; i++) {
      const particleAngle = angleRef.current + (i * Math.PI * 2 / 20);
      const particleRadius = 100 + Math.sin(angleRef.current * 2 + i) * 20;
      const px = centerX + Math.cos(particleAngle) * particleRadius;
      const py = centerY + Math.sin(particleAngle) * particleRadius;
      
      ctx.fillStyle = '#22d3ee80';
      ctx.beginPath();
      ctx.arc(px, py, 2, 0, Math.PI * 2);
      ctx.fill();
    }
    
    angleRef.current += 0.01;
    animationRef.current = requestAnimationFrame(draw);
  }, [systemData, hoveredSystem]);
  
  useEffect(() => {
    draw();
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [draw]);
  
  const handleClick = (e) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left) * (canvas.width / rect.width);
    const y = (e.clientY - rect.top) * (canvas.height / rect.height);
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    
    systems.forEach(sys => {
      const sx = centerX + Math.cos(sys.angle + angleRef.current * 0.2) * 140;
      const sy = centerY + Math.sin(sys.angle + angleRef.current * 0.2) * 140;
      const dist = Math.sqrt((x - sx) ** 2 + (y - sy) ** 2);
      
      if (dist < 25) {
        onSystemClick(sys.id);
      }
    });
  };
  
  return (
    <canvas
      ref={canvasRef}
      width={500}
      height={400}
      onClick={handleClick}
      className="w-full h-full rounded-lg cursor-pointer"
      style={{ background: '#030712' }}
    />
  );
}

export default function Dashboard3DPage() {
  const { metrics } = useUniverse();
  const [systemData, setSystemData] = useState({});
  const [selectedSystem, setSelectedSystem] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [directive, setDirective] = useState(null);
  
  // Fetch all system data
  const fetchData = useCallback(async () => {
    try {
      const [
        maintenanceRes,
        quantumRes,
        securityRes,
        awarenessRes,
        directiveRes
      ] = await Promise.all([
        fetch(`${API_URL}/api/maintenance/status`).then(r => r.json()).catch(() => ({})),
        fetch(`${API_URL}/api/quantum/state`).then(r => r.json()).catch(() => ({})),
        fetch(`${API_URL}/api/security/stats`).then(r => r.json()).catch(() => ({})),
        fetch(`${API_URL}/api/awareness/status`).then(r => r.json()).catch(() => ({})),
        fetch(`${API_URL}/api/evolution-system/directive`).then(r => r.json()).catch(() => ({}))
      ]);
      
      setSystemData({
        health: maintenanceRes.health || 'healthy',
        quantum: `${quantumRes.jobs_processed || 0} jobs`,
        security: `${securityRes.total_events || 0} events`,
        awareness: `${awarenessRes.knowledge_entries || 0} entries`,
        multiverse: `${metrics?.alive_agents || 0} agents`,
        evolution: `Gen ${metrics?.max_generation || 0}`,
        trading: 'Active',
        github: 'Connected',
        desktop: 'Ready',
        isProcessing: false
      });
      
      setDirective(directiveRes);
    } catch (err) {
      console.error('Failed to fetch system data:', err);
    }
  }, [metrics]);
  
  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, [fetchData]);
  
  const downloadDesktopAgent = async () => {
    setIsLoading(true);
    try {
      window.open(`${API_URL}/api/desktop/download-agent`, '_blank');
    } catch (err) {
      console.error('Download failed:', err);
    }
    setIsLoading(false);
  };
  
  return (
    <div className="min-h-screen p-6" data-testid="dashboard-3d">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-rajdhani font-bold text-white flex items-center gap-3">
            <Brain className="w-8 h-8 text-cyan-400" />
            MOTHER AI CENTRAL
          </h1>
          <p className="text-slate-400 text-sm">Central Cognitive Core - All Systems Monitor</p>
        </div>
        
        <div className="flex items-center gap-3">
          <Badge className={`${
            directive?.directive_active ? 'bg-emerald-500' : 'bg-red-500'
          }`}>
            <Lock className="w-3 h-3 mr-1" />
            DIRECTIVE {directive?.directive_active ? 'ACTIVE' : 'INACTIVE'}
          </Badge>
          <Button onClick={fetchData} variant="ghost" size="sm">
            <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
          </Button>
        </div>
      </div>
      
      {/* Main Grid */}
      <div className="grid grid-cols-12 gap-6">
        {/* Central Visualization */}
        <div className="col-span-7">
          <Card className="bg-slate-900/50 border-cyan-500/20">
            <CardHeader>
              <CardTitle className="text-cyan-400 flex items-center gap-2">
                <Cpu className="w-5 h-5" />
                System Overview
              </CardTitle>
            </CardHeader>
            <CardContent>
              <CentralVisualization 
                systemData={systemData}
                onSystemClick={setSelectedSystem}
              />
            </CardContent>
          </Card>
        </div>
        
        {/* Right Panel */}
        <div className="col-span-5 space-y-4">
          {/* Status Card */}
          <Card className="bg-slate-900/50 border-white/10">
            <CardHeader className="pb-2">
              <CardTitle className="text-white flex items-center gap-2">
                <Activity className="w-5 h-5 text-emerald-400" />
                System Status
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-slate-400">Core Health</span>
                <Badge className={`${
                  systemData.health === 'healthy' ? 'bg-emerald-500' :
                  systemData.health === 'degraded' ? 'bg-amber-500' : 'bg-red-500'
                }`}>
                  {systemData.health?.toUpperCase() || 'UNKNOWN'}
                </Badge>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-slate-400">Active Agents</span>
                <span className="text-white font-mono">{metrics?.alive_agents || 0}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-slate-400">Knowledge Base</span>
                <span className="text-cyan-400 font-mono">{systemData.awareness}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-slate-400">Quantum Jobs</span>
                <span className="text-purple-400 font-mono">{systemData.quantum}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-slate-400">Security Events</span>
                <span className="text-red-400 font-mono">{systemData.security}</span>
              </div>
            </CardContent>
          </Card>
          
          {/* Desktop Agent Card */}
          <Card className="bg-gradient-to-br from-purple-900/30 to-slate-900/50 border-purple-500/30">
            <CardHeader className="pb-2">
              <CardTitle className="text-purple-400 flex items-center gap-2">
                <Download className="w-5 h-5" />
                Desktop Agent
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-slate-400 mb-4">
                Install the desktop agent on your PC to allow Mother AI to see your screen and control your computer.
              </p>
              <Button 
                onClick={downloadDesktopAgent}
                disabled={isLoading}
                className="w-full bg-purple-500 hover:bg-purple-600"
              >
                <Download className="w-4 h-4 mr-2" />
                Download Agent
              </Button>
            </CardContent>
          </Card>
          
          {/* Quick Actions */}
          <Card className="bg-slate-900/50 border-white/10">
            <CardHeader className="pb-2">
              <CardTitle className="text-slate-300 text-sm">Quick Actions</CardTitle>
            </CardHeader>
            <CardContent className="grid grid-cols-2 gap-2">
              <Button size="sm" variant="outline" className="text-cyan-400 border-cyan-400/30">
                <Eye className="w-4 h-4 mr-1" /> Scan
              </Button>
              <Button size="sm" variant="outline" className="text-emerald-400 border-emerald-400/30">
                <Activity className="w-4 h-4 mr-1" /> Diagnostics
              </Button>
              <Button size="sm" variant="outline" className="text-purple-400 border-purple-400/30">
                <GitBranch className="w-4 h-4 mr-1" /> GitHub
              </Button>
              <Button size="sm" variant="outline" className="text-amber-400 border-amber-400/30">
                <Settings className="w-4 h-4 mr-1" /> Configure
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
      
      {/* Bottom Stats */}
      <div className="grid grid-cols-6 gap-4 mt-6">
        <Card className="bg-slate-900/50 border-cyan-500/20">
          <CardContent className="p-4 text-center">
            <Cpu className="w-6 h-6 text-cyan-400 mx-auto mb-2" />
            <div className="text-xs text-slate-400">Quantum</div>
            <div className="text-lg font-bold text-cyan-400">{systemData.quantum}</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-red-500/20">
          <CardContent className="p-4 text-center">
            <Shield className="w-6 h-6 text-red-400 mx-auto mb-2" />
            <div className="text-xs text-slate-400">Security</div>
            <div className="text-lg font-bold text-red-400">{systemData.security}</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-emerald-500/20">
          <CardContent className="p-4 text-center">
            <Globe className="w-6 h-6 text-emerald-400 mx-auto mb-2" />
            <div className="text-xs text-slate-400">Multiverse</div>
            <div className="text-lg font-bold text-emerald-400">{systemData.multiverse}</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-amber-500/20">
          <CardContent className="p-4 text-center">
            <Brain className="w-6 h-6 text-amber-400 mx-auto mb-2" />
            <div className="text-xs text-slate-400">Awareness</div>
            <div className="text-lg font-bold text-amber-400">{systemData.awareness}</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-purple-500/20">
          <CardContent className="p-4 text-center">
            <Zap className="w-6 h-6 text-purple-400 mx-auto mb-2" />
            <div className="text-xs text-slate-400">Evolution</div>
            <div className="text-lg font-bold text-purple-400">{systemData.evolution}</div>
          </CardContent>
        </Card>
        <Card className="bg-slate-900/50 border-teal-500/20">
          <CardContent className="p-4 text-center">
            <Database className="w-6 h-6 text-teal-400 mx-auto mb-2" />
            <div className="text-xs text-slate-400">Trading</div>
            <div className="text-lg font-bold text-teal-400">{systemData.trading}</div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
