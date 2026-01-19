import React, { useRef, useMemo, useState, useEffect } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, Stars } from '@react-three/drei';
import * as THREE from 'three';

// Very simple agent visualization
function AgentMesh({ position, color, size, onPointerOver, onPointerOut, onClick }) {
  const meshRef = useRef();
  
  useFrame((state) => {
    if (meshRef.current) {
      // Simple breathing animation
      const scale = 1 + Math.sin(state.clock.elapsedTime * 3 + position[0] * 10) * 0.1;
      meshRef.current.scale.setScalar(scale);
    }
  });
  
  return (
    <mesh
      ref={meshRef}
      position={position}
      onClick={onClick}
      onPointerOver={onPointerOver}
      onPointerOut={onPointerOut}
    >
      <sphereGeometry args={[size, 10, 10]} />
      <meshBasicMaterial color={color} transparent opacity={0.85} />
    </mesh>
  );
}

// Boundary wireframe
function WireframeBox() {
  return (
    <mesh>
      <boxGeometry args={[1, 1, 1]} />
      <meshBasicMaterial color="#0891b2" wireframe transparent opacity={0.3} />
    </mesh>
  );
}

// Simple floor grid using a plane
function FloorGrid() {
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.5, 0]}>
      <planeGeometry args={[1, 1, 10, 10]} />
      <meshBasicMaterial color="#164e63" wireframe transparent opacity={0.4} />
    </mesh>
  );
}

// Camera controller
function CameraRig({ autoRotate }) {
  const { camera } = useThree();
  
  useFrame(({ clock }) => {
    if (autoRotate) {
      const t = clock.getElapsedTime() * 0.08;
      camera.position.x = Math.sin(t) * 1.5;
      camera.position.z = Math.cos(t) * 1.5;
      camera.position.y = 0.8;
      camera.lookAt(0, 0, 0);
    }
  });
  
  return null;
}

// Info overlay for selected agent
function AgentInfo({ agent }) {
  if (!agent) return null;
  
  return (
    <div 
      className="absolute top-4 right-4 bg-slate-900/95 p-4 rounded-lg border border-cyan-500/30 text-sm font-mono"
      style={{ zIndex: 100 }}
    >
      <div className="text-cyan-400 font-bold mb-2">{agent.marker}</div>
      <div className="space-y-1 text-slate-400">
        <div>Énergie: <span className="text-amber-400">{(agent.energy || 0).toFixed(2)}</span></div>
        <div>Génération: <span className="text-purple-400">{agent.generation || 0}</span></div>
        <div className="text-xs text-slate-500 mt-2">
          Pos: ({(agent.x || 0).toFixed(3)}, {(agent.y || 0).toFixed(3)}, {(agent.z || 0).toFixed(3)})
        </div>
      </div>
    </div>
  );
}

// Main scene
function UniverseScene({ agents, onSelect, selectedId, autoRotate }) {
  const [hoveredId, setHoveredId] = useState(null);
  
  // Convert agents to 3D positions and colors
  const agentData = useMemo(() => {
    return agents.slice(0, 80).map(agent => {
      const genRatio = Math.min((agent.generation || 0) / 10, 1);
      const hue = 0.5 + genRatio * 0.3;
      const color = new THREE.Color().setHSL(hue, 0.7, 0.55);
      const size = 0.012 + Math.min((agent.energy || 1), 3) * 0.006;
      const position = [
        (agent.x || 0.5) - 0.5,
        (agent.y || 0.5) - 0.5,
        (agent.z || 0.5) - 0.5
      ];
      return { ...agent, color, size, position };
    });
  }, [agents]);
  
  return (
    <>
      <CameraRig autoRotate={autoRotate} />
      <OrbitControls enablePan enableZoom enableRotate minDistance={0.5} maxDistance={3} />
      
      {/* Lighting */}
      <ambientLight intensity={0.7} />
      <pointLight position={[2, 2, 2]} intensity={0.4} color="#22d3ee" />
      
      {/* Background */}
      <color attach="background" args={['#030712']} />
      <Stars radius={10} depth={50} count={300} factor={3} saturation={0} />
      
      {/* Universe structure */}
      <FloorGrid />
      <WireframeBox />
      
      {/* Center point */}
      <mesh position={[0, 0, 0]}>
        <sphereGeometry args={[0.006, 8, 8]} />
        <meshBasicMaterial color="#06b6d4" />
      </mesh>
      
      {/* Agents */}
      {agentData.map((agent, idx) => (
        <AgentMesh
          key={agent.id || idx}
          position={agent.position}
          color={agent.color}
          size={(agent.id === selectedId || agent.id === hoveredId) ? agent.size * 1.5 : agent.size}
          onClick={(e) => { e.stopPropagation(); onSelect?.(agent); }}
          onPointerOver={(e) => { e.stopPropagation(); setHoveredId(agent.id); }}
          onPointerOut={() => setHoveredId(null)}
        />
      ))}
    </>
  );
}

// Main component
export function Universe3D({ 
  agents = [], 
  onSelectAgent, 
  selectedAgentId,
  showConnections = true,
  autoRotate = false 
}) {
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [hasError, setHasError] = useState(false);
  
  // Update selected agent details
  useEffect(() => {
    if (selectedAgentId && agents.length > 0) {
      const found = agents.find(a => a.id === selectedAgentId);
      setSelectedAgent(found || null);
    } else {
      setSelectedAgent(null);
    }
  }, [selectedAgentId, agents]);
  
  const handleSelect = (agent) => {
    setSelectedAgent(agent);
    onSelectAgent?.(agent);
  };
  
  if (hasError) {
    return (
      <div className="w-full h-full bg-slate-950 rounded-sm flex items-center justify-center" data-testid="universe-3d-error">
        <div className="text-center p-8">
          <div className="text-red-400 text-lg mb-2">Erreur de rendu 3D</div>
          <div className="text-slate-500 text-sm mb-4">
            WebGL n'est pas disponible ou une erreur s'est produite.
          </div>
          <button 
            onClick={() => setHasError(false)}
            className="px-4 py-2 bg-cyan-500 text-black rounded hover:bg-cyan-400 transition-colors"
          >
            Réessayer
          </button>
        </div>
      </div>
    );
  }
  
  return (
    <div className="w-full h-full bg-slate-950 rounded-sm overflow-hidden relative" data-testid="universe-3d-canvas">
      <AgentInfo agent={selectedAgent} />
      
      <Canvas
        camera={{ position: [1.2, 0.8, 1.2], fov: 50, near: 0.1, far: 100 }}
        gl={{ 
          antialias: true,
          alpha: false,
          powerPreference: 'default'
        }}
        dpr={Math.min(window.devicePixelRatio, 1.5)}
        onCreated={({ gl }) => {
          gl.setClearColor('#030712');
        }}
      >
        <UniverseScene
          agents={agents}
          onSelect={handleSelect}
          selectedId={selectedAgentId}
          autoRotate={autoRotate}
        />
      </Canvas>
      
      {/* Stats overlay */}
      <div className="absolute bottom-4 left-4 text-xs font-mono text-slate-500">
        Agents: {agents.length} | WebGL Active
      </div>
    </div>
  );
}

export default Universe3D;
