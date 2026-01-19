import React, { useRef, useState, useEffect, useMemo } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { Sphere, MeshDistortMaterial, Float, Text } from '@react-three/drei';
import * as THREE from 'three';

// Mother AI Avatar Core - Animated sphere representing AI consciousness
function AvatarCore({ isSpeaking, isListening, isThinking }) {
  const meshRef = useRef();
  const glowRef = useRef();
  
  // Dynamic animation based on state
  useFrame((state) => {
    if (!meshRef.current) return;
    
    const t = state.clock.elapsedTime;
    
    // Base rotation
    meshRef.current.rotation.y = t * 0.2;
    meshRef.current.rotation.x = Math.sin(t * 0.3) * 0.1;
    
    // Scale breathing
    let scale = 1;
    if (isSpeaking) {
      scale = 1 + Math.sin(t * 8) * 0.08 + Math.sin(t * 12) * 0.04;
    } else if (isListening) {
      scale = 1 + Math.sin(t * 3) * 0.05;
    } else if (isThinking) {
      scale = 1 + Math.sin(t * 2) * 0.03;
    } else {
      scale = 1 + Math.sin(t * 1.5) * 0.02;
    }
    meshRef.current.scale.setScalar(scale);
    
    // Glow intensity
    if (glowRef.current) {
      const intensity = isSpeaking ? 0.8 : isListening ? 0.6 : isThinking ? 0.5 : 0.3;
      glowRef.current.material.opacity = intensity + Math.sin(t * 4) * 0.1;
    }
  });
  
  // Color based on state
  const color = useMemo(() => {
    if (isSpeaking) return '#22d3ee'; // Cyan when speaking
    if (isListening) return '#f472b6'; // Pink when listening
    if (isThinking) return '#a78bfa'; // Purple when thinking
    return '#06b6d4'; // Default cyan
  }, [isSpeaking, isListening, isThinking]);
  
  return (
    <group>
      {/* Main sphere */}
      <Float speed={2} rotationIntensity={0.5} floatIntensity={0.5}>
        <mesh ref={meshRef}>
          <sphereGeometry args={[0.5, 64, 64]} />
          <MeshDistortMaterial
            color={color}
            emissive={color}
            emissiveIntensity={0.4}
            distort={isSpeaking ? 0.4 : isListening ? 0.3 : 0.2}
            speed={isSpeaking ? 4 : 2}
            roughness={0.2}
            metalness={0.8}
          />
        </mesh>
      </Float>
      
      {/* Outer glow */}
      <mesh ref={glowRef} scale={1.2}>
        <sphereGeometry args={[0.5, 32, 32]} />
        <meshBasicMaterial
          color={color}
          transparent
          opacity={0.3}
          side={THREE.BackSide}
        />
      </mesh>
      
      {/* Particle rings */}
      <ParticleRings color={color} active={isSpeaking || isListening} />
    </group>
  );
}

// Animated particle rings around the avatar
function ParticleRings({ color, active }) {
  const ringRef = useRef();
  
  useFrame((state) => {
    if (ringRef.current) {
      ringRef.current.rotation.z = state.clock.elapsedTime * 0.5;
      ringRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.3) * 0.2;
    }
  });
  
  if (!active) return null;
  
  return (
    <group ref={ringRef}>
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[0.8, 0.02, 8, 64]} />
        <meshBasicMaterial color={color} transparent opacity={0.5} />
      </mesh>
      <mesh rotation={[Math.PI / 3, 0, 0]}>
        <torusGeometry args={[0.9, 0.015, 8, 64]} />
        <meshBasicMaterial color={color} transparent opacity={0.3} />
      </mesh>
    </group>
  );
}

// Main Avatar Component
export function MotherAIAvatar({ 
  isSpeaking = false, 
  isListening = false, 
  isThinking = false,
  size = 'medium',
  showLabel = true,
  className = ''
}) {
  const dimensions = {
    small: { width: 80, height: 80 },
    medium: { width: 120, height: 120 },
    large: { width: 200, height: 200 },
    full: { width: '100%', height: '100%' }
  };
  
  const dim = dimensions[size] || dimensions.medium;
  
  // Status text
  const statusText = isListening ? 'Écoute...' : isSpeaking ? 'Parle...' : isThinking ? 'Réflexion...' : 'Prêt';
  
  return (
    <div 
      className={`relative ${className}`}
      style={{ width: dim.width, height: dim.height }}
      data-testid="mother-ai-avatar"
    >
      <Canvas
        camera={{ position: [0, 0, 2], fov: 50 }}
        gl={{ antialias: true, alpha: true }}
        style={{ background: 'transparent' }}
      >
        <ambientLight intensity={0.5} />
        <pointLight position={[2, 2, 2]} intensity={0.8} color="#22d3ee" />
        <pointLight position={[-2, -1, 1]} intensity={0.4} color="#a78bfa" />
        
        <AvatarCore 
          isSpeaking={isSpeaking} 
          isListening={isListening}
          isThinking={isThinking}
        />
      </Canvas>
      
      {showLabel && (
        <div className="absolute bottom-0 left-0 right-0 text-center">
          <span className={`text-xs font-mono px-2 py-0.5 rounded ${
            isSpeaking ? 'text-cyan-400 bg-cyan-500/10' :
            isListening ? 'text-pink-400 bg-pink-500/10' :
            isThinking ? 'text-purple-400 bg-purple-500/10' :
            'text-slate-500'
          }`}>
            {statusText}
          </span>
        </div>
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
        className={`fixed ${positionClasses[position]} z-50 w-12 h-12 rounded-full bg-cyan-500/20 border border-cyan-500/30 flex items-center justify-center hover:bg-cyan-500/30 transition-colors`}
        data-testid="floating-avatar-minimized"
      >
        <div className="w-6 h-6 rounded-full bg-cyan-400 animate-pulse" />
      </button>
    );
  }
  
  return (
    <div 
      className={`fixed ${positionClasses[position]} z-50`}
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
