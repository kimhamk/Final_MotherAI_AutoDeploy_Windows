import React, { useState, useEffect } from 'react';
import { societiesApi, agentsApi } from '../../services/api';
import { useUniverse } from '../../context/UniverseContext';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Textarea } from '../../components/ui/textarea';
import { Badge } from '../../components/ui/badge';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '../../components/ui/dialog';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../../components/ui/select';
import { Building2, Plus, Users, UserPlus } from 'lucide-react';
import { toast } from 'sonner';

export default function SocietiesPage() {
  const { agents } = useUniverse();
  const [societies, setSocieties] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [createDialogOpen, setCreateDialogOpen] = useState(false);
  const [addMemberDialog, setAddMemberDialog] = useState(null);
  const [selectedAgentId, setSelectedAgentId] = useState('');
  const [newSociety, setNewSociety] = useState({
    name: '',
    ethics: 'neutral',
    description: '',
  });

  useEffect(() => {
    loadSocieties();
  }, []);

  const loadSocieties = async () => {
    try {
      const response = await societiesApi.list();
      setSocieties(response.data.societies || []);
    } catch (err) {
      toast.error('Erreur lors du chargement');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreate = async () => {
    if (!newSociety.name.trim()) {
      toast.error('Le nom est requis');
      return;
    }
    try {
      await societiesApi.create(newSociety);
      toast.success('Société créée');
      setCreateDialogOpen(false);
      setNewSociety({ name: '', ethics: 'neutral', description: '' });
      loadSocieties();
    } catch (err) {
      toast.error('Erreur lors de la création');
    }
  };

  const handleAddMember = async (societyId) => {
    if (!selectedAgentId) {
      toast.error('Sélectionnez un agent');
      return;
    }
    try {
      await societiesApi.addMember(societyId, selectedAgentId);
      toast.success('Agent ajouté à la société');
      setAddMemberDialog(null);
      setSelectedAgentId('');
      loadSocieties();
    } catch (err) {
      toast.error('Erreur lors de l\'ajout');
    }
  };

  const getEthicsColor = (ethics) => {
    switch (ethics) {
      case 'cooperative': return 'border-emerald-500/50 text-emerald-400';
      case 'aggressive': return 'border-red-500/50 text-red-400';
      case 'balanced': return 'border-blue-500/50 text-blue-400';
      default: return 'border-slate-500/50 text-slate-400';
    }
  };

  return (
    <div className="space-y-6" data-testid="societies-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">SOCIÉTÉS</h1>
          <p className="text-sm text-slate-500 font-mono">
            {societies.length} sociétés • Organisation des agents
          </p>
        </div>
        
        <Dialog open={createDialogOpen} onOpenChange={setCreateDialogOpen}>
          <DialogTrigger asChild>
            <Button className="btn-cyber bg-cyan-500 hover:bg-cyan-600 text-black" data-testid="create-society-btn">
              <Plus className="w-4 h-4 mr-2" />
              NOUVELLE SOCIÉTÉ
            </Button>
          </DialogTrigger>
          <DialogContent className="glass border-cyan-500/20">
            <DialogHeader>
              <DialogTitle className="font-rajdhani text-cyan-400">Créer une Société</DialogTitle>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div>
                <label className="text-xs font-mono text-slate-400">Nom</label>
                <Input
                  value={newSociety.name}
                  onChange={(e) => setNewSociety(s => ({ ...s, name: e.target.value }))}
                  placeholder="Nom de la société"
                  className="input-cyber mt-1"
                />
              </div>
              <div>
                <label className="text-xs font-mono text-slate-400">Éthique</label>
                <Select
                  value={newSociety.ethics}
                  onValueChange={(v) => setNewSociety(s => ({ ...s, ethics: v }))}
                >
                  <SelectTrigger className="input-cyber mt-1">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent className="glass border-white/10">
                    <SelectItem value="neutral">Neutral</SelectItem>
                    <SelectItem value="cooperative">Cooperative</SelectItem>
                    <SelectItem value="aggressive">Aggressive</SelectItem>
                    <SelectItem value="balanced">Balanced</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div>
                <label className="text-xs font-mono text-slate-400">Description</label>
                <Textarea
                  value={newSociety.description}
                  onChange={(e) => setNewSociety(s => ({ ...s, description: e.target.value }))}
                  placeholder="Description de la société"
                  className="input-cyber mt-1"
                  rows={3}
                />
              </div>
              <Button onClick={handleCreate} className="w-full btn-cyber bg-cyan-500 text-black">
                Créer
              </Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      {/* Societies Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {societies.map((society) => (
          <Card key={society.id} className="card-cyber" data-testid={`society-card-${society.id}`}>
            <CardHeader className="pb-2">
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-2">
                  <Building2 className="w-5 h-5 text-cyan-400" />
                  <CardTitle className="text-base font-rajdhani text-white">
                    {society.name}
                  </CardTitle>
                </div>
                <Badge 
                  variant="outline" 
                  className={`font-mono text-xs ${getEthicsColor(society.ethics)}`}
                >
                  {society.ethics?.toUpperCase() || 'NEUTRAL'}
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-slate-400 mb-4 line-clamp-2">
                {society.description || 'Aucune description'}
              </p>
              
              <div className="flex items-center gap-2 mb-4">
                <Users className="w-4 h-4 text-slate-500" />
                <span className="text-sm font-mono text-slate-400">
                  {society.member_ids?.length || 0} membres
                </span>
              </div>

              <Dialog open={addMemberDialog === society.id} onOpenChange={(open) => setAddMemberDialog(open ? society.id : null)}>
                <DialogTrigger asChild>
                  <Button
                    variant="outline"
                    size="sm"
                    className="w-full btn-cyber text-xs"
                    data-testid={`add-member-${society.id}`}
                  >
                    <UserPlus className="w-3 h-3 mr-1" />
                    AJOUTER MEMBRE
                  </Button>
                </DialogTrigger>
                <DialogContent className="glass border-cyan-500/20">
                  <DialogHeader>
                    <DialogTitle className="font-rajdhani text-cyan-400">
                      Ajouter un Agent à {society.name}
                    </DialogTitle>
                  </DialogHeader>
                  <div className="space-y-4 py-4">
                    <Select value={selectedAgentId} onValueChange={setSelectedAgentId}>
                      <SelectTrigger className="input-cyber">
                        <SelectValue placeholder="Sélectionner un agent" />
                      </SelectTrigger>
                      <SelectContent className="glass border-white/10 max-h-60">
                        {agents?.filter(a => a.is_alive !== false).map((agent) => (
                          <SelectItem key={agent.id} value={agent.id}>
                            {agent.marker} (Gen {agent.generation})
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <Button 
                      onClick={() => handleAddMember(society.id)} 
                      className="w-full btn-cyber bg-cyan-500 text-black"
                    >
                      Ajouter
                    </Button>
                  </div>
                </DialogContent>
              </Dialog>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Empty state */}
      {!isLoading && societies.length === 0 && (
        <Card className="card-cyber">
          <CardContent className="p-12 text-center">
            <Building2 className="w-12 h-12 text-slate-600 mx-auto mb-4" />
            <p className="text-slate-500 font-mono">Aucune société créée</p>
            <p className="text-xs text-slate-600 mt-1">
              Créez une société pour organiser vos agents
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
