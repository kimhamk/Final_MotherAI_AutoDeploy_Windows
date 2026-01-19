import React, { useState, useEffect } from 'react';
import { intelligenceApi, alertsApi, memoryApi, decisionsApi } from '../services/api';
import { useUniverse } from '../context/UniverseContext';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { ScrollArea } from '../components/ui/scroll-area';
import { Badge } from '../components/ui/badge';
import { Textarea } from '../components/ui/textarea';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import {
  Brain,
  TrendingUp,
  AlertTriangle,
  Search,
  FileText,
  Loader2,
  CheckCircle,
  XCircle,
  Lightbulb,
  Target
} from 'lucide-react';
import { toast } from 'sonner';
import { cn } from '../lib/utils';

export default function IntelligencePage() {
  const { metrics } = useUniverse();
  const [activeTab, setActiveTab] = useState('analysis');
  const [isLoading, setIsLoading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [patternResult, setPatternResult] = useState(null);
  const [predictionResult, setPredictionResult] = useState(null);
  const [reportResult, setReportResult] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [decisions, setDecisions] = useState([]);
  const [memories, setMemories] = useState([]);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');

  useEffect(() => {
    loadAlerts();
    loadDecisions();
    loadMemories();
  }, []);

  const loadAlerts = async () => {
    try {
      const res = await alertsApi.list(true, 20);
      setAlerts(res.data || []);
    } catch (err) {
      console.error('Failed to load alerts:', err);
    }
  };

  const loadDecisions = async () => {
    try {
      const res = await decisionsApi.list(20);
      setDecisions(res.data || []);
    } catch (err) {
      console.error('Failed to load decisions:', err);
    }
  };

  const loadMemories = async () => {
    try {
      const res = await memoryApi.searchMemory(null, null, null, 20);
      setMemories(res.data || []);
    } catch (err) {
      console.error('Failed to load memories:', err);
    }
  };

  const runAnalysis = async (type) => {
    setIsLoading(true);
    try {
      let res;
      switch (type) {
        case 'population':
          res = await intelligenceApi.analyzePopulation();
          setAnalysisResult(res.data);
          break;
        case 'patterns':
          res = await intelligenceApi.detectPatterns();
          setPatternResult(res.data);
          break;
        case 'predict':
          res = await intelligenceApi.predict(100);
          setPredictionResult(res.data);
          break;
        case 'report':
          res = await intelligenceApi.generateReport();
          setReportResult(res.data);
          break;
      }
      toast.success(`Analyse ${type} terminée`);
    } catch (err) {
      toast.error(`Erreur analyse ${type}`);
    } finally {
      setIsLoading(false);
    }
  };

  const askQuestion = async () => {
    if (!question.trim()) return;
    setIsLoading(true);
    try {
      const res = await intelligenceApi.ask(question);
      setAnswer(res.data.answer);
    } catch (err) {
      toast.error('Erreur lors de la question');
    } finally {
      setIsLoading(false);
    }
  };

  const acknowledgeAlert = async (alertId) => {
    try {
      await alertsApi.acknowledge(alertId);
      loadAlerts();
      toast.success('Alerte acquittée');
    } catch (err) {
      toast.error('Erreur');
    }
  };

  const resolveAlert = async (alertId) => {
    try {
      await alertsApi.resolve(alertId);
      loadAlerts();
      toast.success('Alerte résolue');
    } catch (err) {
      toast.error('Erreur');
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical': return 'text-red-400 border-red-500/50';
      case 'high': return 'text-orange-400 border-orange-500/50';
      case 'medium': return 'text-amber-400 border-amber-500/50';
      default: return 'text-slate-400 border-slate-500/50';
    }
  };

  return (
    <div className="space-y-6" data-testid="intelligence-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani text-white">INTELLIGENCE</h1>
          <p className="text-sm text-slate-500 font-mono">
            Analyse avancée • GPT-5.2 Core Brain
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="outline" className="text-cyan-400 border-cyan-500/50">
            <Brain className="w-3 h-3 mr-1" />
            GPT-5.2 Active
          </Badge>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="bg-slate-900/50 border border-white/10">
          <TabsTrigger value="analysis" className="data-[state=active]:bg-cyan-500/20">
            <TrendingUp className="w-4 h-4 mr-2" />
            Analyse
          </TabsTrigger>
          <TabsTrigger value="alerts" className="data-[state=active]:bg-cyan-500/20">
            <AlertTriangle className="w-4 h-4 mr-2" />
            Alertes ({alerts.length})
          </TabsTrigger>
          <TabsTrigger value="memory" className="data-[state=active]:bg-cyan-500/20">
            <Search className="w-4 h-4 mr-2" />
            Mémoire
          </TabsTrigger>
          <TabsTrigger value="decisions" className="data-[state=active]:bg-cyan-500/20">
            <FileText className="w-4 h-4 mr-2" />
            Décisions
          </TabsTrigger>
        </TabsList>

        {/* Analysis Tab */}
        <TabsContent value="analysis" className="space-y-6">
          {/* Action Buttons */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <Button
              onClick={() => runAnalysis('population')}
              disabled={isLoading}
              className="btn-cyber bg-emerald-500/20 border-emerald-500/50 text-emerald-400 h-auto py-4"
            >
              <div className="text-center">
                <TrendingUp className="w-6 h-6 mx-auto mb-2" />
                <span className="block text-xs">Analyser Population</span>
              </div>
            </Button>
            <Button
              onClick={() => runAnalysis('patterns')}
              disabled={isLoading}
              className="btn-cyber bg-purple-500/20 border-purple-500/50 text-purple-400 h-auto py-4"
            >
              <div className="text-center">
                <Target className="w-6 h-6 mx-auto mb-2" />
                <span className="block text-xs">Détecter Patterns</span>
              </div>
            </Button>
            <Button
              onClick={() => runAnalysis('predict')}
              disabled={isLoading}
              className="btn-cyber bg-blue-500/20 border-blue-500/50 text-blue-400 h-auto py-4"
            >
              <div className="text-center">
                <Lightbulb className="w-6 h-6 mx-auto mb-2" />
                <span className="block text-xs">Prédire Futur</span>
              </div>
            </Button>
            <Button
              onClick={() => runAnalysis('report')}
              disabled={isLoading}
              className="btn-cyber bg-cyan-500/20 border-cyan-500/50 text-cyan-400 h-auto py-4"
            >
              <div className="text-center">
                <FileText className="w-6 h-6 mx-auto mb-2" />
                <span className="block text-xs">Générer Rapport</span>
              </div>
            </Button>
          </div>

          {/* Loading */}
          {isLoading && (
            <Card className="card-cyber">
              <CardContent className="p-8 text-center">
                <Loader2 className="w-8 h-8 animate-spin text-cyan-400 mx-auto mb-4" />
                <p className="text-slate-400 font-mono">Analyse en cours...</p>
              </CardContent>
            </Card>
          )}

          {/* Results Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {analysisResult && (
              <Card className="card-cyber">
                <CardHeader className="border-b border-white/5 pb-3">
                  <CardTitle className="text-sm font-rajdhani text-emerald-400 uppercase">
                    Analyse Population
                  </CardTitle>
                </CardHeader>
                <CardContent className="p-4">
                  <ScrollArea className="h-[300px]">
                    <div className="prose prose-invert prose-sm max-w-none">
                      <pre className="whitespace-pre-wrap text-sm text-slate-300">
                        {analysisResult.analysis}
                      </pre>
                    </div>
                  </ScrollArea>
                </CardContent>
              </Card>
            )}

            {patternResult && (
              <Card className="card-cyber">
                <CardHeader className="border-b border-white/5 pb-3">
                  <CardTitle className="text-sm font-rajdhani text-purple-400 uppercase">
                    Patterns Détectés
                  </CardTitle>
                </CardHeader>
                <CardContent className="p-4">
                  <ScrollArea className="h-[300px]">
                    <pre className="whitespace-pre-wrap text-sm text-slate-300">
                      {patternResult.patterns}
                    </pre>
                  </ScrollArea>
                </CardContent>
              </Card>
            )}

            {predictionResult && (
              <Card className="card-cyber">
                <CardHeader className="border-b border-white/5 pb-3">
                  <CardTitle className="text-sm font-rajdhani text-blue-400 uppercase">
                    Prédictions
                  </CardTitle>
                </CardHeader>
                <CardContent className="p-4">
                  <ScrollArea className="h-[300px]">
                    <pre className="whitespace-pre-wrap text-sm text-slate-300">
                      {predictionResult.prediction}
                    </pre>
                  </ScrollArea>
                </CardContent>
              </Card>
            )}

            {reportResult && (
              <Card className="card-cyber lg:col-span-2">
                <CardHeader className="border-b border-white/5 pb-3">
                  <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase">
                    Rapport Complet
                  </CardTitle>
                </CardHeader>
                <CardContent className="p-4">
                  <ScrollArea className="h-[400px]">
                    <pre className="whitespace-pre-wrap text-sm text-slate-300">
                      {reportResult.report}
                    </pre>
                  </ScrollArea>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Ask Question */}
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase">
                Poser une Question
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4 space-y-4">
              <div className="flex gap-2">
                <Textarea
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Posez une question à Mother AI..."
                  className="input-cyber flex-1"
                  rows={2}
                />
                <Button
                  onClick={askQuestion}
                  disabled={isLoading || !question.trim()}
                  className="btn-cyber bg-cyan-500 text-black"
                >
                  <Brain className="w-4 h-4" />
                </Button>
              </div>
              {answer && (
                <div className="p-4 bg-slate-900/50 rounded-sm border border-cyan-500/20">
                  <pre className="whitespace-pre-wrap text-sm text-slate-300">
                    {answer}
                  </pre>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Alerts Tab */}
        <TabsContent value="alerts">
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-amber-400 uppercase">
                Alertes Actives
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="h-[500px]">
                {alerts.length === 0 ? (
                  <div className="p-8 text-center">
                    <CheckCircle className="w-12 h-12 text-emerald-400 mx-auto mb-4" />
                    <p className="text-slate-400 font-mono">Aucune alerte active</p>
                  </div>
                ) : (
                  <div className="divide-y divide-white/5">
                    {alerts.map((alert) => (
                      <div key={alert.id} className="p-4">
                        <div className="flex items-start justify-between gap-4">
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-2">
                              <AlertTriangle className={cn("w-4 h-4", getSeverityColor(alert.severity))} />
                              <Badge variant="outline" className={getSeverityColor(alert.severity)}>
                                {alert.severity?.toUpperCase()}
                              </Badge>
                              <span className="text-xs text-slate-500 font-mono">
                                T:{alert.tick}
                              </span>
                            </div>
                            <h4 className="text-white font-medium">{alert.title}</h4>
                            <p className="text-sm text-slate-400 mt-1">{alert.description}</p>
                          </div>
                          <div className="flex gap-2">
                            {!alert.acknowledged && (
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => acknowledgeAlert(alert.id)}
                                className="btn-cyber text-xs"
                              >
                                ACK
                              </Button>
                            )}
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => resolveAlert(alert.id)}
                              className="btn-cyber text-xs text-emerald-400"
                            >
                              Résoudre
                            </Button>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Memory Tab */}
        <TabsContent value="memory">
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-purple-400 uppercase">
                Mémoire Sémantique
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="h-[500px]">
                {memories.length === 0 ? (
                  <div className="p-8 text-center text-slate-500 font-mono">
                    Aucune mémoire stockée
                  </div>
                ) : (
                  <div className="divide-y divide-white/5">
                    {memories.map((mem) => (
                      <div key={mem.id} className="p-4">
                        <div className="flex items-center gap-2 mb-2">
                          <Badge variant="outline" className="text-xs">
                            {mem.memory_type}
                          </Badge>
                          <span className="text-xs text-slate-500">
                            Importance: {(mem.importance * 100).toFixed(0)}%
                          </span>
                        </div>
                        <h4 className="text-cyan-400 font-medium">{mem.title}</h4>
                        <p className="text-sm text-slate-400 mt-1 line-clamp-3">
                          {mem.content}
                        </p>
                        {mem.tags?.length > 0 && (
                          <div className="flex gap-1 mt-2">
                            {mem.tags.map((tag, i) => (
                              <Badge key={i} variant="outline" className="text-xs">
                                {tag}
                              </Badge>
                            ))}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Decisions Tab */}
        <TabsContent value="decisions">
          <Card className="card-cyber">
            <CardHeader className="border-b border-white/5 pb-3">
              <CardTitle className="text-sm font-rajdhani text-blue-400 uppercase">
                Journal des Décisions
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="h-[500px]">
                {decisions.length === 0 ? (
                  <div className="p-8 text-center text-slate-500 font-mono">
                    Aucune décision enregistrée
                  </div>
                ) : (
                  <div className="divide-y divide-white/5">
                    {decisions.map((dec) => (
                      <div key={dec.id} className="p-4">
                        <div className="flex items-center gap-2 mb-2">
                          <Badge variant="outline" className="text-xs">
                            T:{dec.tick}
                          </Badge>
                          <Badge variant="outline" className="text-xs text-cyan-400">
                            {dec.trigger}
                          </Badge>
                          <span className="text-xs text-slate-500">
                            Confiance: {(dec.confidence * 100).toFixed(0)}%
                          </span>
                        </div>
                        <h4 className="text-white font-medium">{dec.decision}</h4>
                        <p className="text-sm text-slate-400 mt-1">{dec.reasoning}</p>
                      </div>
                    ))}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
