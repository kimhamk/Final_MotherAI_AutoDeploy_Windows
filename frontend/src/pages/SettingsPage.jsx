import React, { useState } from 'react';
import { universeApi } from '../../services/api';
import { useUniverse } from '../../context/UniverseContext';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Slider } from '../../components/ui/slider';
import { Switch } from '../../components/ui/switch';
import { Label } from '../../components/ui/label';
import { Settings, RotateCcw, Save, Zap } from 'lucide-react';
import { toast } from 'sonner';

export default function SettingsPage() {
  const { metrics } = useUniverse();
  const [config, setConfig] = useState({
    initialAgents: 25,
    maxAgents: 200,
    stepIntervalMs: 250,
  });

  const handleReset = async () => {
    try {
      await universeApi.reset(config.initialAgents);
      toast.success(`Univers réinitialisé avec ${config.initialAgents} agents`);
    } catch (err) {
      toast.error('Erreur lors de la réinitialisation');
    }
  };

  return (
    <div className="space-y-6" data-testid="settings-page">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-rajdhani text-white">CONFIGURATION</h1>
        <p className="text-sm text-slate-500 font-mono">
          Paramètres du système Mother AI
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Universe Settings */}
        <Card className="card-cyber">
          <CardHeader className="border-b border-white/5 pb-3">
            <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase tracking-wider flex items-center gap-2">
              <Zap className="w-4 h-4" />
              Universe Settings
            </CardTitle>
          </CardHeader>
          <CardContent className="p-4 space-y-6">
            <div>
              <Label className="text-xs font-mono text-slate-400">
                Initial Agents Count
              </Label>
              <div className="flex items-center gap-4 mt-2">
                <Slider
                  value={[config.initialAgents]}
                  onValueChange={([v]) => setConfig(c => ({ ...c, initialAgents: v }))}
                  min={5}
                  max={100}
                  step={5}
                  className="flex-1"
                />
                <span className="text-cyan-400 font-mono w-12 text-right">
                  {config.initialAgents}
                </span>
              </div>
            </div>

            <div>
              <Label className="text-xs font-mono text-slate-400">
                Max Agents
              </Label>
              <div className="flex items-center gap-4 mt-2">
                <Slider
                  value={[config.maxAgents]}
                  onValueChange={([v]) => setConfig(c => ({ ...c, maxAgents: v }))}
                  min={50}
                  max={500}
                  step={50}
                  className="flex-1"
                />
                <span className="text-cyan-400 font-mono w-12 text-right">
                  {config.maxAgents}
                </span>
              </div>
            </div>

            <div>
              <Label className="text-xs font-mono text-slate-400">
                Step Interval (ms)
              </Label>
              <div className="flex items-center gap-4 mt-2">
                <Slider
                  value={[config.stepIntervalMs]}
                  onValueChange={([v]) => setConfig(c => ({ ...c, stepIntervalMs: v }))}
                  min={100}
                  max={1000}
                  step={50}
                  className="flex-1"
                />
                <span className="text-cyan-400 font-mono w-16 text-right">
                  {config.stepIntervalMs}ms
                </span>
              </div>
            </div>

            <Button
              onClick={handleReset}
              className="w-full btn-cyber bg-amber-500 hover:bg-amber-600 text-black"
              data-testid="reset-universe-btn"
            >
              <RotateCcw className="w-4 h-4 mr-2" />
              RESET UNIVERSE
            </Button>
          </CardContent>
        </Card>

        {/* System Status */}
        <Card className="card-cyber">
          <CardHeader className="border-b border-white/5 pb-3">
            <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase tracking-wider flex items-center gap-2">
              <Settings className="w-4 h-4" />
              System Status
            </CardTitle>
          </CardHeader>
          <CardContent className="p-4 space-y-4">
            <div className="space-y-3">
              <div className="flex items-center justify-between py-2 border-b border-white/5">
                <span className="text-sm text-slate-400">Simulation Status</span>
                <span className={`font-mono text-sm ${metrics?.is_running ? 'text-emerald-400' : 'text-amber-400'}`}>
                  {metrics?.is_running ? 'RUNNING' : 'STOPPED'}
                </span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-white/5">
                <span className="text-sm text-slate-400">Current Tick</span>
                <span className="font-mono text-sm text-cyan-400">
                  {metrics?.tick?.toLocaleString() || 0}
                </span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-white/5">
                <span className="text-sm text-slate-400">Alive Agents</span>
                <span className="font-mono text-sm text-emerald-400">
                  {metrics?.alive_agents || 0}
                </span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-white/5">
                <span className="text-sm text-slate-400">Total Births</span>
                <span className="font-mono text-sm text-blue-400">
                  {metrics?.total_births || 0}
                </span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-white/5">
                <span className="text-sm text-slate-400">Total Deaths</span>
                <span className="font-mono text-sm text-red-400">
                  {metrics?.total_deaths || 0}
                </span>
              </div>
              <div className="flex items-center justify-between py-2">
                <span className="text-sm text-slate-400">Max Generation</span>
                <span className="font-mono text-sm text-purple-400">
                  {metrics?.max_generation || 0}
                </span>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* About */}
        <Card className="card-cyber lg:col-span-2">
          <CardHeader className="border-b border-white/5 pb-3">
            <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase tracking-wider">
              About Mother AI
            </CardTitle>
          </CardHeader>
          <CardContent className="p-4">
            <div className="prose prose-invert prose-sm max-w-none">
              <p className="text-slate-400">
                <strong className="text-white">Mother AI</strong> est un <strong className="text-cyan-400">Organisme Cognitif Central</strong> conçu 
                pour piloter, structurer et faire évoluer des écosystèmes complexes.
              </p>
              <p className="text-slate-400 mt-2">
                Ce système supervise un univers virtuel d'agents autonomes qui évoluent, 
                se reproduisent et interagissent selon des traits génétiques simulés 
                (agressivité, coopération, intelligence).
              </p>
              <div className="mt-4 flex gap-2 flex-wrap">
                <span className="px-2 py-1 bg-cyan-500/10 text-cyan-400 text-xs font-mono rounded">GPT-5.2 Core</span>
                <span className="px-2 py-1 bg-purple-500/10 text-purple-400 text-xs font-mono rounded">FastAPI</span>
                <span className="px-2 py-1 bg-emerald-500/10 text-emerald-400 text-xs font-mono rounded">React</span>
                <span className="px-2 py-1 bg-amber-500/10 text-amber-400 text-xs font-mono rounded">MongoDB</span>
                <span className="px-2 py-1 bg-blue-500/10 text-blue-400 text-xs font-mono rounded">WebSocket</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
