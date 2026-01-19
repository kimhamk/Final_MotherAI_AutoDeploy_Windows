import React, { useState, useEffect, useRef, useMemo, Suspense } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, Stars, Text, Float, Html } from '@react-three/drei';
import * as THREE from 'three';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { useUniverse } from '../context/UniverseContext';
import { 
  Brain, Cpu, Globe, Shield, Zap, Activity, 
  Download, Eye, Settings, Play, Pause 
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Sphere Node representing a system
function SystemNode({ position, color, label, value, onClick, active }) {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);
  
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.y += 0.005;
      const scale = hovered || active ? 1.2 : 1;
      meshRef.current.scale.lerp(new THREE.Vector3(scale, scale, scale), 0.1);
    }
  });
  
  return (
    <group position={position}>
      <Float speed={2} rotationIntensity={0.5} floatIntensity={0.5}>
        <mesh
          ref={meshRef}
          onClick={onClick}
          onPointerOver={() => setHovered(true)}
          onPointerOut={() => setHovered(false)}
        >
          <icosahedronGeometry args={[0.3, 1]} />
          <meshStandardMaterial
            color={color}
            emissive={color}
            emissiveIntensity={hovered || active ? 0.5 : 0.2}
            wireframe={!active}
            transparent
            opacity={0.9}
          />
        </mesh>
      </Float>
      
      {/* Connection lines to center */}
      <line>
        <bufferGeometry>
          <bufferAttribute
            attach="attributes-position"
            count={2}
            array={new Float32Array([0, 0, 0, -position[0], -position[1], -position[2]])}
            itemSize={3}
          />
        </bufferGeometry>
        <lineBasicMaterial color={color} transparent opacity={0.3} />
      </line>
      
      {/* Label */}
      {(hovered || active) && (
        <Html position={[0, 0.5, 0]} center>
          <div className="bg-slate-900/95 px-3 py-2 rounded text-center min-w-[120px]">
            <div className="text-cyan-400 font-mono text-sm">{label}</div>
            <div className="text-white font-bold">{value}</div>
          </div>
        </Html>
      )}
    </group>
  );
}

// Central Mother AI Core
function MotherAICore({ health, isProcessing }) {
  const coreRef = useRef();
  const ringsRef = useRef();
  
  useFrame((state) => {
    if (coreRef.current) {
      coreRef.current.rotation.y += 0.01;
      coreRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.5) * 0.1;
      
      const pulse = isProcessing ? 1 + Math.sin(state.clock.elapsedTime * 5) * 0.1 : 1;
      coreRef.current.scale.setScalar(pulse);
    }
    if (ringsRef.current) {
      ringsRef.current.rotation.z += 0.02;
    }
  });
  
  const coreColor = health === 'healthy' ? '#22d3ee' : health === 'degraded' ? '#f59e0b' : '#ef4444';
  
  return (
    <group>
      {/* Core sphere */}
      <mesh ref={coreRef}>
        <dodecahedronGeometry args={[0.5, 0]} />
        <meshStandardMaterial
          color={coreColor}
          emissive={coreColor}
          emissiveIntensity={0.4}
          metalness={0.8}
          roughness={0.2}
        />
      </mesh>
      
      {/* Rotating rings */}
      <group ref={ringsRef}>
        <mesh rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.8, 0.02, 8, 64]} />
          <meshBasicMaterial color={coreColor} transparent opacity={0.5} />
        </mesh>
        <mesh rotation={[Math.PI / 3, 0, 0]}>
          <torusGeometry args={[1, 0.015, 8, 64]} />
          <meshBasicMaterial color={coreColor} transparent opacity={0.3} />
        </mesh>
      </group>
      
      {/* Label */}
      <Html position={[0, -0.9, 0]} center>
        <div className="text-cyan-400 font-rajdhani text-lg font-bold">
          MOTHER AI
        </div>
      </Html>
    </group>
  );
}

