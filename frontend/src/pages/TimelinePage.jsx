import React, { useState, useEffect, useCallback, useRef } from 'react';
import { replayApi, memoryApi } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Slider } from '../components/ui/slider';
import { Badge } from '../components/ui/badge';
import { ScrollArea } from '../components/ui/scroll-area';
import { 
  Play, Pause, SkipBack, SkipForward, 
  Rewind, FastForward, Clock, Camera,
  ChevronLeft, ChevronRight
} from 'lucide-react';
import { toast } from 'sonner';
import { cn } from '../lib/utils';

export default function TimelinePage() {
  const [range, setRange] = useState({ min_tick: 0, max_tick: 0, current_tick: 0 });
  const [currentTick, setCurrentTick] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [playbackSpeed, setPlaybackSpeed] = useState(1);
  const [frameData, setFrameData] = useState(null);
  const [snapshots, setSnapshots] = useState([]);
  const [epochs, setEpochs] = useState([]);
  const [timeline, setTimeline] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const playIntervalRef = useRef(null);

  useEffect(() => {
    loadInitialData();
    return () => {
      if (playIntervalRef.current) clearInterval(playIntervalRef.current);
    };
  }, []);

  const loadInitialData = async () => {
    try {
      const [rangeRes, snapshotsRes, epochsRes] = await Promise.all([
        replayApi.getRange(),
        memoryApi.listSnapshots(50),
        memoryApi.getEpochs(10),
      ]);
      setRange(rangeRes.data);
      setCurrentTick(rangeRes.data.max_tick);
      setSnapshots(snapshotsRes.data || []);
      setEpochs(epochsRes.data || []);
    } catch (err) {
      toast.error('Erreur de chargement');
    }
  };

  const loadFrame = useCallback(async (tick) => {
    setIsLoading(true);
    try {
      const [frameRes, timelineRes] = await Promise.all([
        replayApi.getFrame(tick),
        memoryApi.getTimeline({ startTick: Math.max(0, tick - 50), endTick: tick, limit: 50 }),
      ]);
      setFrameData(frameRes.data);
      setTimeline(timelineRes.data || []);
    } catch (err) {
      console.error('Frame load error:', err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    if (currentTick > 0) {
      loadFrame(currentTick);
    }
  }, [currentTick, loadFrame]);

  const handlePlay = () => {
    if (isPlaying) {
      clearInterval(playIntervalRef.current);
      setIsPlaying(false);
    } else {
      setIsPlaying(true);
      playIntervalRef.current = setInterval(() => {
        setCurrentTick(prev => {
          if (prev >= range.max_tick) {
            clearInterval(playIntervalRef.current);
            setIsPlaying(false);
            return prev;
          }
          return prev + 1;
        });
      }, 1000 / playbackSpeed);
    }
  };

  const handleSliderChange = ([value]) => {
    setCurrentTick(value);
    if (isPlaying) {
      clearInterval(playIntervalRef.current);
      setIsPlaying(false);
    }
  };

  const jumpToSnapshot = (tick) => {
    setCurrentTick(tick);
  };

  const handleCreateSnapshot = async () => {
    try {
      await memoryApi.createSnapshot(`Manual_T${currentTick}`, 'User created snapshot');
      toast.success('Snapshot créé');
      const res = await memoryApi.listSnapshots(50);
      setSnapshots(res.data || []);
    } catch (err) {
      toast.error('Erreur création snapshot');
    }
  };

  const getEventIcon = (type) => {
    const icons = {
      agent_born: '🐣',
      agent_died: '💀',
      universe_started: '▶️',
      universe_stopped: '⏸️',
      universe_reset: '🔄',
      epoch_started: '🎯',
    };
    return icons[type] || '📋';
  };

  return (
    <div className="space-y-6" data-testid="timeline-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">TIMELINE & REPLAY</h1>
          <p className="text-sm text-slate-500 font-mono">
            Mémoire temporelle • Tick {range.min_tick} → {range.max_tick}
          </p>
        </div>
        <Button
          onClick={handleCreateSnapshot}
          className="btn-cyber bg-cyan-500 text-black"
          data-testid="create-snapshot-btn"
        >
          <Camera className="w-4 h-4 mr-2" />
          SNAPSHOT
        </Button>
      </div>

      {/* Playback Controls */}
      <Card className="card-cyber">
        <CardContent className="p-4">
          <div className="space-y-4">
            {/* Timeline Slider */}
            <div className="flex items-center gap-4">
              <span className="font-mono text-xs text-slate-500 w-16">
                T:{range.min_tick}
              </span>
              <Slider
                value={[currentTick]}
                onValueChange={handleSliderChange}
                min={range.min_tick}
                max={range.max_tick}
                step={1}
                className="flex-1"
              />
              <span className="font-mono text-xs text-slate-500 w-16 text-right">
                T:{range.max_tick}
              </span>
            </div>

            {/* Controls */}
            <div className="flex items-center justify-center gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setCurrentTick(range.min_tick)}
                className="btn-cyber"
              >
                <SkipBack className="w-4 h-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setCurrentTick(Math.max(range.min_tick, currentTick - 10))}
                className="btn-cyber"
              >
                <Rewind className="w-4 h-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setCurrentTick(Math.max(range.min_tick, currentTick - 1))}
                className="btn-cyber"
              >
                <ChevronLeft className="w-4 h-4" />
              </Button>
              
              <Button
                onClick={handlePlay}
                className={cn(
                  "btn-cyber px-6",
                  isPlaying ? "bg-amber-500 text-black" : "bg-cyan-500 text-black"
                )}
                data-testid="play-btn"
              >
                {isPlaying ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5" />}
              </Button>
              
              <Button
                variant="outline"
                size="sm"
                onClick={() => setCurrentTick(Math.min(range.max_tick, currentTick + 1))}
                className="btn-cyber"
              >
                <ChevronRight className="w-4 h-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setCurrentTick(Math.min(range.max_tick, currentTick + 10))}
                className="btn-cyber"
              >
                <FastForward className="w-4 h-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setCurrentTick(range.max_tick)}
                className="btn-cyber"
              >
                <SkipForward className="w-4 h-4" />
              </Button>
            </div>

            {/* Speed & Current Tick */}
            <div className="flex items-center justify-between text-sm">
              <div className="flex items-center gap-2">
                <span className="text-slate-500">Vitesse:</span>
                {[0.5, 1, 2, 4].map(speed => (
                  <Button
                    key={speed}
                    variant="outline"
                    size="sm"
                    onClick={() => setPlaybackSpeed(speed)}
                    className={cn(
                      "btn-cyber text-xs px-2",
                      playbackSpeed === speed && "bg-cyan-500/20 border-cyan-500/50"
                    )}
                  >
                    {speed}x
                  </Button>
                ))}
              </div>
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-cyan-400" />
                <span className="font-mono text-cyan-400 text-lg">
                  TICK {currentTick}
                </span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Frame Data */}
        <div className="lg:col-span-2 space-y-4">
          {/* Metrics at Frame */}
          {frameData && (
            <Card className="card-cyber">
              <CardHeader className="border-b border-white/5 pb-3">
                <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase">
                  État à Tick {frameData.snapshot_tick}
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4">
                <div className="grid grid-cols-4 gap-4">
                  <div className="text-center">
                    <p className="text-2xl font-bold text-emerald-400">
                      {frameData.metrics?.alive_agents || 0}
                    </p>
                    <p className="text-xs text-slate-500">Agents</p>
                  </div>
                  <div className="text-center">
                    <p className="text-2xl font-bold text-amber-400">
                      {(frameData.metrics?.avg_energy || 0).toFixed(2)}
                    </p>
                    <p className="text-xs text-slate-500">Énergie Moy.</p>
                  </div>
                  <div className="text-center">
                    <p className="text-2xl font-bold text-purple-400">
                      {frameData.metrics?.max_generation || 0}
                    </p>
                    <p className="text-xs text-slate-500">Gen Max</p>
                  </div>
                  <div className="text-center">
                    <p className="text-2xl font-bold text-blue-400">
                      {frameData.metrics?.total_births || 0}
                    </p>
                    <p className="text-xs text-slate-500">Naissances</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Timeline Events */}
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-slate-300 uppercase">
                Événements Récents
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="h-[300px]">
                {timeline.length === 0 ? (
                  <div className="p-8 text-center text-slate-500 font-mono">
                    Aucun événement
                  </div>
                ) : (
                  <div className="divide-y divide-white/5">
                    {timeline.map((event, idx) => (
                      <div key={event.id || idx} className="p-3 hover:bg-white/5">
                        <div className="flex items-center gap-3">
                          <span className="text-lg">{getEventIcon(event.event_type)}</span>
                          <div className="flex-1">
                            <div className="flex items-center gap-2">
                              <Badge variant="outline" className="text-xs">
                                T:{event.tick}
                              </Badge>
                              <span className="text-sm text-slate-300">
                                {event.event_type?.replace(/_/g, ' ')}
                              </span>
                            </div>
                          </div>
                          {event.importance >= 7 && (
                            <Badge className="bg-red-500/20 text-red-400 text-xs">
                              Important
                            </Badge>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </div>

        {/* Snapshots & Epochs */}
        <div className="space-y-4">
          {/* Epochs */}
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase">
                Époques
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="h-[150px]">
                {epochs.map((epoch, idx) => (
                  <div
                    key={epoch.id || idx}
                    className="p-3 border-b border-white/5 hover:bg-white/5 cursor-pointer"
                    onClick={() => jumpToSnapshot(epoch.start_tick)}
                  >
                    <p className="font-mono text-sm text-cyan-400">{epoch.name}</p>
                    <p className="text-xs text-slate-500">
                      T:{epoch.start_tick} → {epoch.end_tick || 'En cours'}
                    </p>
                  </div>
                ))}
              </ScrollArea>
            </CardContent>
          </Card>

          {/* Snapshots */}
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-slate-300 uppercase">
                Snapshots ({snapshots.length})
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="h-[250px]">
                {snapshots.map((snap, idx) => (
                  <div
                    key={snap.id || idx}
                    className={cn(
                      "p-3 border-b border-white/5 hover:bg-white/5 cursor-pointer",
                      snap.tick === currentTick && "bg-cyan-500/10 border-l-2 border-l-cyan-500"
                    )}
                    onClick={() => jumpToSnapshot(snap.tick)}
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-mono text-sm">T:{snap.tick}</p>
                        <p className="text-xs text-slate-500">
                          {snap.label || snap.snapshot_type}
                        </p>
                      </div>
                      <Badge variant="outline" className="text-xs">
                        {snap.metrics?.alive_agents || 0} agents
                      </Badge>
                    </div>
                  </div>
                ))}
              </ScrollArea>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
