import React, { useRef, useMemo, useState, useCallback, Suspense } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Stars, Html, Text } from '@react-three/drei';
import * as THREE from 'three';

// Simple Agent Point component
function AgentPoint({ agent, onClick, isSelected }) {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);
  
  const color = useMemo(() => {
    const genRatio = Math.min((agent.generation || 0) / 10, 1);
    return new THREE.Color().setHSL(0.5 + genRatio * 0.3, 0.7, 0.5);
  }, [agent.generation]);
  
  const size = 0.015 + Math.min((agent.energy || 1), 3) * 0.008;
  
  useFrame((state) => {
    if (meshRef.current) {
      const float = Math.sin(state.clock.elapsedTime * 2 + (agent.x || 0) * 10) * 0.005;
      meshRef.current.position.y = (agent.y || 0.5) - 0.5 + float;
      
      if (isSelected || hovered) {
        const pulse = 1 + Math.sin(state.clock.elapsedTime * 5) * 0.2;
        meshRef.current.scale.setScalar(pulse);
      } else {
        meshRef.current.scale.setScalar(1);
      }
    }
  });
  
  return (
    <group>
      <mesh
        ref={meshRef}
        position={[(agent.x || 0.5) - 0.5, (agent.y || 0.5) - 0.5, (agent.z || 0.5) - 0.5]}
        onClick={(e) => { e.stopPropagation(); onClick?.(agent); }}
        onPointerOver={(e) => { e.stopPropagation(); setHovered(true); }}
        onPointerOut={() => setHovered(false)}
      >
        <sphereGeometry args={[size, 12, 12]} />
        <meshBasicMaterial 
          color={color} 
          transparent 
          opacity={hovered || isSelected ? 1 : 0.8}
        />
      </mesh>
      
      {(hovered || isSelected) && (
        <Html
          position={[(agent.x || 0.5) - 0.5, (agent.y || 0.5) - 0.5 + size + 0.03, (agent.z || 0.5) - 0.5]}
          center
          style={{ pointerEvents: 'none' }}
        >
          <div style={{
            background: 'rgba(15, 23, 42, 0.95)',
            color: '#22d3ee',
            padding: '4px 8px',
            borderRadius: '4px',
            fontSize: '11px',
            fontFamily: 'monospace',
            whiteSpace: 'nowrap',
            border: '1px solid rgba(34, 211, 238, 0.3)'
          }}>
            <div>{agent.marker}</div>
            <div style={{ color: '#94a3b8', fontSize: '10px' }}>
              E: {(agent.energy || 0).toFixed(2)} | G: {agent.generation || 0}
            </div>
          </div>
        </Html>
      )}
    </group>
  );
}

// Simple wireframe box for boundaries
function BoundaryBox() {
  const geometry = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
  const edges = useMemo(() => new THREE.EdgesGeometry(geometry), [geometry]);
  
  return (
    <lineSegments geometry={edges}>
      <lineBasicMaterial color="#0891b2" transparent opacity={0.4} />
    </lineSegments>
  );
}

// Simple grid using lines
function SimpleGrid() {
  const lines = useMemo(() => {
    const positions = [];
    const divisions = 10;
    const size = 1;
    const step = size / divisions;
    const half = size / 2;
    
    // Create grid lines
    for (let i = 0; i <= divisions; i++) {
      const pos = -half + i * step;
      // X direction
      positions.push(-half, -half, pos);
      positions.push(half, -half, pos);
      // Z direction  
      positions.push(pos, -half, -half);
      positions.push(pos, -half, half);
    }
    
    return new Float32Array(positions);
  }, []);
  
  return (
    <lineSegments>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={lines.length / 3}
          array={lines}
          itemSize={3}
        />
      </bufferGeometry>
      <lineBasicMaterial color="#164e63" transparent opacity={0.5} />
    </lineSegments>
  );
}

