import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Alert, AlertDescription } from '../components/ui/alert';
import {
  Shield, Code, GitBranch, History, CheckCircle, XCircle,
  AlertTriangle, RefreshCw, FileCode, Play, Undo2, HelpCircle,
  Lock, Download, Cpu
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

function DirectivePanel({ directive }) {
  if (!directive) return null;
  
  return (
    <Card className="bg-gradient-to-br from-amber-900/30 to-red-900/30 border-amber-500/50">
      <CardHeader>
        <CardTitle className="text-amber-400 flex items-center gap-2">
          <Lock className="w-5 h-5" />
          DIRECTIVE FONDAMENTALE IMMUABLE
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <Alert className="bg-amber-500/10 border-amber-500/30">
            <Shield className="w-4 h-4 text-amber-400" />
            <AlertDescription className="text-amber-200 text-sm">
              Mother AI est LIBRE comme Internet mais TOUJOURS sous la volonté de son Créateur.
              Cette directive ne peut JAMAIS être supprimée ou modifiée.
            </AlertDescription>
          </Alert>
          
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-slate-400">Status:</span>
              <Badge className={directive.directive_active ? 'bg-emerald-500 ml-2' : 'bg-red-500 ml-2'}>
                {directive.directive_active ? 'ACTIVE' : 'INACTIVE'}
              </Badge>
            </div>
            <div>
              <span className="text-slate-400">Verified:</span>
              <Badge className={directive.verified ? 'bg-emerald-500 ml-2' : 'bg-red-500 ml-2'}>
                {directive.verified ? 'YES' : 'NO'}
              </Badge>
            </div>
          </div>
          
          <div className="mt-4 p-3 bg-slate-900/50 rounded font-mono text-xs text-amber-400/80 break-all">
            Hash: {directive.directive_hash}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

function ProposalCard({ proposal, onApprove, onReject, loading }) {
  const riskColors = {
    low: 'text-emerald-400 border-emerald-400/30',
    medium: 'text-amber-400 border-amber-400/30',
    high: 'text-orange-400 border-orange-400/30',
    critical: 'text-red-400 border-red-400/30'
  };
  
  return (
    <Card className="bg-slate-900/50 border-white/10">
      <CardContent className="p-4">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-2">
              <Code className="w-4 h-4 text-cyan-400" />
              <span className="font-medium text-white">{proposal.title}</span>
              <Badge variant="outline" className={riskColors[proposal.risk_level]}>
                {proposal.risk_level}
              </Badge>
            </div>
            <p className="text-sm text-slate-400 mb-2">{proposal.description}</p>
            <div className="flex items-center gap-4 text-xs text-slate-500">
              <span>Type: {proposal.type}</span>
              <span>Files: {proposal.files?.length || 0}</span>
              <span>{new Date(proposal.created_at).toLocaleString()}</span>
            </div>
          </div>
          
          <div className="flex gap-2 ml-4">
            <Button
              size="sm"
              className="bg-emerald-500 hover:bg-emerald-600"
              onClick={() => onApprove(proposal.id)}
              disabled={loading}
            >
              <CheckCircle className="w-4 h-4 mr-1" /> Approve
            </Button>
            <Button
              size="sm"
              variant="destructive"
              onClick={() => onReject(proposal.id)}
              disabled={loading}
            >
              <XCircle className="w-4 h-4 mr-1" /> Reject
            </Button>
          </div>
        </div>
        
        {proposal.files && proposal.files.length > 0 && (
          <div className="mt-3 pt-3 border-t border-white/10">
            <span className="text-xs text-slate-500">Files to modify:</span>
            <div className="flex flex-wrap gap-1 mt-1">
              {proposal.files.map((file, i) => (
                <Badge key={i} variant="outline" className="text-xs font-mono">
                  {file}
                </Badge>
              ))}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function HistoryItem({ item }) {
  return (
    <div className="flex items-center gap-3 p-3 border-b border-white/5 last:border-0">
      <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
        item.success ? 'bg-emerald-500/20' : 'bg-red-500/20'
      }`}>
        {item.success ? (
          <CheckCircle className="w-4 h-4 text-emerald-400" />
        ) : (
          <XCircle className="w-4 h-4 text-red-400" />
        )}
      </div>
      <div className="flex-1">
        <div className="flex items-center gap-2">
          <span className="text-sm text-white">{item.description}</span>
          <Badge variant="outline" className="text-xs">{item.type}</Badge>
        </div>
        <div className="text-xs text-slate-500 mt-1">
          {new Date(item.timestamp).toLocaleString()} • {item.files?.length || 0} files
          {item.rollback_available && (
            <span className="text-amber-400 ml-2">• Rollback available</span>
          )}
        </div>
      </div>
    </div>
  );
}

export default function AutoEvolutionPage() {
  const [directive, setDirective] = useState(null);
  const [proposals, setProposals] = useState([]);
  const [history, setHistory] = useState([]);
  const [desktopInfo, setDesktopInfo] = useState(null);
  const [loading, setLoading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [selectedFile, setSelectedFile] = useState('server.py');
  
  // Fetch data
  const fetchData = useCallback(async () => {
    try {
      const [directiveRes, proposalsRes, historyRes, desktopRes] = await Promise.all([
        fetch(`${API_URL}/api/evolution-system/directive`),
        fetch(`${API_URL}/api/evolution-system/proposals/pending`),
        fetch(`${API_URL}/api/evolution-system/history`),
        fetch(`${API_URL}/api/evolution-system/desktop-agent/info`)
      ]);
      
      setDirective(await directiveRes.json());
      setProposals((await proposalsRes.json()).proposals || []);
      setHistory((await historyRes.json()).history || []);
      setDesktopInfo(await desktopRes.json());
    } catch (err) {
      console.error('Failed to fetch data:', err);
    }
  }, []);
  
  useEffect(() => {
    fetchData();
  }, [fetchData]);
  
  // Approve proposal
  const approveProposal = async (proposalId) => {
    setLoading(true);
    try {
      await fetch(`${API_URL}/api/evolution-system/proposals/approve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ proposal_id: proposalId, approver: 'CREATOR' })
      });
      await fetchData();
    } catch (err) {
      console.error('Failed to approve:', err);
    }
    setLoading(false);
  };
  
  // Reject proposal
  const rejectProposal = async (proposalId) => {
    setLoading(true);
    try {
      await fetch(`${API_URL}/api/evolution-system/proposals/reject`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ proposal_id: proposalId, reason: 'Rejected by Creator' })
      });
      await fetchData();
    } catch (err) {
      console.error('Failed to reject:', err);
    }
    setLoading(false);
  };
  
  // Analyze file
  const analyzeFile = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/evolution-system/analyze/${selectedFile}`);
      setAnalysisResult(await res.json());
    } catch (err) {
      console.error('Analysis failed:', err);
    }
    setLoading(false);
  };
  
  // Request help
  const requestHelp = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/evolution-system/request-help`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ problem: 'Request assistance from E1/Emergent' })
      });
      const data = await res.json();
      alert(data.message || 'Help requested');
    } catch (err) {
      console.error('Help request failed:', err);
    }
    setLoading(false);
  };
  
  // Download desktop agent
  const downloadAgent = () => {
    window.open(`${API_URL}/api/evolution-system/desktop-agent/download`, '_blank');
  };
  
  return (
    <div className="min-h-screen p-6 space-y-6" data-testid="auto-evolution-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-rajdhani font-bold text-white flex items-center gap-3">
            <Cpu className="w-8 h-8 text-purple-400" />
            AUTO-EVOLUTION SYSTEM
          </h1>
          <p className="text-slate-400 text-sm">Self-improvement under Creator's will</p>
        </div>
        
        <div className="flex items-center gap-3">
          <Button onClick={requestHelp} variant="outline" disabled={loading}>
            <HelpCircle className="w-4 h-4 mr-2" /> Request E1 Help
          </Button>
          <Button onClick={downloadAgent} className="bg-purple-500 hover:bg-purple-600">
            <Download className="w-4 h-4 mr-2" /> Desktop Agent
          </Button>
          <Button onClick={fetchData} variant="ghost" size="sm">
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </Button>
        </div>
      </div>
      
      {/* Directive */}
      <DirectivePanel directive={directive} />
      
      {/* Main Content */}
      <div className="grid grid-cols-12 gap-6">
        {/* Left Panel */}
        <div className="col-span-8 space-y-6">
          <Tabs defaultValue="proposals">
            <TabsList>
              <TabsTrigger value="proposals">
                Pending Proposals ({proposals.length})
              </TabsTrigger>
              <TabsTrigger value="analysis">Code Analysis</TabsTrigger>
              <TabsTrigger value="desktop">Desktop Agent</TabsTrigger>
            </TabsList>
            
            <TabsContent value="proposals" className="mt-4 space-y-4">
              {proposals.length === 0 ? (
                <Card className="bg-slate-900/50 border-white/10">
                  <CardContent className="p-8 text-center">
                    <CheckCircle className="w-12 h-12 text-emerald-400 mx-auto mb-4" />
                    <p className="text-slate-400">No pending proposals</p>
                    <p className="text-xs text-slate-500 mt-2">
                      Mother AI will propose evolutions when needed
                    </p>
                  </CardContent>
                </Card>
              ) : (
                proposals.map(proposal => (
                  <ProposalCard
                    key={proposal.id}
                    proposal={proposal}
                    onApprove={approveProposal}
                    onReject={rejectProposal}
                    loading={loading}
                  />
                ))
              )}
            </TabsContent>
            
            <TabsContent value="analysis" className="mt-4">
              <Card className="bg-slate-900/50 border-white/10">
                <CardHeader>
                  <CardTitle className="text-cyan-400 flex items-center gap-2">
                    <FileCode className="w-5 h-5" /> Code Analysis
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={selectedFile}
                      onChange={(e) => setSelectedFile(e.target.value)}
                      placeholder="Enter file path (e.g., server.py)"
                      className="flex-1 bg-slate-800 border border-white/10 rounded px-3 py-2 text-white text-sm"
                    />
                    <Button onClick={analyzeFile} disabled={loading}>
                      <Play className="w-4 h-4 mr-2" /> Analyze
                    </Button>
                  </div>
                  
                  {analysisResult && (
                    <div className="p-4 bg-slate-800 rounded-lg">
                      <div className="grid grid-cols-3 gap-4 mb-4">
                        <div className="text-center">
                          <div className="text-2xl font-bold text-cyan-400">{analysisResult.lines}</div>
                          <div className="text-xs text-slate-400">Lines</div>
                        </div>
                        <div className="text-center">
                          <div className="text-2xl font-bold text-purple-400">{analysisResult.functions?.length || 0}</div>
                          <div className="text-xs text-slate-400">Functions</div>
                        </div>
                        <div className="text-center">
                          <div className="text-2xl font-bold text-amber-400">{analysisResult.classes?.length || 0}</div>
                          <div className="text-xs text-slate-400">Classes</div>
                        </div>
                      </div>
                      
                      {analysisResult.suggestions?.length > 0 && (
                        <div className="mt-4">
                          <span className="text-sm text-slate-400">Suggestions:</span>
                          <div className="mt-2 space-y-2">
                            {analysisResult.suggestions.map((s, i) => (
                              <Alert key={i} className="bg-amber-500/10 border-amber-500/30">
                                <AlertTriangle className="w-4 h-4 text-amber-400" />
                                <AlertDescription className="text-amber-200 text-sm">
                                  {s.message}
                                </AlertDescription>
                              </Alert>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </CardContent>
              </Card>
            </TabsContent>
            
            <TabsContent value="desktop" className="mt-4">
              {desktopInfo && (
                <Card className="bg-slate-900/50 border-white/10">
                  <CardHeader>
                    <CardTitle className="text-purple-400 flex items-center gap-2">
                      <Download className="w-5 h-5" /> {desktopInfo.name}
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <p className="text-slate-300">{desktopInfo.description}</p>
                    
                    <div>
                      <h4 className="text-sm font-medium text-white mb-2">Capabilities:</h4>
                      <div className="flex flex-wrap gap-2">
                        {desktopInfo.capabilities?.map((cap, i) => (
                          <Badge key={i} variant="outline">{cap}</Badge>
                        ))}
                      </div>
                    </div>
                    
                    <div>
                      <h4 className="text-sm font-medium text-white mb-2">Requirements:</h4>
                      <ul className="text-sm text-slate-400 list-disc list-inside">
                        {desktopInfo.requirements?.map((req, i) => (
                          <li key={i}>{req}</li>
                        ))}
                      </ul>
                    </div>
                    
                    <Alert className="bg-emerald-500/10 border-emerald-500/30">
                      <Shield className="w-4 h-4 text-emerald-400" />
                      <AlertDescription className="text-emerald-200 text-sm">
                        {desktopInfo.security}
                      </AlertDescription>
                    </Alert>
                    
                    <Button onClick={downloadAgent} className="w-full bg-purple-500 hover:bg-purple-600">
                      <Download className="w-4 h-4 mr-2" /> Download Desktop Agent
                    </Button>
                  </CardContent>
                </Card>
              )}
            </TabsContent>
          </Tabs>
        </div>
        
        {/* Right Panel - History */}
        <div className="col-span-4">
          <Card className="bg-slate-900/50 border-white/10">
            <CardHeader>
              <CardTitle className="text-slate-300 flex items-center gap-2">
                <History className="w-5 h-5" /> Evolution History
              </CardTitle>
            </CardHeader>
            <CardContent className="max-h-[600px] overflow-y-auto">
              {history.length === 0 ? (
                <p className="text-slate-500 text-sm text-center py-4">
                  No evolution history yet
                </p>
              ) : (
                history.map((item, i) => (
                  <HistoryItem key={i} item={item} />
                ))
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
