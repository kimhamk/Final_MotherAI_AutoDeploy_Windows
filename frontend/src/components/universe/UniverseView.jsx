import React, { useMemo, useState } from 'react';
import { cn } from '../../lib/utils';
import { 
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from '../ui/tooltip';

export function UniverseView({ agents, onSelectAgent, selectedAgentId }) {
  const [hoveredAgent, setHoveredAgent] = useState(null);

  // Group agents by generation for coloring
  const maxGen = useMemo(() => {
    if (!agents?.length) return 1;
    return Math.max(...agents.map(a => a.generation || 0), 1);
  }, [agents]);

  const getAgentColor = (agent) => {
    const genRatio = (agent.generation || 0) / maxGen;
    const energyRatio = Math.min(agent.energy || 0, 3) / 3;
    
    // Color based on generation (cyan -> purple) and energy (brightness)
    const hue = 180 + genRatio * 100; // cyan to purple
    const saturation = 70 + energyRatio * 30;
    const lightness = 40 + energyRatio * 20;
    
    return `hsl(${hue}, ${saturation}%, ${lightness}%)`;
  };

  const getAgentSize = (agent) => {
    const energyRatio = Math.min(agent.energy || 0, 3) / 3;
    return 6 + energyRatio * 6; // 6-12px
  };

  return (
    <div className="relative w-full h-[400px] bg-slate-900/50 rounded-sm border border-white/10 overflow-hidden">
      {/* Grid overlay */}
      <div className="absolute inset-0 grid-bg opacity-30" />
      
      {/* Glow effect in center */}
      <div 
        className="absolute inset-0 pointer-events-none"
        style={{
          background: 'radial-gradient(circle at 50% 50%, rgba(6,182,212,0.1) 0%, transparent 60%)'
        }}
      />

      {/* Agents */}
      <TooltipProvider delayDuration={100}>
        {agents?.map((agent) => {
          const x = (agent.x || 0.5) * 100;
          const y = (agent.y || 0.5) * 100;
          const size = getAgentSize(agent);
          const color = getAgentColor(agent);
          const isSelected = agent.id === selectedAgentId;
          const isHovered = agent.id === hoveredAgent;

          return (
            <Tooltip key={agent.id}>
              <TooltipTrigger asChild>
                <div
                  className={cn(
                    "absolute rounded-full cursor-pointer transition-all duration-200",
                    isSelected && "ring-2 ring-cyan-400 ring-offset-2 ring-offset-slate-900",
                    "hover:z-10"
                  )}
                  style={{
                    left: `${x}%`,
                    top: `${y}%`,
                    width: `${size}px`,
                    height: `${size}px`,
                    backgroundColor: color,
                    boxShadow: isHovered || isSelected 
                      ? `0 0 15px ${color}` 
                      : `0 0 8px ${color}80`,
                    transform: `translate(-50%, -50%) scale(${isHovered ? 1.5 : 1})`,
                  }}
                  onClick={() => onSelectAgent?.(agent)}
                  onMouseEnter={() => setHoveredAgent(agent.id)}
                  onMouseLeave={() => setHoveredAgent(null)}
                  data-testid={`agent-dot-${agent.id}`}
                />
              </TooltipTrigger>
              <TooltipContent 
                side="top" 
                className="glass border-cyan-500/20 font-mono text-xs"
              >
                <div className="space-y-1">
                  <div className="text-cyan-400 font-bold">{agent.marker}</div>
                  <div className="text-slate-400">
                    Energy: {(agent.energy || 0).toFixed(2)}
                  </div>
                  <div className="text-slate-400">
                    Gen: {agent.generation || 0}
                  </div>
                </div>
              </TooltipContent>
            </Tooltip>
          );
        })}
      </TooltipProvider>

      {/* Empty state */}
      {(!agents || agents.length === 0) && (
        <div className="absolute inset-0 flex items-center justify-center text-slate-500 font-mono text-sm">
          NO AGENTS IN UNIVERSE
        </div>
      )}

      {/* Legend */}
      <div className="absolute bottom-3 left-3 flex items-center gap-4 text-[10px] font-mono text-slate-500">
        <div className="flex items-center gap-1">
          <div className="w-2 h-2 rounded-full bg-cyan-400" />
          <span>Gen 0</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-2 h-2 rounded-full bg-purple-400" />
          <span>Gen Max</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-1.5 h-1.5 rounded-full bg-slate-400" />
          <span>Low E</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 rounded-full bg-slate-400" />
          <span>High E</span>
        </div>
      </div>

      {/* Agent count */}
      <div className="absolute top-3 right-3 font-mono text-xs text-cyan-400/70">
        {agents?.length || 0} AGENTS
      </div>
    </div>
  );
}

export default UniverseView;