// Data particles flowing between nodes
function DataParticles({ count = 50 }) {
  const particlesRef = useRef();
  
  const positions = useMemo(() => {
    const pos = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      const angle = Math.random() * Math.PI * 2;
      const radius = 1 + Math.random() * 2;
      pos[i * 3] = Math.cos(angle) * radius;
      pos[i * 3 + 1] = (Math.random() - 0.5) * 2;
      pos[i * 3 + 2] = Math.sin(angle) * radius;
    }
    return pos;
  }, [count]);
  
  useFrame((state) => {
    if (particlesRef.current) {
      particlesRef.current.rotation.y += 0.002;
    }
  });
  
  return (
    <points ref={particlesRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={count}
          array={positions}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial size={0.03} color="#22d3ee" transparent opacity={0.6} />
    </points>
  );
}

// 3D Dashboard Scene
function Dashboard3DScene({ systemData, selectedSystem, onSelectSystem }) {
  const systems = [
    { id: 'quantum', label: 'Quantum Core', position: [2, 1, 0], color: '#a78bfa' },
    { id: 'security', label: 'Security', position: [-2, 1, 0], color: '#ef4444' },
    { id: 'multiverse', label: 'Multiverse', position: [0, 1, 2], color: '#22c55e' },
    { id: 'awareness', label: 'Awareness', position: [0, 1, -2], color: '#f59e0b' },
    { id: 'evolution', label: 'Evolution', position: [1.5, -1, 1.5], color: '#ec4899' },
    { id: 'trading', label: 'Trading', position: [-1.5, -1, 1.5], color: '#06b6d4' },
    { id: 'github', label: 'GitHub', position: [1.5, -1, -1.5], color: '#8b5cf6' },
    { id: 'desktop', label: 'Desktop', position: [-1.5, -1, -1.5], color: '#14b8a6' },
  ];
  
  return (
    <>
      <ambientLight intensity={0.3} />
      <pointLight position={[10, 10, 10]} intensity={0.5} />
      <pointLight position={[-10, -10, -10]} intensity={0.3} color="#8b5cf6" />
      
      <color attach="background" args={['#030712']} />
      <Stars radius={20} depth={50} count={1000} factor={4} />
      
      <OrbitControls enablePan enableZoom enableRotate autoRotate autoRotateSpeed={0.5} />
      
      {/* Central Core */}
      <MotherAICore 
        health={systemData?.health || 'healthy'} 
        isProcessing={systemData?.isProcessing}
      />
      
      {/* System Nodes */}
      {systems.map((sys) => (
        <SystemNode
          key={sys.id}
          position={sys.position}
          color={sys.color}
          label={sys.label}
          value={systemData?.[sys.id] || '---'}
          active={selectedSystem === sys.id}
          onClick={() => onSelectSystem(sys.id)}
        />
      ))}
      
      {/* Data particles */}
      <DataParticles count={100} />
    </>
  );
}

