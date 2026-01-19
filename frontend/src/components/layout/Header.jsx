import React from 'react';
import { Play, Pause, RotateCcw, Zap } from 'lucide-react';
import { Button } from '../ui/button';
import { universeApi } from '../../services/api';
import { toast } from 'sonner';

export function Header({ metrics, isConnected }) {
  const handleStart = async () => {
    try {
      await universeApi.start();
      toast.success('Simulation démarrée');
    } catch (err) {
      toast.error('Erreur lors du démarrage');
    }
  };

  const handleStop = async () => {
    try {
      await universeApi.stop();
      toast.success('Simulation arrêtée');
    } catch (err) {
      toast.error('Erreur lors de l\'arrêt');
    }
  };

  const handleReset = async () => {
    try {
      await universeApi.reset(25);
      toast.success('Univers réinitialisé');
    } catch (err) {
      toast.error('Erreur lors de la réinitialisation');
    }
  };

  return (
    <header className="h-16 bg-slate-950/80 border-b border-white/10 flex items-center justify-between px-6 fixed top-0 left-64 right-0 z-30 backdrop-blur-xl">
      {/* Left: Tick counter */}
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-2">
          <Zap className="w-4 h-4 text-cyan-400" />
          <span className="font-mono text-sm text-slate-400">TICK</span>
          <span className="font-mono text-lg text-cyan-400 font-bold tabular-nums">
            {metrics?.tick?.toLocaleString() || 0}
          </span>
        </div>
        
        <div className="h-6 w-px bg-white/10" />
        
        <div className="flex items-center gap-4 text-xs font-mono">
          <div>
            <span className="text-slate-500">AGENTS: </span>
            <span className="text-emerald-400">{metrics?.alive_agents || 0}</span>
          </div>
          <div>
            <span className="text-slate-500">ENERGY: </span>
            <span className="text-yellow-400">{(metrics?.avg_energy || 0).toFixed(2)}</span>
          </div>
          <div>
            <span className="text-slate-500">GEN: </span>
            <span className="text-purple-400">{metrics?.max_generation || 0}</span>
          </div>
        </div>
      </div>

      {/* Right: Controls */}
      <div className="flex items-center gap-2">
        {metrics?.is_running ? (
          <Button
            variant="outline"
            size="sm"
            onClick={handleStop}
            className="btn-cyber text-amber-400 border-amber-400/30 hover:border-amber-400/50"
            data-testid="stop-btn"
          >
            <Pause className="w-4 h-4 mr-2" />
            PAUSE
          </Button>
        ) : (
          <Button
            variant="outline"
            size="sm"
            onClick={handleStart}
            className="btn-cyber text-emerald-400 border-emerald-400/30 hover:border-emerald-400/50"
            data-testid="start-btn"
          >
            <Play className="w-4 h-4 mr-2" />
            START
          </Button>
        )}
        
        <Button
          variant="outline"
          size="sm"
          onClick={handleReset}
          className="btn-cyber text-slate-400 border-slate-400/30 hover:border-slate-400/50"
          data-testid="reset-btn"
        >
          <RotateCcw className="w-4 h-4 mr-2" />
          RESET
        </Button>
      </div>
    </header>
  );
}

export default Header;
