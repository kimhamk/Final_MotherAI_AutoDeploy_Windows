import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { 
  Brain, 
  Activity, 
  Users, 
  MessageSquare, 
  FolderKanban, 
  Building2,
  ScrollText,
  Settings,
  Zap,
  Clock,
  Sparkles,
  Box,
  Shield,
  Infinity
} from 'lucide-react';
import { cn } from '../../lib/utils';

const navItems = [
  { path: '/', icon: Activity, label: 'Dashboard', exact: true },
  { path: '/dashboard-3d', icon: Brain, label: 'Central 3D', highlight: true },
  { path: '/divine', icon: Crown, label: 'Divine Laws', highlight: true },
  { path: '/temporal', icon: Clock, label: 'Temporal Agents' },
  { path: '/real-universe', icon: Sparkles, label: 'Real Universe' },
  { path: '/evolution', icon: Zap, label: 'Evolution' },
  { path: '/omnipotent', icon: Infinity, label: 'Omnipotent' },
  { path: '/universe3d', icon: Box, label: '3D Universe' },
  { path: '/agents', icon: Users, label: 'Agents' },
  { path: '/chat', icon: MessageSquare, label: 'Mother AI' },
  { path: '/intelligence', icon: Sparkles, label: 'Intelligence' },
  { path: '/governance', icon: Shield, label: 'Gouvernance' },
  { path: '/timeline', icon: Clock, label: 'Timeline' },
  { path: '/projects', icon: FolderKanban, label: 'Projets' },
  { path: '/societies', icon: Building2, label: 'Sociétés' },
  { path: '/logs', icon: ScrollText, label: 'Logs' },
  { path: '/settings', icon: Settings, label: 'Config' },
];

export function Sidebar({ isConnected }) {
  const location = useLocation();

  return (
    <aside className="w-64 h-screen bg-slate-950/80 border-r border-white/10 flex flex-col fixed left-0 top-0 z-40">
      {/* Logo */}
      <div className="h-16 flex items-center px-4 border-b border-white/10">
        <div className="flex items-center gap-3">
          <div className="relative">
            <Brain className="w-8 h-8 text-cyan-400" />
            <div className="absolute -top-1 -right-1 w-3 h-3 bg-cyan-400 rounded-full animate-pulse-glow" />
          </div>
          <div>
            <h1 className="text-lg font-rajdhani font-bold text-white tracking-wider">
              MOTHER AI
            </h1>
            <p className="text-[10px] font-mono text-cyan-400/70 uppercase tracking-widest">
              Cognitive Core v3
            </p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-4 px-3 overflow-y-auto">
        <ul className="space-y-1">
          {navItems.map(({ path, icon: Icon, label, exact }) => {
            const isActive = exact 
              ? location.pathname === path 
              : location.pathname.startsWith(path);
            
            return (
              <li key={path}>
                <NavLink
                  to={path}
                  className={cn(
                    "flex items-center gap-3 px-3 py-2.5 rounded-sm font-rajdhani font-medium tracking-wide transition-all",
                    isActive
                      ? "bg-cyan-500/10 text-cyan-400 border border-cyan-500/30"
                      : "text-slate-400 hover:text-white hover:bg-white/5 border border-transparent"
                  )}
                  data-testid={`nav-${label.toLowerCase().replace(' ', '-')}`}
                >
                  <Icon className="w-5 h-5" />
                  <span className="uppercase text-sm">{label}</span>
                </NavLink>
              </li>
            );
          })}
        </ul>
      </nav>

      {/* Connection Status */}
      <div className="p-4 border-t border-white/10">
        <div className="flex items-center gap-2">
          <div className={cn(
            "status-dot",
            isConnected ? "online" : "offline"
          )} />
          <span className="text-xs font-mono text-slate-400">
            {isConnected ? 'CONNECTED' : 'DISCONNECTED'}
          </span>
          <Zap className={cn(
            "w-3 h-3 ml-auto",
            isConnected ? "text-emerald-400" : "text-red-400"
          )} />
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;
