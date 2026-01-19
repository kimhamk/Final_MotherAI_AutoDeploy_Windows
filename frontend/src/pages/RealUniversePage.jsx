import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Progress } from '../components/ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import {
  Play, Pause, RefreshCw, Zap, Users, Brain, Heart,
  Dna, Globe, Crown, Skull, Baby, Target, Sparkles,
  ChevronRight, AlertTriangle, Shield, Activity
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Type colors
const TYPE_COLORS = {
  basic: '#6b7280',
  hunter: '#ef4444',
  gatherer: '#22c55e',
  builder: '#f59e0b',
  thinker: '#8b5cf6',
  leader: '#3b82f6',
  mutant: '#ec4899',
  transcended: '#06b6d4'
};

const TYPE_ICONS = {
  basic: Users,
  hunter: Target,
  gatherer: Heart,
  builder: Zap,
  thinker: Brain,
  leader: Crown,
  mutant: Dna,
  transcended: Sparkles
};

function CreatureCard({ creature, onSelect, selected }) {
  const TypeIcon = TYPE_ICONS[creature.type] || Users;
  
  return (
    <div
      onClick={() => onSelect(creature)}
      className={`p-3 rounded-lg border cursor-pointer transition-all ${
        selected ? 'border-cyan-500 bg-cyan-500/10' : 'border-white/10 hover:border-white/30 bg-slate-900/50'
      }`}
    >
      <div className="flex items-center gap-3">
        <div 
          className="w-10 h-10 rounded-full flex items-center justify-center"
          style={{ backgroundColor: TYPE_COLORS[creature.type] + '30' }}
        >
          <TypeIcon className="w-5 h-5" style={{ color: TYPE_COLORS[creature.type] }} />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <span className="font-mono text-sm text-white truncate">{creature.name}</span>
            <Badge variant="outline" className="text-xs" style={{ borderColor: TYPE_COLORS[creature.type] }}>
              {creature.type}
            </Badge>
          </div>
          <div className="flex items-center gap-3 mt-1 text-xs text-slate-400">
            <span>Gen {creature.genome?.generation || 0}</span>
            <span>Age {creature.state?.age || 0}</span>
            <span className={creature.state?.is_alive ? 'text-emerald-400' : 'text-red-400'}>
              {creature.state?.is_alive ? 'ALIVE' : 'DEAD'}
            </span>
          </div>
        </div>
      </div>
      
      {/* Stats bars */}
      <div className="mt-3 space-y-1">
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-500 w-16">Energy</span>
          <Progress value={creature.state?.energy || 0} className="h-1.5 flex-1" />
          <span className="text-xs text-slate-400 w-8">{Math.round(creature.state?.energy || 0)}%</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-500 w-16">Health</span>
          <Progress value={creature.state?.health || 0} className="h-1.5 flex-1" />
          <span className="text-xs text-slate-400 w-8">{Math.round(creature.state?.health || 0)}%</span>
        </div>
      </div>
    </div>
  );
}

