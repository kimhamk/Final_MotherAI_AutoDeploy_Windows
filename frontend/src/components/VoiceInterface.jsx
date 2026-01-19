import React, { useState, useRef, useCallback, useEffect } from 'react';
import { Button } from '../components/ui/button';
import { Card, CardContent } from '../components/ui/card';
import { Mic, MicOff, Volume2, VolumeX, Loader2, Settings } from 'lucide-react';
import { cn } from '../lib/utils';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Available voices configuration
const VOICE_OPTIONS = {
  nova: { name: 'Nova', description: 'Énergique, dynamique' },
  alloy: { name: 'Alloy', description: 'Neutre, équilibré' },
  echo: { name: 'Echo', description: 'Calme, fluide' },
  fable: { name: 'Fable', description: 'Expressif, narratif' },
  onyx: { name: 'Onyx', description: 'Profond, autoritaire' },
  shimmer: { name: 'Shimmer', description: 'Brillant, joyeux' },
};

export function VoiceInterface({ onTranscription, onSpeakComplete, className }) {
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [audioEnabled, setAudioEnabled] = useState(true);
  const [currentVoice, setCurrentVoice] = useState('nova');
  const [showSettings, setShowSettings] = useState(false);
  const [visualizerLevel, setVisualizerLevel] = useState(0);
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const audioContextRef = useRef(null);
  const analyserRef = useRef(null);
  const streamRef = useRef(null);
  const animationRef = useRef(null);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopListening();
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, []);

  // Audio visualization
  const updateVisualizer = useCallback(() => {
    if (analyserRef.current && isListening) {
      const dataArray = new Uint8Array(analyserRef.current.frequencyBinCount);
      analyserRef.current.getByteFrequencyData(dataArray);
      const average = dataArray.reduce((a, b) => a + b) / dataArray.length;
      setVisualizerLevel(average / 255);
      animationRef.current = requestAnimationFrame(updateVisualizer);
    }
  }, [isListening]);

  const startListening = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      
      // Setup audio context for visualization
      audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)();
      analyserRef.current = audioContextRef.current.createAnalyser();
      const source = audioContextRef.current.createMediaStreamSource(stream);
      source.connect(analyserRef.current);
      analyserRef.current.fftSize = 256;
      
      // Setup MediaRecorder
      const mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];
      
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };
      
      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        await processAudio(audioBlob);
      };
      
      mediaRecorder.start();
      setIsListening(true);
      updateVisualizer();
      
    } catch (error) {
      console.error('Microphone error:', error);
    }
  };

  const stopListening = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
    }
    if (audioContextRef.current) {
      audioContextRef.current.close();
    }
    if (animationRef.current) {
      cancelAnimationFrame(animationRef.current);
    }
    setIsListening(false);
    setVisualizerLevel(0);
  };

  const processAudio = async (audioBlob) => {
    setIsProcessing(true);
    try {
      // Convert blob to base64
      const reader = new FileReader();
      reader.readAsDataURL(audioBlob);
      
      reader.onloadend = async () => {
        const base64Audio = reader.result.split(',')[1];
        
        // Send to STT API
        const response = await fetch(`${API_URL}/api/voice/stt`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ audio_base64: base64Audio, language: 'fr' })
        });
        
        if (response.ok) {
          const data = await response.json();
          if (data.text && onTranscription) {
            onTranscription(data.text);
          }
        }
        setIsProcessing(false);
      };
    } catch (error) {
      console.error('STT error:', error);
      setIsProcessing(false);
    }
  };

  const speak = async (text) => {
    if (!audioEnabled || !text) return;
    
    setIsSpeaking(true);
    try {
      const response = await fetch(`${API_URL}/api/voice/tts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, voice: currentVoice, speed: 1.0 })
      });
      
      if (response.ok) {
        const data = await response.json();
        if (data.audio_base64) {
          const audio = new Audio(`data:audio/mp3;base64,${data.audio_base64}`);
          audio.onended = () => {
            setIsSpeaking(false);
            if (onSpeakComplete) onSpeakComplete();
          };
          audio.onerror = () => setIsSpeaking(false);
          await audio.play();
        }
      } else {
        setIsSpeaking(false);
      }
    } catch (error) {
      console.error('TTS error:', error);
      setIsSpeaking(false);
    }
  };

  // Expose speak function via ref or callback
  useEffect(() => {
    window.motherAISpeak = speak;
    return () => { delete window.motherAISpeak; };
  }, [currentVoice, audioEnabled]);

  return (
    <div className={cn("relative", className)} data-testid="voice-interface">
      {/* Main Voice Button */}
      <div className="flex items-center gap-3">
        {/* Microphone Button */}
        <Button
          onClick={isListening ? stopListening : startListening}
          disabled={isProcessing || isSpeaking}
          className={cn(
            "relative w-14 h-14 rounded-full transition-all duration-300",
            isListening 
              ? "bg-red-500 hover:bg-red-600 animate-pulse" 
              : "bg-cyan-500 hover:bg-cyan-600",
            "shadow-lg shadow-cyan-500/25"
          )}
          data-testid="voice-mic-btn"
        >
          {isProcessing ? (
            <Loader2 className="w-6 h-6 animate-spin" />
          ) : isListening ? (
            <MicOff className="w-6 h-6" />
          ) : (
            <Mic className="w-6 h-6" />
          )}
          
          {/* Visualizer Ring */}
          {isListening && (
            <div 
              className="absolute inset-0 rounded-full border-4 border-cyan-400 animate-ping"
              style={{ 
                opacity: visualizerLevel,
                transform: `scale(${1 + visualizerLevel * 0.3})`
              }}
            />
          )}
        </Button>
        
        {/* Audio Toggle */}
        <Button
          variant="ghost"
          size="sm"
          onClick={() => setAudioEnabled(!audioEnabled)}
          className={cn(
            "rounded-full",
            audioEnabled ? "text-cyan-400" : "text-slate-500"
          )}
          data-testid="voice-audio-toggle"
        >
          {audioEnabled ? <Volume2 className="w-5 h-5" /> : <VolumeX className="w-5 h-5" />}
        </Button>
        
        {/* Settings Toggle */}
        <Button
          variant="ghost"
          size="sm"
          onClick={() => setShowSettings(!showSettings)}
          className="rounded-full text-slate-400 hover:text-cyan-400"
          data-testid="voice-settings-btn"
        >
          <Settings className="w-5 h-5" />
        </Button>
        
        {/* Speaking Indicator */}
        {isSpeaking && (
          <div className="flex items-center gap-2 text-cyan-400 text-sm">
            <div className="flex gap-1">
              <span className="w-1 h-4 bg-cyan-400 rounded animate-pulse" style={{ animationDelay: '0ms' }} />
              <span className="w-1 h-4 bg-cyan-400 rounded animate-pulse" style={{ animationDelay: '150ms' }} />
              <span className="w-1 h-4 bg-cyan-400 rounded animate-pulse" style={{ animationDelay: '300ms' }} />
            </div>
            <span className="font-mono text-xs">Speaking...</span>
          </div>
        )}
      </div>
      
      {/* Settings Panel */}
      {showSettings && (
        <Card className="absolute top-16 left-0 z-50 w-64 bg-slate-900/95 border-cyan-500/30">
          <CardContent className="p-4 space-y-4">
            <div className="text-xs text-slate-400 uppercase font-mono">Voice Selection</div>
            <div className="grid grid-cols-2 gap-2">
              {Object.entries(VOICE_OPTIONS).map(([key, value]) => (
                <button
                  key={key}
                  onClick={() => setCurrentVoice(key)}
                  className={cn(
                    "px-2 py-1.5 rounded text-xs transition-colors",
                    currentVoice === key
                      ? "bg-cyan-500 text-black"
                      : "bg-slate-800 text-slate-400 hover:bg-slate-700"
                  )}
                >
                  {value.name}
                </button>
              ))}
            </div>
            <div className="text-[10px] text-slate-500">
              {VOICE_OPTIONS[currentVoice]?.description}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

export default VoiceInterface;