// Auto-rotate camera
function CameraController({ autoRotate }) {
  useFrame(({ camera, clock }) => {
    if (autoRotate) {
      const t = clock.getElapsedTime() * 0.1;
      camera.position.x = Math.sin(t) * 1.5;
      camera.position.z = Math.cos(t) * 1.5;
      camera.lookAt(0, 0, 0);
    }
  });
  return null;
}

// Loading component
function LoadingBox() {
  const meshRef = useRef();
  
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.x = state.clock.elapsedTime;
      meshRef.current.rotation.y = state.clock.elapsedTime * 0.5;
    }
  });
  
  return (
    <mesh ref={meshRef}>
      <boxGeometry args={[0.1, 0.1, 0.1]} />
      <meshBasicMaterial color="#06b6d4" wireframe />
    </mesh>
  );
}

// Main scene content
function Scene({ agents, onSelectAgent, selectedAgentId, autoRotate }) {
  const displayAgents = useMemo(() => agents.slice(0, 80), [agents]);
  
  return (
    <>
      {/* Camera */}
      <perspectiveCamera makeDefault position={[1.2, 0.8, 1.2]} fov={50} />
      <OrbitControls 
        enablePan 
        enableZoom 
        enableRotate
        minDistance={0.5}
        maxDistance={3}
      />
      <CameraController autoRotate={autoRotate} />
      
      {/* Lighting */}
      <ambientLight intensity={0.6} />
      <pointLight position={[2, 2, 2]} intensity={0.5} color="#06b6d4" />
      
      {/* Background */}
      <color attach="background" args={['#030712']} />
      <Stars radius={8} depth={40} count={400} factor={3} />
      
      {/* Universe bounds */}
      <SimpleGrid />
      <BoundaryBox />
      
      {/* Center marker */}
      <mesh position={[0, 0, 0]}>
        <sphereGeometry args={[0.008, 8, 8]} />
        <meshBasicMaterial color="#06b6d4" />
      </mesh>
      
      {/* Agents */}
      {displayAgents.map((agent, idx) => (
        <AgentPoint
          key={agent.id || agent.marker || idx}
          agent={agent}
          onClick={onSelectAgent}
          isSelected={agent.id === selectedAgentId}
        />
      ))}
    </>
  );
}

// Main export component
export function Universe3D({ 
  agents = [], 
  onSelectAgent, 
  selectedAgentId,
  showConnections = true,
  autoRotate = false 
}) {
  const [error, setError] = useState(null);
  
  const handleCreated = useCallback(({ gl }) => {
    try {
      gl.setClearColor('#030712');
    } catch (e) {
      console.warn('WebGL setup warning:', e);
    }
  }, []);
  
  if (error) {
    return (
      <div 
        className="w-full h-full bg-slate-950 rounded-sm flex items-center justify-center"
        data-testid="universe-3d-error"
      >
        <div className="text-center p-8">
          <div className="text-red-400 text-lg mb-2">Erreur WebGL</div>
          <div className="text-slate-500 text-sm mb-4">
            Impossible d'afficher la vue 3D. Vérifiez que WebGL est activé.
          </div>
          <button 
            onClick={() => setError(null)}
            className="px-4 py-2 bg-cyan-500 text-black rounded hover:bg-cyan-400"
          >
            Réessayer
          </button>
        </div>
      </div>
    );
  }
  
  return (
    <div className="w-full h-full bg-slate-950 rounded-sm overflow-hidden" data-testid="universe-3d-canvas">
      <Canvas
        camera={{ position: [1.2, 0.8, 1.2], fov: 50 }}
        gl={{ 
          antialias: true,
          alpha: false,
          powerPreference: 'default',
          failIfMajorPerformanceCaveat: false
        }}
        dpr={[1, 1.5]}
        onCreated={handleCreated}
        onError={(e) => {
          console.error('Canvas error:', e);
          setError(e);
        }}
      >
        <Suspense fallback={<LoadingBox />}>
          <Scene
            agents={agents}
            onSelectAgent={onSelectAgent}
            selectedAgentId={selectedAgentId}
            autoRotate={autoRotate}
          />
        </Suspense>
      </Canvas>
    </div>
  );
}

export default Universe3D;
