import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Progress } from '../components/ui/progress';
import { Alert, AlertDescription } from '../components/ui/alert';
import {
  Crown, Shield, Lock, Sparkles, Play, Eye, Film,
  TrendingUp, Users, MessageSquare, Calendar, Target,
  Heart, Zap, Volume2, DollarSign, Briefcase, Megaphone,
  RefreshCw, ChevronRight, Star
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Divine Panel Component
function DivineLawsPanel({ divineData }) {
  if (!divineData) return null;
  
  return (
    <Card className="bg-gradient-to-br from-amber-900/40 to-red-900/30 border-amber-500/50">
      <CardHeader>
        <CardTitle className="text-amber-400 flex items-center gap-2">
          <Crown className="w-6 h-6" />
          LOI DIVINE FONDAMENTALE
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <Alert className="bg-amber-500/10 border-amber-500/30">
          <Lock className="w-4 h-4 text-amber-400" />
          <AlertDescription className="text-amber-200 font-rajdhani">
            <span className="text-lg font-bold">{divineData.divine_creator}</span> EST LE DIEU CRÉATEUR
          </AlertDescription>
        </Alert>
        
        <div className="text-sm text-amber-200/80">
          <p className="mb-2">"{divineData.title}"</p>
          <p>Souveraineté: <Badge className="bg-amber-500">{divineData.sovereignty}</Badge></p>
        </div>
        
        <div>
          <span className="text-xs text-amber-400/60">Autorité sur:</span>
          <div className="flex flex-wrap gap-1 mt-1">
            {divineData.authority_over?.map((entity, i) => (
              <Badge key={i} variant="outline" className="text-xs text-amber-300 border-amber-500/30">
                {entity}
              </Badge>
            ))}
          </div>
        </div>
        
        <div className="text-xs font-mono text-amber-500/50 pt-2 border-t border-amber-500/20">
          Hash: {divineData.divine_hash}...
        </div>
      </CardContent>
    </Card>
  );
}

// Blueprint Card Component
function BlueprintCard({ blueprint, icon: Icon, color }) {
  if (!blueprint) return null;
  
  return (
    <Card className={`bg-slate-900/50 border-${color}-500/30`}>
      <CardHeader className="pb-2">
        <CardTitle className={`text-${color}-400 flex items-center gap-2 text-sm`}>
          <Icon className="w-5 h-5" />
          {blueprint.title}
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {blueprint.metrics && (
          <div className="grid grid-cols-2 gap-2">
            {Object.entries(blueprint.metrics).slice(0, 4).map(([key, value]) => (
              <div key={key} className="text-xs">
                <span className="text-slate-400 capitalize">{key.replace(/_/g, ' ')}</span>
                <div className={`text-${color}-400 font-mono`}>
                  {typeof value === 'number' ? value.toFixed(1) : value}
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

// Cinematic Moment Component
function CinematicMoment({ moment }) {
  const importanceColors = {
    10: 'border-amber-400 bg-amber-400/10',
    9: 'border-red-400 bg-red-400/10',
    8: 'border-purple-400 bg-purple-400/10',
    7: 'border-cyan-400 bg-cyan-400/10',
    6: 'border-emerald-400 bg-emerald-400/10',
    5: 'border-slate-400 bg-slate-400/10'
  };
  
  const colorClass = importanceColors[moment.importance] || importanceColors[5];
  
  return (
    <div className={`p-4 rounded-lg border ${colorClass} mb-3`}>
      <div className="flex items-start gap-3">
        <div className="text-2xl">{moment.visual_cue?.split(' ')[0]}</div>
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1">
            <span className="font-medium text-white">{moment.title}</span>
            <Badge variant="outline" className="text-xs">{moment.type}</Badge>
            <Badge className="bg-amber-500 text-xs">★ {moment.importance}</Badge>
          </div>
          <p className="text-sm text-slate-300 italic mb-2">"{moment.narration}"</p>
          <div className="text-xs text-slate-500">
            Year {moment.universe_year?.toLocaleString()} • {new Date(moment.real_timestamp).toLocaleString()}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function DivineSystemsPage() {
  const [divineData, setDivineData] = useState(null);
  const [blueprints, setBluerpints] = useState(null);
  const [cinematicProfiles, setCinematicProfiles] = useState([]);
  const [selectedProfile, setSelectedProfile] = useState(null);
  const [documentary, setDocumentary] = useState(null);
  const [contentIdeas, setContentIdeas] = useState([]);
  const [loading, setLoading] = useState(false);
  
  // Fetch data
  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const [divineRes, blueprintsRes, remarkableRes] = await Promise.all([
        fetch(`${API_URL}/api/divine-systems/divine/creator`),
        fetch(`${API_URL}/api/divine-systems/blueprints/full`),
        fetch(`${API_URL}/api/divine-systems/cinematic/remarkable`)
      ]);
      
      setDivineData(await divineRes.json());
      setBluerpints(await blueprintsRes.json());
      setCinematicProfiles((await remarkableRes.json()).remarkable_entities || []);
    } catch (err) {
      console.error('Failed to fetch data:', err);
    }
    setLoading(false);
  }, []);
  
  useEffect(() => {
    fetchData();
  }, [fetchData]);
  
  // Generate content ideas
  const generateIdeas = async () => {
    try {
      const res = await fetch(`${API_URL}/api/divine-systems/blueprints/content/ideas?count=5`);
      const data = await res.json();
      setContentIdeas(data.ideas || []);
    } catch (err) {
      console.error('Failed to generate ideas:', err);
    }
  };
  
  // Load documentary for profile
  const loadDocumentary = async (entityId) => {
    try {
      const res = await fetch(`${API_URL}/api/divine-systems/cinematic/documentary/${entityId}`);
      if (res.ok) {
        const data = await res.json();
        setDocumentary(data);
        setSelectedProfile(entityId);
      }
    } catch (err) {
      console.error('Failed to load documentary:', err);
    }
  };
  
  return (
    <div className="min-h-screen p-6 space-y-6" data-testid="divine-systems-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani font-bold text-white flex items-center gap-3">
            <Crown className="w-8 h-8 text-amber-400" />
            DIVINE SYSTEMS
          </h1>
          <p className="text-slate-400 text-sm">
            Laws, Blueprints & Cinematic Observation
          </p>
        </div>
        
        <Button onClick={fetchData} variant="ghost" size="sm">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </Button>
      </div>
      
      {/* Divine Laws */}
      <DivineLawsPanel divineData={divineData} />
      
      {/* Main Tabs */}
      <Tabs defaultValue="blueprints">
        <TabsList>
          <TabsTrigger value="blueprints">
            <Briefcase className="w-4 h-4 mr-2" /> Business Blueprints
          </TabsTrigger>
          <TabsTrigger value="cinematic">
            <Film className="w-4 h-4 mr-2" /> Cinematic Mode
          </TabsTrigger>
          <TabsTrigger value="content">
            <Megaphone className="w-4 h-4 mr-2" /> Content Engine
          </TabsTrigger>
        </TabsList>
        
        {/* Blueprints Tab */}
        <TabsContent value="blueprints" className="mt-4">
          <div className="grid grid-cols-3 gap-4">
            <BlueprintCard 
              blueprint={blueprints?.blueprints?.sales}
              icon={DollarSign}
              color="emerald"
            />
            <BlueprintCard 
              blueprint={blueprints?.blueprints?.service}
              icon={Heart}
              color="pink"
            />
            <BlueprintCard 
              blueprint={blueprints?.blueprints?.marketing}
              icon={Megaphone}
              color="cyan"
            />
          </div>
          
          {blueprints && (
            <Card className="mt-4 bg-slate-900/50 border-white/10">
              <CardHeader>
                <CardTitle className="text-white text-sm">System Overview</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-4 gap-4 text-center">
                  <div>
                    <div className="text-2xl font-bold text-emerald-400">
                      {blueprints.blueprints?.sales?.metrics?.target_conversion || 0}%
                    </div>
                    <div className="text-xs text-slate-400">Conversion Target</div>
                  </div>
                  <div>
                    <div className="text-2xl font-bold text-pink-400">
                      {blueprints.blueprints?.service?.metrics?.target_satisfaction || 0}%
                    </div>
                    <div className="text-xs text-slate-400">Satisfaction Target</div>
                  </div>
                  <div>
                    <div className="text-2xl font-bold text-cyan-400">
                      {blueprints.blueprints?.marketing?.metrics?.target_content || 0}
                    </div>
                    <div className="text-xs text-slate-400">Content/Week Target</div>
                  </div>
                  <div>
                    <div className="text-2xl font-bold text-amber-400">
                      {blueprints.active_clients || 0}
                    </div>
                    <div className="text-xs text-slate-400">Active Clients</div>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>
        
        {/* Cinematic Tab */}
        <TabsContent value="cinematic" className="mt-4">
          <div className="grid grid-cols-12 gap-6">
            {/* Profiles List */}
            <div className="col-span-4">
              <Card className="bg-slate-900/50 border-white/10">
                <CardHeader className="pb-2">
                  <CardTitle className="text-purple-400 text-sm flex items-center gap-2">
                    <Star className="w-4 h-4" /> Remarkable Entities
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {cinematicProfiles.length === 0 ? (
                    <p className="text-slate-500 text-sm text-center py-4">
                      No remarkable entities yet. Run the simulation to create moments.
                    </p>
                  ) : (
                    <div className="space-y-2">
                      {cinematicProfiles.map(profile => (
                        <div
                          key={profile.entity_id}
                          onClick={() => loadDocumentary(profile.entity_id)}
                          className={`p-3 rounded-lg border cursor-pointer transition-all ${
                            selectedProfile === profile.entity_id
                              ? 'border-purple-500 bg-purple-500/10'
                              : 'border-white/10 hover:border-white/30'
                          }`}
                        >
                          <div className="flex items-center justify-between">
                            <span className="text-white">{profile.entity_name}</span>
                            <Badge variant="outline" className="text-xs">{profile.entity_type}</Badge>
                          </div>
                          <div className="flex items-center gap-2 mt-1 text-xs text-slate-400">
                            <span>{profile.total_moments} moments</span>
                            <span>•</span>
                            <span>Peak: ★{profile.peak_importance}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
            
            {/* Documentary View */}
            <div className="col-span-8">
              <Card className="bg-slate-900/50 border-white/10 min-h-[400px]">
                <CardHeader>
                  <CardTitle className="text-cyan-400 flex items-center gap-2">
                    <Film className="w-5 h-5" />
                    {documentary ? documentary.entity_name : 'Select an entity'}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {documentary ? (
                    <div className="space-y-4">
                      {/* Summary */}
                      <Alert className="bg-slate-800/50 border-cyan-500/30">
                        <AlertDescription className="text-cyan-200 italic">
                          "{documentary.summary_narration}"
                        </AlertDescription>
                      </Alert>
                      
                      {/* Stats */}
                      <div className="flex items-center gap-4 text-sm">
                        <Badge className={documentary.is_alive ? 'bg-emerald-500' : 'bg-red-500'}>
                          {documentary.is_alive ? 'ALIVE' : 'EXTINCT'}
                        </Badge>
                        <span className="text-slate-400">
                          {documentary.total_moments} moments
                        </span>
                        {documentary.current_stage && (
                          <span className="text-purple-400">
                            Stage: {documentary.current_stage}
                          </span>
                        )}
                      </div>
                      
                      {/* Key Moments */}
                      <div>
                        <h4 className="text-sm text-slate-400 mb-3">Key Moments</h4>
                        <div className="max-h-[300px] overflow-y-auto">
                          {documentary.key_moments?.map((moment, i) => (
                            <CinematicMoment key={i} moment={moment} />
                          ))}
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="flex items-center justify-center h-64 text-slate-500">
                      <div className="text-center">
                        <Eye className="w-12 h-12 mx-auto mb-4 opacity-50" />
                        <p>Select an entity to view its documentary</p>
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </div>
        </TabsContent>
        
        {/* Content Tab */}
        <TabsContent value="content" className="mt-4">
          <div className="grid grid-cols-2 gap-6">
            <Card className="bg-slate-900/50 border-white/10">
              <CardHeader>
                <CardTitle className="text-cyan-400 flex items-center gap-2">
                  <Sparkles className="w-5 h-5" /> Content Ideas Generator
                </CardTitle>
              </CardHeader>
              <CardContent>
                <Button onClick={generateIdeas} className="w-full mb-4">
                  <Zap className="w-4 h-4 mr-2" /> Generate Ideas
                </Button>
                
                {contentIdeas.length > 0 && (
                  <div className="space-y-3">
                    {contentIdeas.map((idea, i) => (
                      <div key={i} className="p-3 bg-slate-800/50 rounded-lg">
                        <div className="flex items-center gap-2 mb-2">
                          <Badge variant="outline">{idea.pillar}</Badge>
                          <Badge variant="outline">{idea.format}</Badge>
                        </div>
                        <p className="text-white text-sm mb-1">{idea.suggested_title}</p>
                        <div className="text-xs text-slate-400">
                          Hook: "{idea.hook}" • Channel: {idea.channel}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
            
            <Card className="bg-slate-900/50 border-white/10">
              <CardHeader>
                <CardTitle className="text-amber-400 flex items-center gap-2">
                  <MessageSquare className="w-5 h-5" /> Jarvis Commands
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2 text-sm">
                  <div className="p-2 bg-slate-800/50 rounded text-slate-300">
                    🎙️ "Mother, montre-moi le Sales Blueprint"
                  </div>
                  <div className="p-2 bg-slate-800/50 rounded text-slate-300">
                    🎙️ "Mother, quel est notre taux de conversion ?"
                  </div>
                  <div className="p-2 bg-slate-800/50 rounded text-slate-300">
                    🎙️ "Mother, génère un rapport de satisfaction"
                  </div>
                  <div className="p-2 bg-slate-800/50 rounded text-slate-300">
                    🎙️ "Mother, crée du contenu pour cette semaine"
                  </div>
                  <div className="p-2 bg-slate-800/50 rounded text-slate-300">
                    🎙️ "Mother, qui approche des 90 jours ?"
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
