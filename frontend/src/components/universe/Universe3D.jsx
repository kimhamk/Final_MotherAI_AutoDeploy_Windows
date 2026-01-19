import React, { useRef, useMemo, useState, useCallback, Suspense } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, PerspectiveCamera, Stars, Html } from '@react-three/drei';
import * as THREE from 'three';

// Simplified Agent sphere component - optimized for performance
function AgentSphere({ agent, onClick, isSelected }) {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);
  
  // Memoize color calculation
  const color = useMemo(() => {
    const genRatio = Math.min((agent.generation || 0) / 10, 1);
    const hue = 180 + genRatio * 100;
    const saturation = 70 + Math.min((agent.energy || 0), 3) * 10;
    const lightness = 40 + Math.min((agent.energy || 0), 3) * 10;
    return new THREE.Color(`hsl(${hue}, ${saturation}%, ${lightness}%)`);
  }, [agent.generation, agent.energy]);
  
  // Size based on energy - simplified
  const size = useMemo(() => {
    return 0.02 + Math.min((agent.energy || 0), 3) * 0.01;
  }, [agent.energy]);
  
  // Simple animation
  useFrame((state) => {
    if (meshRef.current) {
      // Gentle floating effect
      const y = (agent.y || 0.5) + Math.sin(state.clock.elapsedTime * 2 + (agent.x || 0) * 10) * 0.008;
      meshRef.current.position.y = y - 0.5;
      
      // Pulse if selected
      if (isSelected || hovered) {
        const scale = 1 + Math.sin(state.clock.elapsedTime * 4) * 0.15;
        meshRef.current.scale.setScalar(scale);
      } else {
        meshRef.current.scale.setScalar(1);
      }
    }
  });
  
  return (
    <mesh
      ref={meshRef}
      position={[(agent.x || 0.5) - 0.5, (agent.y || 0.5) - 0.5, (agent.z || 0.5) - 0.5]}
      onClick={(e) => { e.stopPropagation(); onClick?.(agent); }}
      onPointerOver={(e) => { e.stopPropagation(); setHovered(true); }}
      onPointerOut={() => setHovered(false)}
    >
      <sphereGeometry args={[size, 12, 12]} />
      <meshStandardMaterial
        color={color}
        emissive={color}
        emissiveIntensity={hovered || isSelected ? 0.6 : 0.2}
        transparent
        opacity={0.85}
      />
      {(hovered || isSelected) && (
        <Html position={[0, size + 0.04, 0]} center distanceFactor={2}>
          <div className="bg-slate-900/90 text-cyan-400 text-xs px-2 py-1 rounded font-mono whitespace-nowrap border border-cyan-500/30 pointer-events-none">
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

// Simple grid for universe boundaries
function UniverseGrid() {
  return (
    <group>
      {/* Bottom grid */}
      <gridHelper 
        args={[1, 10, '#164e63', '#0c4a5e']} 
        position={[0, -0.5, 0]}
      />
      {/* Boundary box - simple lines */}
      <lineSegments>
        <edgesGeometry args={[new THREE.BoxGeometry(1, 1, 1)]} />
        <lineBasicMaterial color="#0891b2" transparent opacity={0.4} />
      </lineSegments>
    </group>
  );
}

// Auto-rotating camera component
function AutoRotateCamera({ enabled }) {
  const { camera } = useThree();
  
  useFrame(({ clock }) => {
    if (enabled) {
      const t = clock.getElapsedTime() * 0.08;
      camera.position.x = Math.sin(t) * 1.6;
      camera.position.z = Math.cos(t) * 1.6;
      camera.lookAt(0, 0, 0);
    }
  });
  
  return null;
}

// Loading fallback
function LoadingFallback() {
  return (
    <mesh>
      <boxGeometry args={[0.2, 0.2, 0.2]} />
      <meshBasicMaterial color="#0891b2" wireframe />
    </mesh>
  );
}

// Scene content - separated for Suspense
function SceneContent({ agents, onSelectAgent, selectedAgentId, showConnections, autoRotate }) {
  // Limit agents for performance
  const displayAgents = useMemo(() => {
    return agents.slice(0, 100);
  }, [agents]);
  
  return (
    <>
      <PerspectiveCamera makeDefault position={[1.2, 0.9, 1.2]} fov={50} />
      <OrbitControls 
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        minDistance={0.5}
        maxDistance={4}
        dampingFactor={0.05}
        enableDamping
      />
      <AutoRotateCamera enabled={autoRotate} />
      
      {/* Lighting - simplified */}
      <ambientLight intensity={0.4} />
      <pointLight position={[2, 2, 2]} intensity={0.6} color="#06b6d4" />
      <pointLight position={[-2, -1, -2]} intensity={0.3} color="#8b5cf6" />
      
      {/* Background */}
      <color attach="background" args={['#030712']} />
      <Stars radius={10} depth={50} count={500} factor={3} saturation={0} fade speed={0.5} />
      
      {/* Universe container */}
      <group>
        <UniverseGrid />
        
        {/* Agents */}
        {displayAgents.map((agent) => (
          <AgentSphere
            key={agent.id || agent.marker}
            agent={agent}
            onClick={onSelectAgent}
            isSelected={agent.id === selectedAgentId}
          />
        ))}
        
        {/* Center indicator */}
        <mesh position={[0, 0, 0]}>
          <sphereGeometry args={[0.008, 8, 8]} />
          <meshBasicMaterial color="#06b6d4" />
        </mesh>
      </group>
    </>
  );
}

// Main 3D Universe component
export function Universe3D({ 
  agents = [], 
  onSelectAgent, 
  selectedAgentId,
  showConnections = true,
  autoRotate = false 
}) {
  const [hasError, setHasError] = useState(false);
  
  // Error boundary for WebGL issues
  const handleError = useCallback((error) => {
    console.error('WebGL/Three.js error:', error);
    setHasError(true);
  }, []);
  
  if (hasError) {
    return (
      <div className="w-full h-full bg-slate-950 rounded-sm overflow-hidden flex items-center justify-center">
        <div className="text-center p-8">
          <div className="text-red-400 text-lg mb-2">WebGL Error</div>
          <div className="text-slate-500 text-sm">
            Unable to render 3D view. Please check your browser's WebGL support.
          </div>
          <button 
            onClick={() => setHasError(false)}
            className="mt-4 px-4 py-2 bg-cyan-500 text-black rounded hover:bg-cyan-400"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }
  
  return (
    <div className="w-full h-full bg-slate-950 rounded-sm overflow-hidden" data-testid="universe-3d-canvas">
      <Canvas
        gl={{ 
          antialias: true,
          alpha: false,
          powerPreference: 'default',
          failIfMajorPerformanceCaveat: false
        }}
        dpr={[1, 1.5]}
        onError={handleError}
        onCreated={({ gl }) => {
          gl.setClearColor('#030712');
        }}
      >
        <Suspense fallback={<LoadingFallback />}>
          <SceneContent
            agents={agents}
            onSelectAgent={onSelectAgent}
            selectedAgentId={selectedAgentId}
            showConnections={showConnections}
            autoRotate={autoRotate}
          />
        </Suspense>
      </Canvas>
    </div>
  );
}

export default Universe3D;
