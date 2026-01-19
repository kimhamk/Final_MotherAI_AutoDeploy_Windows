import React, { useRef, useMemo, useState, useCallback } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, PerspectiveCamera, Stars, Html, Line } from '@react-three/drei';
import * as THREE from 'three';

// Agent sphere component
function AgentSphere({ agent, onClick, isSelected }) {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);
  
  // Color based on generation and energy
  const color = useMemo(() => {
    const genRatio = Math.min((agent.generation || 0) / 10, 1);
    const hue = 180 + genRatio * 100; // cyan to purple
    const saturation = 70 + (agent.energy || 0) * 10;
    const lightness = 40 + (agent.energy || 0) * 10;
    return new THREE.Color(`hsl(${hue}, ${saturation}%, ${lightness}%)`);
  }, [agent.generation, agent.energy]);
  
  // Size based on energy
  const size = useMemo(() => {
    return 0.015 + Math.min((agent.energy || 0), 3) * 0.008;
  }, [agent.energy]);
  
  // Animate
  useFrame((state) => {
    if (meshRef.current) {
      // Gentle floating animation
      meshRef.current.position.y = (agent.y || 0.5) + Math.sin(state.clock.elapsedTime * 2 + agent.x * 10) * 0.005;
      
      // Pulse if selected or hovered
      if (isSelected || hovered) {
        const pulse = 1 + Math.sin(state.clock.elapsedTime * 4) * 0.2;
        meshRef.current.scale.setScalar(pulse);
      } else {
        meshRef.current.scale.setScalar(1);
      }
    }
  });
  
  return (
    <mesh
      ref={meshRef}
      position={[(agent.x || 0.5) - 0.5, (agent.y || 0.5) - 0.5, (agent.z || 0.5) - 0.5]}
      onClick={() => onClick?.(agent)}
      onPointerOver={() => setHovered(true)}
      onPointerOut={() => setHovered(false)}
    >
      <sphereGeometry args={[size, 16, 16]} />
      <meshStandardMaterial
        color={color}
        emissive={color}
        emissiveIntensity={hovered || isSelected ? 0.8 : 0.3}
        transparent
        opacity={0.9}
      />
      {(hovered || isSelected) && (
        <Html position={[0, size + 0.03, 0]} center>
          <div className="bg-slate-900/90 text-cyan-400 text-xs px-2 py-1 rounded font-mono whitespace-nowrap border border-cyan-500/30">
            {agent.marker}
            <div className="text-[10px] text-slate-400">
              E: {(agent.energy || 0).toFixed(2)} | G: {agent.generation || 0}
            </div>
          </div>
        </Html>
      )}
    </mesh>
  );
}

// Grid lines for the universe boundaries
function UniverseGrid() {
  const gridSize = 0.5;
  const gridColor = new THREE.Color('#164e63');
  
  return (
    <group>
      {/* Bottom grid */}
      <gridHelper 
        args={[1, 20, gridColor, gridColor]} 
        position={[0, -gridSize, 0]}
        rotation={[0, 0, 0]}
      />
      {/* Back grid */}
      <gridHelper 
        args={[1, 20, gridColor, gridColor]} 
        position={[0, 0, -gridSize]}
        rotation={[Math.PI / 2, 0, 0]}
      />
      {/* Left grid */}
      <gridHelper 
        args={[1, 20, gridColor, gridColor]} 
        position={[-gridSize, 0, 0]}
        rotation={[0, 0, Math.PI / 2]}
      />
      
      {/* Boundary box */}
      <lineSegments>
        <edgesGeometry args={[new THREE.BoxGeometry(1, 1, 1)]} />
        <lineBasicMaterial color="#0891b2" opacity={0.3} transparent />
      </lineSegments>
    </group>
  );
}

// Energy flow lines between nearby agents
function EnergyConnections({ agents }) {
  const connections = useMemo(() => {
    if (!agents || agents.length < 2) return [];
    
    const lines = [];
    const threshold = 0.15; // Distance threshold for connections
    
    // Only process first 50 agents for performance
    const limitedAgents = agents.slice(0, 50);
    
    for (let i = 0; i < limitedAgents.length; i++) {
      for (let j = i + 1; j < limitedAgents.length; j++) {
        const a = limitedAgents[i];
        const b = limitedAgents[j];
        
        const dx = (a.x || 0.5) - (b.x || 0.5);
        const dy = (a.y || 0.5) - (b.y || 0.5);
        const dz = (a.z || 0.5) - (b.z || 0.5);
        const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
        
        if (dist < threshold) {
          lines.push({
            start: [(a.x || 0.5) - 0.5, (a.y || 0.5) - 0.5, (a.z || 0.5) - 0.5],
            end: [(b.x || 0.5) - 0.5, (b.y || 0.5) - 0.5, (b.z || 0.5) - 0.5],
            opacity: 1 - dist / threshold
          });
        }
      }
    }
    
    return lines;
  }, [agents]);
  
  return (
    <group>
      {connections.map((conn, i) => (
        <Line
          key={i}
          points={[conn.start, conn.end]}
          color="#0891b2"
          lineWidth={1}
          opacity={conn.opacity * 0.3}
          transparent
        />
      ))}
    </group>
  );
}

// Auto-rotating camera
function AutoRotateCamera({ enabled }) {
  const { camera } = useThree();
  
  useFrame(({ clock }) => {
    if (enabled) {
      const t = clock.getElapsedTime() * 0.1;
      camera.position.x = Math.sin(t) * 1.5;
      camera.position.z = Math.cos(t) * 1.5;
      camera.lookAt(0, 0, 0);
    }
  });
  
  return null;
}

// Main 3D Universe component
export function Universe3D({ 
  agents = [], 
  onSelectAgent, 
  selectedAgentId,
  showConnections = true,
  autoRotate = false 
}) {
  return (
    <div className="w-full h-full bg-slate-950 rounded-sm overflow-hidden">
      <Canvas>
        <PerspectiveCamera makeDefault position={[1, 0.8, 1]} fov={50} />
        <OrbitControls 
          enablePan={true}
          enableZoom={true}
          enableRotate={true}
          minDistance={0.5}
          maxDistance={3}
        />
        <AutoRotateCamera enabled={autoRotate} />
        
        {/* Lighting */}
        <ambientLight intensity={0.3} />
        <pointLight position={[2, 2, 2]} intensity={0.5} color="#06b6d4" />
        <pointLight position={[-2, -2, -2]} intensity={0.3} color="#8b5cf6" />
        
        {/* Background */}
        <color attach="background" args={['#030712']} />
        <Stars radius={5} depth={50} count={1000} factor={2} saturation={0} />
        
        {/* Universe */}
        <group>
          <UniverseGrid />
          
          {/* Energy connections */}
          {showConnections && <EnergyConnections agents={agents} />}
          
          {/* Agents */}
          {agents.map((agent) => (
            <AgentSphere
              key={agent.id}
              agent={agent}
              onClick={onSelectAgent}
              isSelected={agent.id === selectedAgentId}
            />
          ))}
        </group>
        
        {/* Center indicator */}
        <mesh position={[0, 0, 0]}>
          <sphereGeometry args={[0.005, 16, 16]} />
          <meshBasicMaterial color="#06b6d4" />
        </mesh>
      </Canvas>
    </div>
  );
}

export default Universe3D;
