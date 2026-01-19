import React, { useState, useEffect } from 'react';
import { eventsApi } from '../../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { ScrollArea } from '../../components/ui/scroll-area';
import { Badge } from '../../components/ui/badge';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../../components/ui/select';
import { ScrollText, Trash2, RefreshCw, Filter } from 'lucide-react';
import { toast } from 'sonner';
import { cn } from '../../lib/utils';

const EVENT_TYPES = [
  { value: 'all', label: 'Tous' },
  { value: 'agent_born', label: 'Naissances' },
  { value: 'agent_died', label: 'Décès' },
  { value: 'agent_modified', label: 'Modifications' },
  { value: 'universe_started', label: 'Démarrage' },
  { value: 'universe_stopped', label: 'Arrêt' },
  { value: 'universe_reset', label: 'Reset' },
  { value: 'project_created', label: 'Projets' },
  { value: 'society_created', label: 'Sociétés' },
];

export default function LogsPage() {
  const [events, setEvents] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    loadEvents();
  }, [filter]);

  const loadEvents = async () => {
    setIsLoading(true);
    try {
      const eventType = filter === 'all' ? null : filter;
      const response = await eventsApi.list(eventType, 200);
      setEvents(response.data.events || []);
    } catch (err) {
      toast.error('Erreur lors du chargement des logs');
    } finally {
      setIsLoading(false);
    }
  };

  const handleClear = async () => {
    try {
      await eventsApi.clear();
      setEvents([]);
      toast.success('Logs effacés');
    } catch (err) {
      toast.error('Erreur lors de la suppression');
    }
  };

  const getEventColor = (eventType) => {
    switch (eventType) {
      case 'agent_born': return 'text-emerald-400 border-emerald-500/50';
      case 'agent_died': return 'text-red-400 border-red-500/50';
      case 'agent_modified': return 'text-amber-400 border-amber-500/50';
      case 'universe_started': return 'text-cyan-400 border-cyan-500/50';
      case 'universe_stopped': return 'text-orange-400 border-orange-500/50';
      case 'universe_reset': return 'text-purple-400 border-purple-500/50';
      case 'project_created': return 'text-blue-400 border-blue-500/50';
      case 'society_created': return 'text-pink-400 border-pink-500/50';
      default: return 'text-slate-400 border-slate-500/50';
    }
  };

  const getEventIcon = (eventType) => {
    switch (eventType) {
      case 'agent_born': return '🐣';
      case 'agent_died': return '💀';
      case 'agent_modified': return '✏️';
      case 'universe_started': return '▶️';
      case 'universe_stopped': return '⏸️';
      case 'universe_reset': return '🔄';
      case 'project_created': return '📁';
      case 'society_created': return '🏛️';
      default: return '📋';
    }
  };

  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('fr-FR', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    });
  };

  return (
    <div className="space-y-6" data-testid="logs-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">LOGS</h1>
          <p className="text-sm text-slate-500 font-mono">
            {events.length} événements • Historique système
          </p>
        </div>
        
        <div className="flex items-center gap-2">
          <Select value={filter} onValueChange={setFilter}>
            <SelectTrigger className="w-40 input-cyber">
              <Filter className="w-4 h-4 mr-2" />
              <SelectValue />
            </SelectTrigger>
            <SelectContent className="glass border-white/10">
              {EVENT_TYPES.map((type) => (
                <SelectItem key={type.value} value={type.value}>
                  {type.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          
          <Button
            variant="outline"
            size="sm"
            onClick={loadEvents}
            className="btn-cyber"
            data-testid="refresh-logs-btn"
          >
            <RefreshCw className={cn("w-4 h-4", isLoading && "animate-spin")} />
          </Button>
          
          <Button
            variant="outline"
            size="sm"
            onClick={handleClear}
            className="btn-cyber text-red-400 border-red-500/30 hover:border-red-500/50"
            data-testid="clear-logs-btn"
          >
            <Trash2 className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* Logs List */}
      <Card className="card-cyber">
        <CardHeader className="border-b border-white/5 pb-3">
          <CardTitle className="text-sm font-rajdhani text-slate-300 uppercase tracking-wider flex items-center gap-2">
            <ScrollText className="w-4 h-4" />
            Event Stream
          </CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <ScrollArea className="h-[600px]">
            {events.length === 0 ? (
              <div className="p-12 text-center">
                <ScrollText className="w-12 h-12 text-slate-600 mx-auto mb-4" />
                <p className="text-slate-500 font-mono">Aucun événement</p>
              </div>
            ) : (
              <div className="divide-y divide-white/5">
                {events.map((event, idx) => (
                  <div
                    key={event.id || idx}
                    className="p-4 hover:bg-white/5 transition-colors"
                    data-testid={`event-${event.id}`}
                  >
                    <div className="flex items-start gap-3">
                      <span className="text-lg">{getEventIcon(event.event_type)}</span>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <Badge 
                            variant="outline" 
                            className={cn("font-mono text-xs", getEventColor(event.event_type))}
                          >
                            {event.event_type?.replace('_', ' ').toUpperCase()}
                          </Badge>
                          <span className="text-xs text-slate-500 font-mono">
                            Tick {event.tick || 0}
                          </span>
                        </div>
                        
                        {event.data && Object.keys(event.data).length > 0 && (
                          <pre className="text-xs font-mono text-slate-400 bg-slate-900/50 p-2 rounded-sm overflow-x-auto mt-2">
                            {JSON.stringify(event.data, null, 2)}
                          </pre>
                        )}
                      </div>
                      <span className="text-xs text-slate-600 font-mono whitespace-nowrap">
                        {formatTimestamp(event.timestamp)}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </ScrollArea>
        </CardContent>
      </Card>
    </div>
  );
}