function CreatureDetailPanel({ creature }) {
  if (!creature) {
    return (
      <div className="h-full flex items-center justify-center text-slate-500">
        Select a creature to view details
      </div>
    );
  }

  const genome = creature.genome || {};
  const traits = genome.traits || {};
  
  return (
    <div className="space-y-4 p-4">
      {/* Header */}
      <div className="flex items-center gap-4">
        <div 
          className="w-16 h-16 rounded-full flex items-center justify-center"
          style={{ backgroundColor: TYPE_COLORS[creature.type] + '30' }}
        >
          {React.createElement(TYPE_ICONS[creature.type] || Users, {
            className: "w-8 h-8",
            style: { color: TYPE_COLORS[creature.type] }
          })}
        </div>
        <div>
          <h3 className="text-xl font-rajdhani text-white">{creature.name}</h3>
          <div className="flex items-center gap-2 mt-1">
            <Badge style={{ backgroundColor: TYPE_COLORS[creature.type] }}>
              {creature.type.toUpperCase()}
            </Badge>
            <Badge variant="outline">Gen {genome.generation}</Badge>
          </div>
        </div>
      </div>
      
      {/* Vital Stats */}
      <Card className="bg-slate-800/50 border-white/10">
        <CardHeader className="py-2 px-4">
          <CardTitle className="text-sm text-cyan-400">Vital Signs</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 px-4 pb-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <span className="text-xs text-slate-400">Energy</span>
              <Progress value={creature.state?.energy || 0} className="h-2 mt-1" />
            </div>
            <div>
              <span className="text-xs text-slate-400">Health</span>
              <Progress value={creature.state?.health || 0} className="h-2 mt-1" />
            </div>
            <div>
              <span className="text-xs text-slate-400">Happiness</span>
              <Progress value={creature.state?.happiness || 0} className="h-2 mt-1" />
            </div>
            <div>
              <span className="text-xs text-slate-400">Stress</span>
              <Progress value={creature.state?.stress || 0} className="h-2 mt-1" />
            </div>
          </div>
          <div className="flex justify-between text-sm pt-2">
            <span className="text-slate-400">Age: <span className="text-white">{creature.state?.age}</span> / {creature.state?.max_age}</span>
            <span className="text-slate-400">Knowledge: <span className="text-cyan-400">{Math.round(creature.state?.knowledge || 0)}</span></span>
          </div>
        </CardContent>
      </Card>
      
      {/* Genome */}
      <Card className="bg-slate-800/50 border-white/10">
        <CardHeader className="py-2 px-4">
          <CardTitle className="text-sm text-purple-400 flex items-center gap-2">
            <Dna className="w-4 h-4" /> Genome
          </CardTitle>
        </CardHeader>
        <CardContent className="px-4 pb-4">
          <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
            {traits.physical && Object.entries(traits.physical).map(([key, val]) => (
              <div key={key} className="flex justify-between">
                <span className="text-slate-400 capitalize">{key}</span>
                <span className="text-white font-mono">{(val * 100).toFixed(0)}%</span>
              </div>
            ))}
          </div>
          <div className="border-t border-white/10 my-2 pt-2">
            <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
              {traits.cognitive && Object.entries(traits.cognitive).map(([key, val]) => (
                <div key={key} className="flex justify-between">
                  <span className="text-slate-400 capitalize">{key}</span>
                  <span className="text-cyan-400 font-mono">{(val * 100).toFixed(0)}%</span>
                </div>
              ))}
            </div>
          </div>
          <div className="mt-2 text-xs">
            <span className="text-slate-500">DNA Hash: </span>
            <span className="font-mono text-purple-400">{genome.dna_hash}</span>
          </div>
        </CardContent>
      </Card>
      
      {/* Stats */}
      <Card className="bg-slate-800/50 border-white/10">
        <CardHeader className="py-2 px-4">
          <CardTitle className="text-sm text-amber-400">Statistics</CardTitle>
        </CardHeader>
        <CardContent className="px-4 pb-4">
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div className="flex items-center gap-2">
              <Skull className="w-4 h-4 text-red-400" />
              <span className="text-slate-400">Kills:</span>
              <span className="text-white">{creature.stats?.kills || 0}</span>
            </div>
            <div className="flex items-center gap-2">
              <Baby className="w-4 h-4 text-pink-400" />
              <span className="text-slate-400">Children:</span>
              <span className="text-white">{creature.stats?.children || 0}</span>
            </div>
            <div className="flex items-center gap-2">
              <Users className="w-4 h-4 text-blue-400" />
              <span className="text-slate-400">Friends:</span>
              <span className="text-white">{creature.social?.friends_count || 0}</span>
            </div>
            <div className="flex items-center gap-2">
              <Zap className="w-4 h-4 text-amber-400" />
              <span className="text-slate-400">Built:</span>
              <span className="text-white">{creature.stats?.structures_built || 0}</span>
            </div>
          </div>
          <div className="mt-2 text-xs text-slate-500">
            Last action: <span className="text-cyan-400">{creature.last_action || 'none'}</span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function UniverseVisualization({ creatures, selectedId, onSelect }) {
  const canvasRef = useRef(null);
  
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
    ctx.strokeStyle = '#1e293b30';
    ctx.lineWidth = 1;
    for (let i = 0; i < width; i += 20) {
      ctx.beginPath();
      ctx.moveTo(i, 0);
      ctx.lineTo(i, height);
      ctx.stroke();
    }
    for (let i = 0; i < height; i += 20) {
      ctx.beginPath();
      ctx.moveTo(0, i);
      ctx.lineTo(width, i);
      ctx.stroke();
    }
    
    // Draw creatures
    const aliveCreatures = creatures.filter(c => c.state?.is_alive);
    
    aliveCreatures.forEach(creature => {
      const x = (creature.position?.x || 0) * (width / 100);
      const y = (creature.position?.y || 0) * (height / 100);
      const color = TYPE_COLORS[creature.type] || '#6b7280';
      const isSelected = creature.id === selectedId;
      
      // Draw creature
      ctx.beginPath();
      ctx.arc(x, y, isSelected ? 8 : 5, 0, Math.PI * 2);
      ctx.fillStyle = color;
      ctx.fill();
      
      if (isSelected) {
        ctx.strokeStyle = '#22d3ee';
        ctx.lineWidth = 2;
        ctx.stroke();
        
        // Name label
        ctx.fillStyle = '#fff';
        ctx.font = '10px monospace';
        ctx.fillText(creature.name, x + 10, y + 3);
      }
      
      // Energy indicator
      const energyPct = (creature.state?.energy || 0) / 100;
      ctx.beginPath();
      ctx.arc(x, y, isSelected ? 10 : 7, -Math.PI / 2, -Math.PI / 2 + (Math.PI * 2 * energyPct));
      ctx.strokeStyle = energyPct > 0.3 ? '#22c55e' : '#ef4444';
      ctx.lineWidth = 1;
      ctx.stroke();
    });
    
  }, [creatures, selectedId]);
  
  const handleClick = (e) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left) * (canvas.width / rect.width);
    const y = (e.clientY - rect.top) * (canvas.height / rect.height);
    
    // Find clicked creature
    const clicked = creatures.find(c => {
      const cx = (c.position?.x || 0) * (canvas.width / 100);
      const cy = (c.position?.y || 0) * (canvas.height / 100);
      return Math.sqrt((x - cx) ** 2 + (y - cy) ** 2) < 15;
    });
    
    if (clicked) {
      onSelect(clicked);
    }
  };
  
  return (
    <canvas 
      ref={canvasRef} 
      width={600} 
      height={400}
      onClick={handleClick}
      className="w-full h-full rounded-lg cursor-crosshair"
      style={{ background: '#030712' }}
    />
  );
}

