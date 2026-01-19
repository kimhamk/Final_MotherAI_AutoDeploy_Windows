import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { Switch } from '../components/ui/switch';
import { Label } from '../components/ui/label';
import { ScrollArea } from '../components/ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { 
  Brain, Cpu, Globe, Code, Zap, Database, 
  Terminal, Send, Loader2, CheckCircle, XCircle,
  Key, Settings, Activity, FileCode
} from 'lucide-react';
import { toast } from 'sonner';
import { cn } from '../lib/utils';
import { MotherAIAvatar } from '../components/MotherAIAvatar';
import ContinuousVoiceMode from '../components/ContinuousVoiceMode';

const API_URL = process.env.REACT_APP_BACKEND_URL;

export default function OmnipotentPage() {
  const [capabilities, setCapabilities] = useState(null);
  const [models, setModels] = useState([]);
  const [actionLog, setActionLog] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showVoiceMode, setShowVoiceMode] = useState(false);
  
  // AI Query state
  const [aiMessage, setAiMessage] = useState('');
  const [aiModel, setAiModel] = useState('');
  const [aiTaskType, setAiTaskType] = useState('chat');
  const [aiResponse, setAiResponse] = useState(null);
  
  // API Connect state
  const [apiName, setApiName] = useState('');
  const [apiEndpoint, setApiEndpoint] = useState('');
  const [apiMethod, setApiMethod] = useState('GET');
  const [apiResult, setApiResult] = useState(null);
  
  // Code Generation state
  const [codeRequirements, setCodeRequirements] = useState('');
  const [codeLanguage, setCodeLanguage] = useState('python');
  const [generatedCode, setGeneratedCode] = useState('');
  
  // App Development state
  const [appDescription, setAppDescription] = useState('');
  const [appSpec, setAppSpec] = useState('');

  useEffect(() => {
    loadCapabilities();
    loadModels();
    loadActionLog();
  }, []);

  const loadCapabilities = async () => {
    try {
      const res = await fetch(`${API_URL}/api/omni/capabilities`);
      const data = await res.json();
      setCapabilities(data);
    } catch (err) {
      console.error('Failed to load capabilities:', err);
    }
  };

  const loadModels = async () => {
    try {
      const res = await fetch(`${API_URL}/api/omni/models`);
      const data = await res.json();
      setModels(data.models || []);
    } catch (err) {
      console.error('Failed to load models:', err);
    }
  };

  const loadActionLog = async () => {
    try {
      const res = await fetch(`${API_URL}/api/omni/action-log?limit=20`);
      const data = await res.json();
      setActionLog(data.log || []);
    } catch (err) {
      console.error('Failed to load action log:', err);
    }
  };

  // AI Query
  const handleAIQuery = async () => {
    if (!aiMessage.trim()) return;
    
    setIsLoading(true);
    setAiResponse(null);
    
    try {
      const res = await fetch(`${API_URL}/api/omni/ai`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: aiMessage,
          task_type: aiTaskType,
          model: aiModel || null,
          session_id: 'omnipotent'
        })
      });
      
      const data = await res.json();
      setAiResponse(data);
      loadActionLog();
      
      if (data.success) {
        toast.success(`Réponse de ${data.model_used}`);
      } else {
        toast.error(data.error || 'Erreur AI');
      }
    } catch (err) {
      toast.error('Erreur de communication');
    } finally {
      setIsLoading(false);
    }
  };

  // API Connect
  const handleAPIConnect = async () => {
    if (!apiEndpoint.trim()) return;
    
    setIsLoading(true);
    setApiResult(null);
    
    try {
      const res = await fetch(`${API_URL}/api/omni/connect-api`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          api_name: apiName || 'custom',
          endpoint: apiEndpoint,
          method: apiMethod
        })
      });
      
      const data = await res.json();
      setApiResult(data);
      loadActionLog();
      
      if (data.success) {
        toast.success(`API ${apiName || 'custom'} connectée`);
      }
    } catch (err) {
      toast.error('Erreur de connexion API');
    } finally {
      setIsLoading(false);
    }
  };

  // Code Generation
  const handleGenerateCode = async () => {
    if (!codeRequirements.trim()) return;
    
    setIsLoading(true);
    setGeneratedCode('');
    
    try {
      const res = await fetch(`${API_URL}/api/omni/generate-code`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          requirements: codeRequirements,
          language: codeLanguage
        })
      });
      
      const data = await res.json();
      if (data.success) {
        setGeneratedCode(data.code);
        toast.success('Code généré');
      }
      loadActionLog();
    } catch (err) {
      toast.error('Erreur de génération');
    } finally {
      setIsLoading(false);
    }
  };

  // App Development
  const handleDevelopApp = async () => {
    if (!appDescription.trim()) return;
    
    setIsLoading(true);
    setAppSpec('');
    
    try {
      const res = await fetch(`${API_URL}/api/omni/develop-app`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          description: appDescription,
          app_type: 'web'
        })
      });
      
      const data = await res.json();
      if (data.success) {
        setAppSpec(data.specification);
        toast.success('Spécification générée');
      }
      loadActionLog();
    } catch (err) {
      toast.error('Erreur de développement');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6" data-testid="omnipotent-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <MotherAIAvatar size="small" isThinking={isLoading} showLabel={false} />
          <div>
            <h1 className="text-2xl font-rajdhani text-white">MOTHER AI OMNIPOTENT</h1>
            <p className="text-sm text-slate-500 font-mono">
              Accès illimité • Multi-AI • Développement • APIs
            </p>
          </div>
        </div>
        <Button 
          onClick={() => setShowVoiceMode(!showVoiceMode)}
          className="btn-cyber"
        >
          🎤 Mode Vocal
        </Button>
      </div>

      {/* Voice Mode Panel */}
      {showVoiceMode && (
        <ContinuousVoiceMode onClose={() => setShowVoiceMode(false)} />
      )}

      {/* Capabilities Overview */}
      {capabilities && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {capabilities.capabilities?.slice(0, 8).map((cap, idx) => (
            <div key={idx} className="flex items-center gap-2 p-2 bg-slate-900/50 rounded text-xs">
              <CheckCircle className="w-3 h-3 text-emerald-400" />
              <span className="text-slate-400">{cap.replace(/_/g, ' ')}</span>
            </div>
          ))}
        </div>
      )}

      {/* Main Tabs */}
      <Tabs defaultValue="ai" className="space-y-4">
        <TabsList className="grid grid-cols-4 gap-2 bg-slate-900/50">
          <TabsTrigger value="ai" className="data-[state=active]:bg-cyan-500 data-[state=active]:text-black">
            <Brain className="w-4 h-4 mr-2" />
            Multi-AI
          </TabsTrigger>
          <TabsTrigger value="api" className="data-[state=active]:bg-cyan-500 data-[state=active]:text-black">
            <Globe className="w-4 h-4 mr-2" />
            APIs
          </TabsTrigger>
          <TabsTrigger value="code" className="data-[state=active]:bg-cyan-500 data-[state=active]:text-black">
            <Code className="w-4 h-4 mr-2" />
            Code
          </TabsTrigger>
          <TabsTrigger value="develop" className="data-[state=active]:bg-cyan-500 data-[state=active]:text-black">
            <FileCode className="w-4 h-4 mr-2" />
            Développer
          </TabsTrigger>
        </TabsList>

        {/* AI Tab */}
        <TabsContent value="ai" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            <Card className="card-cyber lg:col-span-2">
              <CardHeader className="border-b border-white/5 pb-3">
                <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase">
                  Requête Multi-AI
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label className="text-xs text-slate-400">Type de tâche</Label>
                    <select
                      value={aiTaskType}
                      onChange={(e) => setAiTaskType(e.target.value)}
                      className="input-cyber w-full mt-1"
                    >
                      <option value="chat">Chat</option>
                      <option value="analysis">Analyse</option>
                      <option value="code">Code</option>
                      <option value="creative">Créatif</option>
                      <option value="search">Recherche</option>
                    </select>
                  </div>
                  <div>
                    <Label className="text-xs text-slate-400">Modèle (optionnel)</Label>
                    <select
                      value={aiModel}
                      onChange={(e) => setAiModel(e.target.value)}
                      className="input-cyber w-full mt-1"
                    >
                      <option value="">Auto (selon tâche)</option>
                      {models.map(m => (
                        <option key={m.key} value={m.key}>{m.key} - {m.provider}</option>
                      ))}
                    </select>
                  </div>
                </div>
                
                <Textarea
                  value={aiMessage}
                  onChange={(e) => setAiMessage(e.target.value)}
                  placeholder="Posez votre question ou décrivez votre demande..."
                  className="input-cyber min-h-[100px]"
                />
                
                <Button
                  onClick={handleAIQuery}
                  disabled={isLoading || !aiMessage.trim()}
                  className="btn-cyber w-full"
                >
                  {isLoading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Send className="w-4 h-4 mr-2" />}
                  Envoyer
                </Button>
                
                {aiResponse && (
                  <div className={cn(
                    "p-4 rounded-sm border",
                    aiResponse.success ? "bg-emerald-500/10 border-emerald-500/30" : "bg-red-500/10 border-red-500/30"
                  )}>
                    <div className="text-xs text-slate-500 mb-2 flex items-center gap-2">
                      <Cpu className="w-3 h-3" />
                      {aiResponse.model_used} ({aiResponse.provider})
                    </div>
                    <div className="text-sm text-white whitespace-pre-wrap">
                      {aiResponse.response || aiResponse.error}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Models list */}
            <Card className="card-cyber">
              <CardHeader className="border-b border-white/5 pb-3">
                <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase">
                  Modèles Disponibles
                </CardTitle>
              </CardHeader>
              <CardContent className="p-2">
                <ScrollArea className="h-[300px]">
                  {models.map(m => (
                    <div key={m.key} className="p-2 hover:bg-slate-800/50 rounded text-xs">
                      <div className="font-mono text-cyan-400">{m.key}</div>
                      <div className="text-slate-500">{m.provider} • {m.description}</div>
                    </div>
                  ))}
                </ScrollArea>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        {/* API Tab */}
        <TabsContent value="api" className="space-y-4">
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase">
                Connexion API Externe
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4 space-y-4">
              <div className="grid grid-cols-3 gap-4">
                <div>
                  <Label className="text-xs text-slate-400">Nom API</Label>
                  <Input
                    value={apiName}
                    onChange={(e) => setApiName(e.target.value)}
                    placeholder="ex: github"
                    className="input-cyber mt-1"
                  />
                </div>
                <div className="col-span-2">
                  <Label className="text-xs text-slate-400">Endpoint URL</Label>
                  <Input
                    value={apiEndpoint}
                    onChange={(e) => setApiEndpoint(e.target.value)}
                    placeholder="https://api.example.com/data"
                    className="input-cyber mt-1"
                  />
                </div>
              </div>
              
              <div className="flex gap-2">
                {['GET', 'POST', 'PUT', 'DELETE'].map(method => (
                  <Button
                    key={method}
                    variant={apiMethod === method ? 'default' : 'outline'}
                    size="sm"
                    onClick={() => setApiMethod(method)}
                    className={apiMethod === method ? 'bg-cyan-500 text-black' : ''}
                  >
                    {method}
                  </Button>
                ))}
              </div>
              
              <Button onClick={handleAPIConnect} disabled={isLoading} className="btn-cyber">
                {isLoading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Globe className="w-4 h-4 mr-2" />}
                Connecter
              </Button>
              
              {apiResult && (
                <div className="p-4 bg-slate-900/50 rounded-sm">
                  <div className="text-xs text-slate-500 mb-2">Status: {apiResult.status_code}</div>
                  <pre className="text-xs text-slate-300 overflow-auto max-h-[200px]">
                    {typeof apiResult.data === 'object' ? JSON.stringify(apiResult.data, null, 2) : apiResult.data}
                  </pre>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Code Tab */}
        <TabsContent value="code" className="space-y-4">
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase">
                Génération de Code
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4 space-y-4">
              <div className="grid grid-cols-4 gap-4">
                <div className="col-span-3">
                  <Label className="text-xs text-slate-400">Exigences</Label>
                  <Textarea
                    value={codeRequirements}
                    onChange={(e) => setCodeRequirements(e.target.value)}
                    placeholder="Décrivez ce que le code doit faire..."
                    className="input-cyber min-h-[80px] mt-1"
                  />
                </div>
                <div>
                  <Label className="text-xs text-slate-400">Langage</Label>
                  <select
                    value={codeLanguage}
                    onChange={(e) => setCodeLanguage(e.target.value)}
                    className="input-cyber w-full mt-1"
                  >
                    <option value="python">Python</option>
                    <option value="javascript">JavaScript</option>
                    <option value="typescript">TypeScript</option>
                    <option value="sql">SQL</option>
                    <option value="bash">Bash</option>
                  </select>
                </div>
              </div>
              
              <Button onClick={handleGenerateCode} disabled={isLoading} className="btn-cyber">
                {isLoading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Code className="w-4 h-4 mr-2" />}
                Générer
              </Button>
              
              {generatedCode && (
                <div className="relative">
                  <pre className="p-4 bg-slate-950 rounded-sm text-xs text-emerald-400 overflow-auto max-h-[400px]">
                    <code>{generatedCode}</code>
                  </pre>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Develop Tab */}
        <TabsContent value="develop" className="space-y-4">
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase">
                Développement d'Application
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4 space-y-4">
              <Textarea
                value={appDescription}
                onChange={(e) => setAppDescription(e.target.value)}
                placeholder="Décrivez l'application que vous voulez créer..."
                className="input-cyber min-h-[100px]"
              />
              
              <Button onClick={handleDevelopApp} disabled={isLoading} className="btn-cyber">
                {isLoading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <FileCode className="w-4 h-4 mr-2" />}
                Générer Spécification
              </Button>
              
              {appSpec && (
                <ScrollArea className="h-[400px] p-4 bg-slate-900/50 rounded-sm">
                  <div className="text-sm text-slate-300 whitespace-pre-wrap">{appSpec}</div>
                </ScrollArea>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Action Log */}
      <Card className="card-cyber">
        <CardHeader className="border-b border-white/5 pb-3">
          <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase flex items-center gap-2">
            <Activity className="w-4 h-4" />
            Journal d'Actions
          </CardTitle>
        </CardHeader>
        <CardContent className="p-2">
          <ScrollArea className="h-[150px]">
            {actionLog.map((action, idx) => (
              <div key={idx} className="flex items-center gap-2 p-2 text-xs border-b border-white/5">
                <span className="text-cyan-500 font-mono">{action.type}</span>
                <span className="text-slate-500">{JSON.stringify(action.details).slice(0, 50)}...</span>
                <span className="text-slate-600 ml-auto">{new Date(action.timestamp).toLocaleTimeString()}</span>
              </div>
            ))}
          </ScrollArea>
        </CardContent>
      </Card>
    </div>
  );
}
