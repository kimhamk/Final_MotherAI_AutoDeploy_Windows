import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Switch } from '../components/ui/switch';
import { Label } from '../components/ui/label';
import { Mic, MicOff, Volume2, VolumeX, Settings, X, MessageCircle } from 'lucide-react';
import { cn } from '../lib/utils';
import { MotherAIAvatar } from './MotherAIAvatar';

const API_URL = process.env.REACT_APP_BACKEND_URL;

export function ContinuousVoiceMode({ onMessage, onClose, className }) {
  const [isActive, setIsActive] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isThinking, setIsThinking] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [response, setResponse] = useState('');
  const [autoListen, setAutoListen] = useState(true);
  const [currentVoice, setCurrentVoice] = useState('nova');
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const streamRef = useRef(null);
  const silenceTimeoutRef = useRef(null);
  const audioQueueRef = useRef([]);
  const isPlayingRef = useRef(false);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopListening();
      if (silenceTimeoutRef.current) clearTimeout(silenceTimeoutRef.current);
    };
  }, []);

  // Start continuous listening mode
  const startContinuousMode = async () => {
    setIsActive(true);
    await startListening();
  };

  // Stop continuous mode
  const stopContinuousMode = () => {
    setIsActive(false);
    stopListening();
  };

  // Start recording
  const startListening = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      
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
        if (audioBlob.size > 1000) { // Only process if there's actual audio
          await processAudio(audioBlob);
        }
      };
      
      mediaRecorder.start();
      setIsListening(true);
      
      // Auto-stop after silence (3 seconds)
      silenceTimeoutRef.current = setTimeout(() => {
        if (isListening && mediaRecorderRef.current?.state === 'recording') {
          stopListening();
        }
      }, 5000);
      
    } catch (error) {
      console.error('Microphone error:', error);
    }
  };

  // Stop recording
  const stopListening = () => {
    if (silenceTimeoutRef.current) {
      clearTimeout(silenceTimeoutRef.current);
    }
    
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
    }
    setIsListening(false);
  };

  // Process recorded audio
  const processAudio = async (audioBlob) => {
    setIsThinking(true);
    
    try {
      // Convert to base64
      const reader = new FileReader();
      const base64Promise = new Promise((resolve) => {
        reader.onloadend = () => resolve(reader.result.split(',')[1]);
        reader.readAsDataURL(audioBlob);
      });
      
      const base64Audio = await base64Promise;
      
      // Speech to text
      const sttResponse = await fetch(`${API_URL}/api/voice/stt`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ audio_base64: base64Audio, language: 'fr' })
      });
      
      if (!sttResponse.ok) {
        throw new Error('STT failed');
      }
      
      const sttData = await sttResponse.json();
      const userText = sttData.text;
      
      if (!userText || userText.trim().length < 2) {
        setIsThinking(false);
        if (isActive && autoListen) startListening();
        return;
      }
      
      setTranscript(userText);
      onMessage?.({ role: 'user', content: userText });
      
      // Send to Mother AI
      const chatResponse = await fetch(`${API_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userText, session_id: 'voice_continuous' })
      });
      
      const chatData = await chatResponse.json();
      const aiResponse = chatData.reply;
      
      setResponse(aiResponse);
      onMessage?.({ role: 'mother', content: aiResponse });
      
      setIsThinking(false);
      
      // Speak response
      await speakResponse(aiResponse);
      
    } catch (error) {
      console.error('Processing error:', error);
      setIsThinking(false);
      if (isActive && autoListen) startListening();
    }
  };

  // Text to speech
  const speakResponse = async (text) => {
    setIsSpeaking(true);
    
    try {
      // Limit text length
      const textToSpeak = text.slice(0, 800);
      
      const response = await fetch(`${API_URL}/api/voice/tts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: textToSpeak, voice: currentVoice })
      });
      
      if (!response.ok) throw new Error('TTS failed');
      
      const data = await response.json();
      
      if (data.audio_base64) {
        const audio = new Audio(`data:audio/mp3;base64,${data.audio_base64}`);
        
        audio.onended = () => {
          setIsSpeaking(false);
          // Auto-restart listening after speaking
          if (isActive && autoListen) {
            setTimeout(() => startListening(), 500);
          }
        };
        
        audio.onerror = () => {
          setIsSpeaking(false);
          if (isActive && autoListen) startListening();
        };
        
        await audio.play();
      }
    } catch (error) {
      console.error('TTS error:', error);
      setIsSpeaking(false);
      if (isActive && autoListen) startListening();
    }
  };

  return (
    <Card className={cn("card-cyber", className)} data-testid="continuous-voice-mode">
      <CardHeader className="border-b border-white/5 pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm font-rajdhani text-cyan-400 uppercase flex items-center gap-2">
            <MessageCircle className="w-4 h-4" />
            Mode Conversation Continue
          </CardTitle>
          <Button variant="ghost" size="sm" onClick={onClose} className="text-slate-500 hover:text-white">
            <X className="w-4 h-4" />
          </Button>
        </div>
      </CardHeader>
      
      <CardContent className="p-4 space-y-4">
        {/* Avatar */}
        <div className="flex justify-center">
          <MotherAIAvatar
            isSpeaking={isSpeaking}
            isListening={isListening}
            isThinking={isThinking}
            size="large"
          />
        </div>
        
        {/* Status */}
        <div className="text-center">
          <p className={cn(
            "text-sm font-mono",
            isListening ? "text-pink-400" :
            isSpeaking ? "text-cyan-400" :
            isThinking ? "text-purple-400" :
            "text-slate-500"
          )}>
            {isListening ? "🎤 J'écoute..." :
             isSpeaking ? "🔊 Je parle..." :
             isThinking ? "🧠 Je réfléchis..." :
             isActive ? "⏳ En attente..." : "Mode inactif"}
          </p>
        </div>
        
        {/* Transcript */}
        {transcript && (
          <div className="p-2 bg-slate-900/50 rounded text-xs font-mono">
            <span className="text-slate-500">Vous:</span>{' '}
            <span className="text-white">{transcript}</span>
          </div>
        )}
        
        {/* Response */}
        {response && (
          <div className="p-2 bg-cyan-500/10 rounded text-xs font-mono">
            <span className="text-cyan-500">Mother AI:</span>{' '}
            <span className="text-slate-300">{response.slice(0, 200)}...</span>
          </div>
        )}
        
        {/* Controls */}
        <div className="flex items-center justify-between pt-2 border-t border-white/5">
          <div className="flex items-center gap-2">
            <Switch
              id="auto-listen"
              checked={autoListen}
              onCheckedChange={setAutoListen}
            />
            <Label htmlFor="auto-listen" className="text-xs text-slate-400">
              Écoute auto
            </Label>
          </div>
          
          <Button
            onClick={isActive ? stopContinuousMode : startContinuousMode}
            className={cn(
              "px-4",
              isActive 
                ? "bg-red-500 hover:bg-red-600" 
                : "bg-cyan-500 hover:bg-cyan-600 text-black"
            )}
            data-testid="voice-mode-toggle"
          >
            {isActive ? (
              <>
                <MicOff className="w-4 h-4 mr-2" />
                Arrêter
              </>
            ) : (
              <>
                <Mic className="w-4 h-4 mr-2" />
                Démarrer
              </>
            )}
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}

export default ContinuousVoiceMode;
