import React, { useState, useEffect } from 'react';
import { cn } from '../lib/utils';

// CSS-only animated avatar for Mother AI
export function MotherAIAvatar({ 
  isSpeaking = false, 
  isListening = false, 
  isThinking = false,
  size = 'medium',
  showLabel = true,
  className = ''
}) {
  const dimensions = {
    small: 'w-16 h-16',
    medium: 'w-24 h-24',
    large: 'w-36 h-36',
    full: 'w-full h-full'
  };
  
  // Color based on state
  const color = isListening ? '#f472b6' : isSpeaking ? '#22d3ee' : isThinking ? '#a78bfa' : '#06b6d4';
  const statusText = isListening ? 'Écoute...' : isSpeaking ? 'Parle...' : isThinking ? 'Réflexion...' : 'Prêt';
  
  return (
    <div 
      className={cn("relative flex flex-col items-center justify-center", className)}
      data-testid="mother-ai-avatar"
    >
      <div className={cn("relative", dimensions[size] || dimensions.medium)}>
        {/* Outer glow ring */}
        <div 
          className={cn(
            "absolute inset-0 rounded-full opacity-30 blur-md",
            (isSpeaking || isListening) && "animate-ping"
          )}
          style={{ backgroundColor: color }}
        />
        
        {/* Rotating ring */}
        <div 
          className={cn(
            "absolute inset-2 rounded-full border-2 border-dashed",
            isThinking ? "animate-spin" : "animate-[spin_8s_linear_infinite]"
          )}
          style={{ 
            borderColor: color,
            animationDuration: isThinking ? '2s' : '8s'
          }}
        />
        
        {/* Inner core */}
        <div 
          className={cn(
            "absolute inset-4 rounded-full flex items-center justify-center transition-all duration-300",
            isSpeaking && "scale-110",
            isListening && "scale-105"
          )}
          style={{ 
            background: `radial-gradient(circle at 30% 30%, ${color}80, ${color}40, transparent)`,
            boxShadow: `0 0 20px ${color}60, inset 0 0 20px ${color}40`
          }}
        >
          {/* Pulse core */}
          <div 
            className={cn(
              "w-1/2 h-1/2 rounded-full",
              isSpeaking && "animate-pulse"
            )}
            style={{ 
              backgroundColor: color,
              boxShadow: `0 0 10px ${color}`
            }}
          />
        </div>
        
        {/* Sound waves when speaking */}
        {isSpeaking && (
          <>
            <div className="absolute inset-0 rounded-full border border-cyan-400/50 animate-ping" style={{ animationDuration: '1s' }} />
            <div className="absolute inset-0 rounded-full border border-cyan-400/30 animate-ping" style={{ animationDuration: '1.5s' }} />
          </>
        )}
        
        {/* Listening waves */}
        {isListening && (
          <div className="absolute -inset-2">
            <div className="absolute inset-0 rounded-full border-2 border-pink-400/50 animate-ping" style={{ animationDuration: '2s' }} />
          </div>
        )}
      </div>
      
      {showLabel && (
        <span className={cn(
          "mt-2 text-xs font-mono px-2 py-0.5 rounded transition-colors",
          isSpeaking ? 'text-cyan-400 bg-cyan-500/10' :
          isListening ? 'text-pink-400 bg-pink-500/10' :
          isThinking ? 'text-purple-400 bg-purple-500/10' :
          'text-slate-500'
        )}>
          {statusText}
        </span>
      )}
    </div>
  );
}

// Floating avatar that follows user in the interface
export function FloatingAvatar({ 
  isSpeaking, 
  isListening, 
  isThinking,
  position = 'bottom-right',
  minimized = false,
  onToggle
}) {
  const positionClasses = {
    'top-left': 'top-4 left-4',
    'top-right': 'top-4 right-4',
    'bottom-left': 'bottom-4 left-4',
    'bottom-right': 'bottom-4 right-4'
  };
  
  if (minimized) {
    return (
      <button
        onClick={onToggle}
        className={cn(
          "fixed z-50 w-12 h-12 rounded-full bg-cyan-500/20 border border-cyan-500/30 flex items-center justify-center hover:bg-cyan-500/30 transition-colors",
          positionClasses[position]
        )}
        data-testid="floating-avatar-minimized"
      >
        <div className="w-6 h-6 rounded-full bg-cyan-400 animate-pulse" />
      </button>
    );
  }
  
  return (
    <div 
      className={cn("fixed z-50", positionClasses[position])}
      data-testid="floating-avatar"
    >
      <div className="relative">
        <MotherAIAvatar
          isSpeaking={isSpeaking}
          isListening={isListening}
          isThinking={isThinking}
          size="medium"
          showLabel={true}
        />
        <button
          onClick={onToggle}
          className="absolute -top-1 -right-1 w-5 h-5 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-400 hover:text-white text-xs"
        >
          −
        </button>
      </div>
    </div>
  );
}

export default MotherAIAvatar;
