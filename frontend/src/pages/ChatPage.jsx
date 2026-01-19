import React, { useState, useEffect, useRef } from 'react';
import { chatApi } from '../../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { ScrollArea } from '../../components/ui/scroll-area';
import { Brain, Send, Trash2, Terminal, Loader2 } from 'lucide-react';
import { toast } from 'sonner';
import { cn } from '../../lib/utils';

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId] = useState('default');
  const scrollRef = useRef(null);
  const inputRef = useRef(null);

  // Load chat history on mount
  useEffect(() => {
    loadHistory();
  }, [sessionId]);

  // Auto-scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const loadHistory = async () => {
    try {
      const response = await chatApi.getHistory(sessionId, 50);
      setMessages(response.data.messages || []);
    } catch (err) {
      console.error('Failed to load chat history:', err);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: input.trim(),
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await chatApi.send(input.trim(), sessionId);
      
      const motherMessage = {
        id: (Date.now() + 1).toString(),
        role: 'mother',
        content: response.data.reply,
        timestamp: new Date().toISOString(),
        metadata: {
          command_type: response.data.command_type,
          data: response.data.data,
        },
      };

      setMessages(prev => [...prev, motherMessage]);
    } catch (err) {
      toast.error('Erreur de communication avec Mother AI');
      console.error('Chat error:', err);
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClear = async () => {
    try {
      await chatApi.clearHistory(sessionId);
      setMessages([]);
      toast.success('Historique effacé');
    } catch (err) {
      toast.error('Erreur lors de la suppression');
    }
  };

  const formatMessage = (content) => {
    // Handle code blocks
    if (content.includes('```')) {
      return content.split(/(```[\s\S]*?```)/g).map((part, i) => {
        if (part.startsWith('```')) {
          const code = part.replace(/```\w*\n?/g, '').replace(/```$/g, '');
          return (
            <pre key={i} className="bg-slate-900 p-3 rounded-sm text-xs overflow-x-auto my-2">
              <code>{code}</code>
            </pre>
          );
        }
        return <span key={i}>{part}</span>;
      });
    }
    
    // Handle bold text
    return content.split(/(\*\*.*?\*\*)/g).map((part, i) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={i} className="text-cyan-400">{part.slice(2, -2)}</strong>;
      }
      return part;
    });
  };

  return (
    <div className="h-[calc(100vh-8rem)]" data-testid="chat-page">
      <Card className="card-cyber h-full flex flex-col">
        {/* Header */}
        <CardHeader className="border-b border-white/5 pb-3 flex-shrink-0">
          <div className="flex items-center justify-between">
            <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase tracking-wider flex items-center gap-2">
              <Brain className="w-5 h-5" />
              Mother AI Interface
            </CardTitle>
            <Button
              variant="ghost"
              size="sm"
              onClick={handleClear}
              className="text-slate-500 hover:text-red-400"
              data-testid="clear-chat-btn"
            >
              <Trash2 className="w-4 h-4" />
            </Button>
          </div>
          <p className="text-xs text-slate-500 font-mono mt-1">
            Central Cognitive Organism • GPT-5.2 Core Brain
          </p>
        </CardHeader>

        {/* Messages */}
        <CardContent className="flex-1 p-0 overflow-hidden">
          <ScrollArea className="h-full p-4" ref={scrollRef}>
            {messages.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center space-y-4 py-12">
                <div className="w-16 h-16 rounded-full bg-cyan-500/10 flex items-center justify-center">
                  <Brain className="w-8 h-8 text-cyan-400" />
                </div>
                <div>
                  <h3 className="font-rajdhani text-lg text-white">Mother AI Ready</h3>
                  <p className="text-sm text-slate-500 font-mono mt-1">
                    Tapez une commande ou posez une question
                  </p>
                </div>
                <div className="grid grid-cols-2 gap-2 text-xs font-mono">
                  <button 
                    onClick={() => setInput('help')}
                    className="px-3 py-2 bg-slate-800 rounded-sm hover:bg-slate-700 text-slate-400 hover:text-cyan-400 transition-colors"
                  >
                    help
                  </button>
                  <button 
                    onClick={() => setInput('metrics')}
                    className="px-3 py-2 bg-slate-800 rounded-sm hover:bg-slate-700 text-slate-400 hover:text-cyan-400 transition-colors"
                  >
                    metrics
                  </button>
                  <button 
                    onClick={() => setInput('list agents')}
                    className="px-3 py-2 bg-slate-800 rounded-sm hover:bg-slate-700 text-slate-400 hover:text-cyan-400 transition-colors"
                  >
                    list agents
                  </button>
                  <button 
                    onClick={() => setInput('status')}
                    className="px-3 py-2 bg-slate-800 rounded-sm hover:bg-slate-700 text-slate-400 hover:text-cyan-400 transition-colors"
                  >
                    status
                  </button>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                {messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={cn(
                      "chat-message",
                      msg.role === 'user' ? 'user' : 'mother'
                    )}
                    data-testid={`chat-message-${msg.role}`}
                  >
                    <div className="flex items-start gap-2">
                      {msg.role === 'mother' && (
                        <Brain className="w-4 h-4 text-cyan-400 mt-0.5 flex-shrink-0" />
                      )}
                      {msg.role === 'user' && (
                        <Terminal className="w-4 h-4 text-slate-400 mt-0.5 flex-shrink-0" />
                      )}
                      <div className="flex-1 min-w-0">
                        <div className="text-sm whitespace-pre-wrap break-words">
                          {formatMessage(msg.content)}
                        </div>
                        {msg.metadata?.command_type && (
                          <span className="inline-block mt-2 text-[10px] font-mono px-2 py-0.5 bg-cyan-500/10 text-cyan-400 rounded">
                            {msg.metadata.command_type}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
                
                {isLoading && (
                  <div className="chat-message mother">
                    <div className="flex items-center gap-2 text-cyan-400">
                      <Loader2 className="w-4 h-4 animate-spin" />
                      <span className="text-sm font-mono">Processing...</span>
                    </div>
                  </div>
                )}
              </div>
            )}
          </ScrollArea>
        </CardContent>

        {/* Input */}
        <div className="p-4 border-t border-white/5 flex-shrink-0">
          <div className="flex gap-2">
            <Input
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Tapez une commande ou posez une question..."
              className="input-cyber flex-1"
              disabled={isLoading}
              data-testid="chat-input"
            />
            <Button
              onClick={handleSend}
              disabled={!input.trim() || isLoading}
              className="btn-cyber bg-cyan-500 hover:bg-cyan-600 text-black"
              data-testid="send-btn"
            >
              {isLoading ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Send className="w-4 h-4" />
              )}
            </Button>
          </div>
        </div>
      </Card>
    </div>
  );
}
