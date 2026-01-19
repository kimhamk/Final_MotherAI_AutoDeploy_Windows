import React, { useState, useEffect } from 'react';
import { projectsApi } from '../../services/api';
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
import { FolderKanban, Plus, Trash2, Calendar } from 'lucide-react';
import { toast } from 'sonner';

export default function ProjectsPage() {
  const [projects, setProjects] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [createDialogOpen, setCreateDialogOpen] = useState(false);
  const [newProject, setNewProject] = useState({
    name: '',
    description: '',
    owner: 'system',
  });

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const response = await projectsApi.list();
      setProjects(response.data.projects || []);
    } catch (err) {
      toast.error('Erreur lors du chargement des projets');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreate = async () => {
    if (!newProject.name.trim()) {
      toast.error('Le nom est requis');
      return;
    }
    try {
      await projectsApi.create(newProject);
      toast.success('Projet créé');
      setCreateDialogOpen(false);
      setNewProject({ name: '', description: '', owner: 'system' });
      loadProjects();
    } catch (err) {
      toast.error('Erreur lors de la création');
    }
  };

  const handleDelete = async (projectId) => {
    try {
      await projectsApi.delete(projectId);
      toast.success('Projet supprimé');
      loadProjects();
    } catch (err) {
      toast.error('Erreur lors de la suppression');
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'border-emerald-500/50 text-emerald-400';
      case 'paused': return 'border-amber-500/50 text-amber-400';
      case 'completed': return 'border-blue-500/50 text-blue-400';
      default: return 'border-slate-500/50 text-slate-400';
    }
  };

  return (
    <div className="space-y-6" data-testid="projects-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">PROJETS</h1>
          <p className="text-sm text-slate-500 font-mono">
            {projects.length} projets • Organisation système
          </p>
        </div>
        
        <Dialog open={createDialogOpen} onOpenChange={setCreateDialogOpen}>
          <DialogTrigger asChild>
            <Button className="btn-cyber bg-cyan-500 hover:bg-cyan-600 text-black" data-testid="create-project-btn">
              <Plus className="w-4 h-4 mr-2" />
              NOUVEAU PROJET
            </Button>
          </DialogTrigger>
          <DialogContent className="glass border-cyan-500/20">
            <DialogHeader>
              <DialogTitle className="font-rajdhani text-cyan-400">Créer un Projet</DialogTitle>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div>
                <label className="text-xs font-mono text-slate-400">Nom</label>
                <Input
                  value={newProject.name}
                  onChange={(e) => setNewProject(p => ({ ...p, name: e.target.value }))}
                  placeholder="Nom du projet"
                  className="input-cyber mt-1"
                />
              </div>
              <div>
                <label className="text-xs font-mono text-slate-400">Description</label>
                <Textarea
                  value={newProject.description}
                  onChange={(e) => setNewProject(p => ({ ...p, description: e.target.value }))}
                  placeholder="Description du projet"
                  className="input-cyber mt-1"
                  rows={3}
                />
              </div>
              <div>
                <label className="text-xs font-mono text-slate-400">Owner</label>
                <Input
                  value={newProject.owner}
                  onChange={(e) => setNewProject(p => ({ ...p, owner: e.target.value }))}
                  placeholder="Propriétaire"
                  className="input-cyber mt-1"
                />
              </div>
              <Button onClick={handleCreate} className="w-full btn-cyber bg-cyan-500 text-black">
                Créer
              </Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      {/* Projects Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {projects.map((project) => (
          <Card key={project.id} className="card-cyber" data-testid={`project-card-${project.id}`}>
            <CardHeader className="pb-2">
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-2">
                  <FolderKanban className="w-5 h-5 text-cyan-400" />
                  <CardTitle className="text-base font-rajdhani text-white">
                    {project.name}
                  </CardTitle>
                </div>
                <Badge 
                  variant="outline" 
                  className={`font-mono text-xs ${getStatusColor(project.status)}`}
                >
                  {project.status?.toUpperCase() || 'ACTIVE'}
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-slate-400 mb-4 line-clamp-2">
                {project.description || 'Aucune description'}
              </p>
              <div className="flex items-center justify-between text-xs font-mono text-slate-500">
                <div className="flex items-center gap-1">
                  <Calendar className="w-3 h-3" />
                  {new Date(project.created_at).toLocaleDateString()}
                </div>
                <span>{project.owner}</span>
              </div>
              <div className="flex gap-2 mt-4">
                <Button
                  variant="outline"
                  size="sm"
                  className="flex-1 btn-cyber text-xs text-red-400 border-red-500/30 hover:border-red-500/50"
                  onClick={() => handleDelete(project.id)}
                  data-testid={`delete-project-${project.id}`}
                >
                  <Trash2 className="w-3 h-3 mr-1" />
                  DELETE
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Empty state */}
      {!isLoading && projects.length === 0 && (
        <Card className="card-cyber">
          <CardContent className="p-12 text-center">
            <FolderKanban className="w-12 h-12 text-slate-600 mx-auto mb-4" />
            <p className="text-slate-500 font-mono">Aucun projet créé</p>
            <p className="text-xs text-slate-600 mt-1">
              Créez un projet pour organiser votre système
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
