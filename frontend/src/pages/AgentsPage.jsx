import React, { useState, useEffect } from 'react';
import { useUniverse } from '../../context/UniverseContext';
import { agentsApi } from '../../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { ScrollArea } from '../../components/ui/scroll-area';
import { Badge } from '../../components/ui/badge';
import { Slider } from '../../components/ui/slider';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '../../components/ui/dialog';
import { 
  Users, 
  Search, 
  Plus, 
  Trash2, 
  Edit3,
  Zap,
  Layers,
  Activity
} from 'lucide-react';
import { toast } from 'sonner';
import { cn } from '../../lib/utils';

export default function AgentsPage() {
  const { agents } = useUniverse();
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [createDialogOpen, setCreateDialogOpen] = useState(false);
  const [editForm, setEditForm] = useState({
    energy: 1,
    aggressiveness: 0.5,
    cooperativeness: 0.5,
    intelligence: 0.5,
  });

  const filteredAgents = agents?.filter(agent => 
    agent.marker?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    agent.id?.toLowerCase().includes(searchTerm.toLowerCase())
  ) || [];

  const handleSelectAgent = (agent) => {
    setSelectedAgent(agent);
    setEditForm({
      energy: agent.energy || 1,
      aggressiveness: agent.aggressiveness || 0.5,
      cooperativeness: agent.cooperativeness || 0.5,
      intelligence: agent.intelligence || 0.5,
    });
  };

  const handleCreateAgent = async () => {
    try {
      await agentsApi.create({
        energy: editForm.energy,
        traits: {
          aggressiveness: editForm.aggressiveness,
          cooperativeness: editForm.cooperativeness,
          intelligence: editForm.intelligence,
        },
      });
      toast.success('Agent créé');
      setCreateDialogOpen(false);
    } catch (err) {
      toast.error('Erreur lors de la création');
    }
  };

  const handleUpdateAgent = async () => {
    if (!selectedAgent) return;
    try {
      await agentsApi.update(selectedAgent.id, {
        energy: editForm.energy,
        traits: {
          aggressiveness: editForm.aggressiveness,
          cooperativeness: editForm.cooperativeness,
          intelligence: editForm.intelligence,
        },
      });
      toast.success('Agent modifié');
      setEditDialogOpen(false);
    } catch (err) {
      toast.error('Erreur lors de la modification');
    }
  };

  const handleDeleteAgent = async (agentId) => {
    try {
      await agentsApi.delete(agentId);
      toast.success('Agent supprimé');
      if (selectedAgent?.id === agentId) {
        setSelectedAgent(null);
      }
    } catch (err) {
      toast.error('Erreur lors de la suppression');
    }
  };

  const getEnergyColor = (energy) => {
    if (energy > 2) return 'text-emerald-400';
    if (energy > 1) return 'text-amber-400';
    return 'text-red-400';
  };

  return (
    <div className="space-y-6" data-testid="agents-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">AGENTS</h1>
          <p className="text-sm text-slate-500 font-mono">
            {filteredAgents.length} agents • Gestion et monitoring
          </p>
        </div>
        
        <Dialog open={createDialogOpen} onOpenChange={setCreateDialogOpen}>
          <DialogTrigger asChild>
            <Button className="btn-cyber bg-cyan-500 hover:bg-cyan-600 text-black" data-testid="create-agent-btn">
              <Plus className="w-4 h-4 mr-2" />
              NOUVEL AGENT
            </Button>
          </DialogTrigger>
          <DialogContent className="glass border-cyan-500/20">
            <DialogHeader>
              <DialogTitle className="font-rajdhani text-cyan-400">Créer un Agent</DialogTitle>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div>
                <label className="text-xs font-mono text-slate-400">Energy</label>
                <Slider
                  value={[editForm.energy]}
                  onValueChange={([v]) => setEditForm(f => ({ ...f, energy: v }))}
                  min={0.1}
                  max={3}
                  step={0.1}
                  className="mt-2"
                />
                <span className="text-sm font-mono text-amber-400">{editForm.energy.toFixed(1)}</span>
              </div>
              <div>
                <label className="text-xs font-mono text-slate-400">Aggressiveness</label>
                <Slider
                  value={[editForm.aggressiveness]}
                  onValueChange={([v]) => setEditForm(f => ({ ...f, aggressiveness: v }))}
                  min={0}
                  max={1}
                  step={0.05}
                  className="mt-2"
                />
                <span className="text-sm font-mono text-red-400">{(editForm.aggressiveness * 100).toFixed(0)}%</span>
              </div>
              <div>
                <label className="text-xs font-mono text-slate-400">Cooperativeness</label>
                <Slider
                  value={[editForm.cooperativeness]}
                  onValueChange={([v]) => setEditForm(f => ({ ...f, cooperativeness: v }))}
                  min={0}
                  max={1}
                  step={0.05}
                  className="mt-2"
                />
                <span className="text-sm font-mono text-emerald-400">{(editForm.cooperativeness * 100).toFixed(0)}%</span>
              </div>
              <div>
                <label className="text-xs font-mono text-slate-400">Intelligence</label>
                <Slider
                  value={[editForm.intelligence]}
                  onValueChange={([v]) => setEditForm(f => ({ ...f, intelligence: v }))}
                  min={0}
                  max={1}
                  step={0.05}
                  className="mt-2"
                />
                <span className="text-sm font-mono text-blue-400">{(editForm.intelligence * 100).toFixed(0)}%</span>
              </div>
              <Button onClick={handleCreateAgent} className="w-full btn-cyber bg-cyan-500 text-black">
                Créer
              </Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
        <Input
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          placeholder="Rechercher par ID ou marker..."
          className="input-cyber pl-10"
          data-testid="agents-search"
        />
      </div>

      {/* Agents Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredAgents.map((agent) => (
          <Card
            key={agent.id}
            className={cn(
              "card-cyber cursor-pointer transition-all",
              selectedAgent?.id === agent.id && "border-cyan-500/50 glow-primary"
            )}
            onClick={() => handleSelectAgent(agent)}
            data-testid={`agent-card-${agent.id}`}
          >
            <CardContent className="p-4">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <p className="font-mono text-cyan-400 text-sm">{agent.marker}</p>
                  <p className="text-xs text-slate-500">{agent.id}</p>
                </div>
                <Badge 
                  variant="outline" 
                  className={cn(
                    "font-mono text-xs",
                    agent.is_alive !== false ? "border-emerald-500/50 text-emerald-400" : "border-red-500/50 text-red-400"
                  )}
                >
                  {agent.is_alive !== false ? 'ALIVE' : 'DEAD'}
                </Badge>
              </div>

              <div className="grid grid-cols-3 gap-2 text-center">
                <div>
                  <Zap className={cn("w-4 h-4 mx-auto mb-1", getEnergyColor(agent.energy))} />
                  <p className={cn("text-sm font-mono", getEnergyColor(agent.energy))}>
                    {(agent.energy || 0).toFixed(2)}
                  </p>
                  <p className="text-[10px] text-slate-500">ENERGY</p>
                </div>
                <div>
                  <Layers className="w-4 h-4 mx-auto mb-1 text-purple-400" />
                  <p className="text-sm font-mono text-purple-400">{agent.generation || 0}</p>
                  <p className="text-[10px] text-slate-500">GEN</p>
                </div>
                <div>
                  <Activity className="w-4 h-4 mx-auto mb-1 text-blue-400" />
                  <p className="text-sm font-mono text-blue-400">
                    {((agent.intelligence || 0.5) * 100).toFixed(0)}%
                  </p>
                  <p className="text-[10px] text-slate-500">INT</p>
                </div>
              </div>

              {/* Actions */}
              <div className="flex gap-2 mt-4">
                <Dialog open={editDialogOpen && selectedAgent?.id === agent.id} onOpenChange={setEditDialogOpen}>
                  <DialogTrigger asChild>
                    <Button
                      variant="outline"
                      size="sm"
                      className="flex-1 btn-cyber text-xs"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleSelectAgent(agent);
                      }}
                      data-testid={`edit-agent-${agent.id}`}
                    >
                      <Edit3 className="w-3 h-3 mr-1" />
                      EDIT
                    </Button>
                  </DialogTrigger>
                  <DialogContent className="glass border-cyan-500/20">
                    <DialogHeader>
                      <DialogTitle className="font-rajdhani text-cyan-400">
                        Modifier {agent.marker}
                      </DialogTitle>
                    </DialogHeader>
                    <div className="space-y-4 py-4">
                      <div>
                        <label className="text-xs font-mono text-slate-400">Energy</label>
                        <Slider
                          value={[editForm.energy]}
                          onValueChange={([v]) => setEditForm(f => ({ ...f, energy: v }))}
                          min={0.1}
                          max={3}
                          step={0.1}
                          className="mt-2"
                        />
                        <span className="text-sm font-mono text-amber-400">{editForm.energy.toFixed(1)}</span>
                      </div>
                      <div>
                        <label className="text-xs font-mono text-slate-400">Aggressiveness</label>
                        <Slider
                          value={[editForm.aggressiveness]}
                          onValueChange={([v]) => setEditForm(f => ({ ...f, aggressiveness: v }))}
                          min={0}
                          max={1}
                          step={0.05}
                          className="mt-2"
                        />
                      </div>
                      <div>
                        <label className="text-xs font-mono text-slate-400">Cooperativeness</label>
                        <Slider
                          value={[editForm.cooperativeness]}
                          onValueChange={([v]) => setEditForm(f => ({ ...f, cooperativeness: v }))}
                          min={0}
                          max={1}
                          step={0.05}
                          className="mt-2"
                        />
                      </div>
                      <div>
                        <label className="text-xs font-mono text-slate-400">Intelligence</label>
                        <Slider
                          value={[editForm.intelligence]}
                          onValueChange={([v]) => setEditForm(f => ({ ...f, intelligence: v }))}
                          min={0}
                          max={1}
                          step={0.05}
                          className="mt-2"
                        />
                      </div>
                      <Button onClick={handleUpdateAgent} className="w-full btn-cyber bg-cyan-500 text-black">
                        Sauvegarder
                      </Button>
                    </div>
                  </DialogContent>
                </Dialog>
                
                <Button
                  variant="outline"
                  size="sm"
                  className="btn-cyber text-xs text-red-400 border-red-500/30 hover:border-red-500/50"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDeleteAgent(agent.id);
                  }}
                  data-testid={`delete-agent-${agent.id}`}
                >
                  <Trash2 className="w-3 h-3" />
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Empty state */}
      {filteredAgents.length === 0 && (
        <Card className="card-cyber">
          <CardContent className="p-12 text-center">
            <Users className="w-12 h-12 text-slate-600 mx-auto mb-4" />
            <p className="text-slate-500 font-mono">
              {searchTerm ? 'Aucun agent trouvé' : 'Aucun agent dans l\'univers'}
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