export default function RealUniversePage() {
  const [universes, setUniverses] = useState([]);
  const [currentUniverse, setCurrentUniverse] = useState(null);
  const [creatures, setCreatures] = useState([]);
  const [stats, setStats] = useState(null);
  const [events, setEvents] = useState([]);
  const [selectedCreature, setSelectedCreature] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [loading, setLoading] = useState(false);
  const intervalRef = useRef(null);
  
  // Fetch universes
  const fetchUniverses = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/api/real-universe/list`);
      const data = await res.json();
      setUniverses(data.universes || []);
      
      if (data.main_universe && !currentUniverse) {
        setCurrentUniverse(data.main_universe);
      }
    } catch (err) {
      console.error('Failed to fetch universes:', err);
    }
  }, [currentUniverse]);
  
  // Fetch universe data
  const fetchUniverseData = useCallback(async () => {
    if (!currentUniverse) return;
    
    try {
      const [creaturesRes, statsRes, eventsRes] = await Promise.all([
        fetch(`${API_URL}/api/real-universe/${currentUniverse}/creatures?limit=200`),
        fetch(`${API_URL}/api/real-universe/${currentUniverse}/stats`),
        fetch(`${API_URL}/api/real-universe/${currentUniverse}/events?limit=20`)
      ]);
      
      const creaturesData = await creaturesRes.json();
      const statsData = await statsRes.json();
      const eventsData = await eventsRes.json();
      
      setCreatures(creaturesData.creatures || []);
      setStats(statsData);
      setEvents(eventsData.events || []);
      
      // Update selected creature
      if (selectedCreature) {
        const updated = creaturesData.creatures?.find(c => c.id === selectedCreature.id);
        if (updated) setSelectedCreature(updated);
      }
    } catch (err) {
      console.error('Failed to fetch universe data:', err);
    }
  }, [currentUniverse, selectedCreature]);
  
  // Initial load
  useEffect(() => {
    fetchUniverses();
  }, [fetchUniverses]);
  
  // Load universe data when selected
  useEffect(() => {
    if (currentUniverse) {
      fetchUniverseData();
    }
  }, [currentUniverse, fetchUniverseData]);
  
  // Auto-step when running
  useEffect(() => {
    if (isRunning && currentUniverse) {
      intervalRef.current = setInterval(async () => {
        await fetch(`${API_URL}/api/real-universe/${currentUniverse}/step?steps=1`, { method: 'POST' });
        fetchUniverseData();
      }, 500);
    } else {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    }
    
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [isRunning, currentUniverse, fetchUniverseData]);
  
  // God mode actions
  const godAction = async (action, params = {}) => {
    if (!currentUniverse) return;
    setLoading(true);
    try {
      const queryStr = new URLSearchParams(params).toString();
      await fetch(`${API_URL}/api/real-universe/${currentUniverse}/god/${action}?${queryStr}`, { method: 'POST' });
      await fetchUniverseData();
    } catch (err) {
      console.error('God action failed:', err);
    }
    setLoading(false);
  };
  
  // Create new universe
  const createUniverse = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/real-universe/create`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: `Universe-${Date.now()}`,
          owner_id: 'CREATOR',
          initial_population: 30
        })
      });
      const data = await res.json();
      if (data.success) {
        await fetchUniverses();
        setCurrentUniverse(data.universe.id);
      }
    } catch (err) {
      console.error('Failed to create universe:', err);
    }
    setLoading(false);
  };
  
  return (
    <div className="min-h-screen p-6 space-y-6" data-testid="real-universe-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani font-bold text-white flex items-center gap-3">
            <Globe className="w-8 h-8 text-cyan-400" />
            REAL UNIVERSE
          </h1>
          <p className="text-slate-400 text-sm">Living creatures with real DNA evolution</p>
        </div>
        
        <div className="flex items-center gap-3">
          <select
            value={currentUniverse || ''}
            onChange={(e) => setCurrentUniverse(e.target.value)}
            className="bg-slate-800 border border-white/10 rounded px-3 py-2 text-white text-sm"
          >
            {universes.map(u => (
              <option key={u.id} value={u.id}>{u.name}</option>
            ))}
          </select>
          
          <Button onClick={createUniverse} disabled={loading} variant="outline" size="sm">
            <Sparkles className="w-4 h-4 mr-2" /> New Universe
          </Button>
          
          <Button
            onClick={() => setIsRunning(!isRunning)}
            className={isRunning ? 'bg-red-500 hover:bg-red-600' : 'bg-emerald-500 hover:bg-emerald-600'}
          >
            {isRunning ? <Pause className="w-4 h-4 mr-2" /> : <Play className="w-4 h-4 mr-2" />}
            {isRunning ? 'Stop' : 'Start'}
          </Button>
          
          <Button onClick={fetchUniverseData} variant="ghost" size="sm">
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </Button>
        </div>
      </div>
      
      {/* Stats Bar */}
      {stats && (
        <div className="grid grid-cols-6 gap-4">
          <Card className="bg-slate-900/50 border-cyan-500/20">
            <CardContent className="p-4 text-center">
              <div className="text-2xl font-bold text-cyan-400">{stats.tick}</div>
              <div className="text-xs text-slate-400">Tick</div>
            </CardContent>
          </Card>
          <Card className="bg-slate-900/50 border-emerald-500/20">
            <CardContent className="p-4 text-center">
              <div className="text-2xl font-bold text-emerald-400">{stats.population}</div>
              <div className="text-xs text-slate-400">Population</div>
            </CardContent>
          </Card>
          <Card className="bg-slate-900/50 border-pink-500/20">
            <CardContent className="p-4 text-center">
              <div className="text-2xl font-bold text-pink-400">{stats.total_births}</div>
              <div className="text-xs text-slate-400">Births</div>
            </CardContent>
          </Card>
          <Card className="bg-slate-900/50 border-red-500/20">
            <CardContent className="p-4 text-center">
              <div className="text-2xl font-bold text-red-400">{stats.total_deaths}</div>
              <div className="text-xs text-slate-400">Deaths</div>
            </CardContent>
          </Card>
          <Card className="bg-slate-900/50 border-purple-500/20">
            <CardContent className="p-4 text-center">
              <div className="text-2xl font-bold text-purple-400">{stats.max_generation}</div>
              <div className="text-xs text-slate-400">Max Gen</div>
            </CardContent>
          </Card>
          <Card className="bg-slate-900/50 border-amber-500/20">
            <CardContent className="p-4 text-center">
              <div className="text-2xl font-bold text-amber-400">{(stats.avg_intelligence * 100).toFixed(0)}%</div>
              <div className="text-xs text-slate-400">Avg Intel</div>
            </CardContent>
          </Card>
        </div>
      )}
      
      {/* Main Content */}
      <div className="grid grid-cols-12 gap-6">
        {/* Universe View */}
        <div className="col-span-7">
          <Card className="bg-slate-900/50 border-white/10">
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle className="text-cyan-400">Universe View</CardTitle>
              <div className="flex gap-2">
                <Button 
                  size="sm" 
                  variant="outline" 
                  onClick={() => godAction('rain-resources', { amount: 30 })}
                  disabled={loading}
                >
                  <Zap className="w-4 h-4 mr-1" /> Rain Energy
                </Button>
                <Button 
                  size="sm" 
                  variant="outline"
                  onClick={() => godAction('mass-mutation', { mutation_strength: 0.2 })}
                  disabled={loading}
                >
                  <Dna className="w-4 h-4 mr-1" /> Mass Mutation
                </Button>
                <Button 
                  size="sm" 
                  variant="destructive"
                  onClick={() => godAction('extinction-event', { survival_chance: 0.4 })}
                  disabled={loading}
                >
                  <AlertTriangle className="w-4 h-4 mr-1" /> Extinction
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <UniverseVisualization 
                creatures={creatures} 
                selectedId={selectedCreature?.id}
                onSelect={setSelectedCreature}
              />
            </CardContent>
          </Card>
          
          {/* Events Log */}
          <Card className="bg-slate-900/50 border-white/10 mt-4">
            <CardHeader className="py-3">
              <CardTitle className="text-sm text-amber-400 flex items-center gap-2">
                <Activity className="w-4 h-4" /> Recent Events
              </CardTitle>
            </CardHeader>
            <CardContent className="max-h-32 overflow-y-auto">
              <div className="space-y-1">
                {events.slice(-10).reverse().map((event, i) => (
                  <div key={i} className="text-xs font-mono flex items-center gap-2">
                    <span className="text-slate-500">T{event.tick}</span>
                    <Badge variant="outline" className="text-[10px]">{event.type}</Badge>
                    <span className="text-slate-300">{JSON.stringify(event).slice(0, 60)}...</span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
        
        {/* Right Panel */}
        <div className="col-span-5">
          <Tabs defaultValue="creatures">
            <TabsList className="w-full">
              <TabsTrigger value="creatures" className="flex-1">Creatures</TabsTrigger>
              <TabsTrigger value="detail" className="flex-1">Detail</TabsTrigger>
            </TabsList>
            
            <TabsContent value="creatures" className="mt-4">
              <Card className="bg-slate-900/50 border-white/10">
                <CardHeader className="py-3">
                  <CardTitle className="text-sm text-slate-300">
                    Living Creatures ({creatures.filter(c => c.state?.is_alive).length})
                  </CardTitle>
                </CardHeader>
                <CardContent className="max-h-[500px] overflow-y-auto space-y-2">
                  {creatures.filter(c => c.state?.is_alive).slice(0, 50).map(creature => (
                    <CreatureCard
                      key={creature.id}
                      creature={creature}
                      selected={selectedCreature?.id === creature.id}
                      onSelect={setSelectedCreature}
                    />
                  ))}
                </CardContent>
              </Card>
            </TabsContent>
            
            <TabsContent value="detail" className="mt-4">
              <Card className="bg-slate-900/50 border-white/10 min-h-[500px]">
                <CreatureDetailPanel creature={selectedCreature} />
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </div>
  );
}