// Main Dashboard Component
export default function Dashboard3DPage() {
  const { metrics, agents } = useUniverse();
  const [systemData, setSystemData] = useState({});
  const [selectedSystem, setSelectedSystem] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  
  // Fetch all system data
  useEffect(() => {
    const fetchData = async () => {
      try {
        const [
          maintenanceRes,
          quantumRes,
          securityRes,
          awarenessRes
        ] = await Promise.all([
          fetch(`${API_URL}/api/maintenance/status`).then(r => r.json()),
          fetch(`${API_URL}/api/quantum/state`).then(r => r.json()),
          fetch(`${API_URL}/api/security/stats`).then(r => r.json()),
          fetch(`${API_URL}/api/awareness/status`).then(r => r.json())
        ]);
        
        setSystemData({
          health: maintenanceRes.health,
          quantum: `${quantumRes.jobs_processed} jobs`,
          security: `${securityRes.total_events} events`,
          awareness: `${awarenessRes.knowledge_entries} entries`,
          multiverse: `${metrics?.alive_agents || 0} agents`,
          evolution: `Gen ${metrics?.max_generation || 0}`,
          trading: 'Active',
          github: 'Connected',
          desktop: 'Ready',
          isProcessing: false
        });
      } catch (err) {
        console.error('Failed to fetch system data:', err);
      }
    };
    
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, [metrics]);
  
  const downloadDesktopAgent = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(`${API_URL}/api/desktop/download-agent`);
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'mother_ai_desktop_agent.py';
      a.click();
    } catch (err) {
      console.error('Download failed:', err);
    }
    setIsLoading(false);
  };
  
  return (
    <div className="h-screen w-full relative" data-testid="dashboard-3d">
      {/* 3D Canvas */}
      <Canvas camera={{ position: [0, 2, 5], fov: 60 }}>
        <Suspense fallback={null}>
          <Dashboard3DScene
            systemData={systemData}
            selectedSystem={selectedSystem}
            onSelectSystem={setSelectedSystem}
          />
        </Suspense>
      </Canvas>
      
      {/* Overlay UI */}
      <div className="absolute top-4 left-4 z-10">
        <Card className="bg-slate-900/80 backdrop-blur border-cyan-500/30 w-80">
          <CardHeader className="pb-2">
            <CardTitle className="text-cyan-400 font-rajdhani flex items-center gap-2">
              <Brain className="w-5 h-5" />
              MOTHER AI CENTRAL
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-slate-400">Status:</span>
              <span className={`font-mono ${
                systemData.health === 'healthy' ? 'text-emerald-400' :
                systemData.health === 'degraded' ? 'text-amber-400' : 'text-red-400'
              }`}>
                {systemData.health?.toUpperCase() || 'LOADING'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Agents:</span>
              <span className="text-white font-mono">{metrics?.alive_agents || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Domains:</span>
              <span className="text-white font-mono">167</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Knowledge:</span>
              <span className="text-white font-mono">{systemData.awareness || '---'}</span>
            </div>
          </CardContent>
        </Card>
      </div>
      
      {/* Desktop Agent Download */}
      <div className="absolute top-4 right-4 z-10">
        <Card className="bg-slate-900/80 backdrop-blur border-purple-500/30">
          <CardContent className="p-4">
            <div className="text-sm text-slate-400 mb-2">
              Installer l'agent sur votre PC:
            </div>
            <Button
              onClick={downloadDesktopAgent}
              disabled={isLoading}
              className="bg-purple-500 hover:bg-purple-600 w-full"
            >
              <Download className="w-4 h-4 mr-2" />
              {isLoading ? 'Téléchargement...' : 'Desktop Agent'}
            </Button>
          </CardContent>
        </Card>
      </div>
      
      {/* Selected System Info */}
      {selectedSystem && (
        <div className="absolute bottom-4 left-4 right-4 z-10">
          <Card className="bg-slate-900/80 backdrop-blur border-white/10">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-lg font-rajdhani text-white">
                    {selectedSystem.toUpperCase()}
                  </h3>
                  <p className="text-slate-400 text-sm">
                    {systemData[selectedSystem] || 'Aucune donnée'}
                  </p>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setSelectedSystem(null)}
                  className="text-slate-400"
                >
                  ✕
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
      
      {/* Quick Actions */}
      <div className="absolute bottom-4 right-4 z-10 flex gap-2">
        <Button size="sm" className="bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-400">
          <Eye className="w-4 h-4 mr-1" /> Scan
        </Button>
        <Button size="sm" className="bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-400">
          <Activity className="w-4 h-4 mr-1" /> Diagnostics
        </Button>
        <Button size="sm" className="bg-purple-500/20 hover:bg-purple-500/30 text-purple-400">
          <Settings className="w-4 h-4 mr-1" /> Configure
        </Button>
      </div>
    </div>
  );
}
