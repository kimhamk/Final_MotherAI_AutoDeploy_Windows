"""
Mother AI - Universe Engine
Core simulation engine with Agent4D movement, reproduction, and energy management
"""
import asyncio
import random
import threading
import time
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime, timezone
from dataclasses import dataclass, asdict
import logging

logger = logging.getLogger(__name__)


@dataclass
class AgentSnapshot:
    id: str
    marker: str
    generation: int
    x: float
    y: float
    z: float
    energy: float
    aggressiveness: float
    cooperativeness: float
    intelligence: float
    is_alive: bool
    parent_id: Optional[str]
    society_id: Optional[str]
    ts: float


class Agent4D:
    """Agent with traits, position in 3D space, and energy management"""
    
    _counter = 0
    _lock = threading.Lock()
    
    @classmethod
    def _next_id(cls) -> int:
        with cls._lock:
            cls._counter += 1
            return cls._counter
    
    def __init__(self, idx: Optional[int] = None):
        self.idx = idx if idx is not None else Agent4D._next_id()
        self.id = f"a{self.idx:04d}"
        self.x = random.random()
        self.y = random.random()
        self.z = random.random()
        self.energy = 1.0
        self.aggressiveness = random.uniform(0.0, 1.0)
        self.cooperativeness = random.uniform(0.0, 1.0)
        self.intelligence = random.uniform(0.3, 1.0)
        self.generation = 0
        self.marker = f"gen{self.generation}_{self.id}"
        self.is_alive = True
        self.parent_id: Optional[str] = None
        self.society_id: Optional[str] = None
        self._last_snapshot: Optional[AgentSnapshot] = None
    
    def step(self) -> None:
        """Execute one simulation step"""
        if not self.is_alive:
            return
            
        # Movement influenced by traits
        move = 0.03 + 0.1 * self.aggressiveness - 0.05 * self.cooperativeness
        move = max(0.005, min(0.1, move))
        
        # Apply intelligence for more directed movement
        direction_x = random.uniform(-1, 1) * (1 - self.intelligence * 0.3)
        direction_y = random.uniform(-1, 1) * (1 - self.intelligence * 0.3)
        direction_z = random.uniform(-1, 1) * (1 - self.intelligence * 0.3)
        
        self.x = min(max(self.x + direction_x * move, 0.0), 1.0)
        self.y = min(max(self.y + direction_y * move, 0.0), 1.0)
        self.z = min(max(self.z + direction_z * move, 0.0), 1.0)
        
        # Metabolism - cooperativeness helps survival
        energy_gain = 0.004 * self.cooperativeness + 0.002 * self.intelligence
        energy_loss = 0.008 + 0.003 * self.aggressiveness
        self.energy += energy_gain - energy_loss
        self.energy = max(0.0, min(5.0, self.energy))
        
        # Death check
        if self.energy <= 0:
            self.is_alive = False
    
    def can_reproduce(self) -> bool:
        return self.is_alive and self.energy > 2.2 and self.generation < 20
    
    def reproduce(self, new_idx: Optional[int] = None) -> "Agent4D":
        """Create offspring with inherited traits + mutations"""
        child = Agent4D(new_idx)
        child.generation = self.generation + 1
        child.marker = f"gen{child.generation}_{child.id}"
        child.parent_id = self.id
        
        # Inherit with mutation
        mutation = 0.08
        child.aggressiveness = max(0.0, min(1.0, self.aggressiveness + random.uniform(-mutation, mutation)))
        child.cooperativeness = max(0.0, min(1.0, self.cooperativeness + random.uniform(-mutation, mutation)))
        child.intelligence = max(0.0, min(1.0, self.intelligence + random.uniform(-mutation, mutation)))
        
        # Position near parent
        child.x = min(max(self.x + random.uniform(-0.05, 0.05), 0.0), 1.0)
        child.y = min(max(self.y + random.uniform(-0.05, 0.05), 0.0), 1.0)
        child.z = min(max(self.z + random.uniform(-0.05, 0.05), 0.0), 1.0)
        
        # Energy split
        self.energy *= 0.5
        child.energy = self.energy
        
        return child
    
    def snapshot(self) -> AgentSnapshot:
        snap = AgentSnapshot(
            id=self.id,
            marker=self.marker,
            generation=self.generation,
            x=self.x,
            y=self.y,
            z=self.z,
            energy=self.energy,
            aggressiveness=self.aggressiveness,
            cooperativeness=self.cooperativeness,
            intelligence=self.intelligence,
            is_alive=self.is_alive,
            parent_id=self.parent_id,
            society_id=self.society_id,
            ts=time.time()
        )
        self._last_snapshot = snap
        return snap
    
    def apply_updates(self, updates: Dict[str, float]) -> None:
        for k, v in updates.items():
            if hasattr(self, k) and k not in ['id', 'marker', 'generation']:
                cur = getattr(self, k)
                if isinstance(cur, (int, float)):
                    setattr(self, k, float(v))
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self.snapshot())


class Universe:
    """Container for agents with simulation loop and event callbacks"""
    
    def __init__(self, count: int = 25, max_agents: int = 200):
        self._lock = threading.Lock()
        self.agents: List[Agent4D] = [Agent4D(i) for i in range(count)]
        self._next_index = count
        self._history: List[List[AgentSnapshot]] = []
        self._frozen = False
        self._running = False
        self.tick = 0
        self.max_agents = max_agents
        self.step_interval_ms = 250
        
        # Statistics
        self.total_births = 0
        self.total_deaths = 0
        
        # Event callbacks
        self._on_tick_callbacks: List[Callable] = []
        self._on_birth_callbacks: List[Callable] = []
        self._on_death_callbacks: List[Callable] = []
        
        # Background thread
        self._thread: Optional[threading.Thread] = None
    
    def add_tick_callback(self, callback: Callable) -> None:
        self._on_tick_callbacks.append(callback)
    
    def add_birth_callback(self, callback: Callable) -> None:
        self._on_birth_callbacks.append(callback)
    
    def add_death_callback(self, callback: Callable) -> None:
        self._on_death_callbacks.append(callback)
    
    def step(self) -> Dict[str, Any]:
        """Execute one simulation tick"""
        with self._lock:
            if self._frozen:
                return {"tick": self.tick, "frozen": True}
            
            self.tick += 1
            newborns: List[Agent4D] = []
            deaths: List[str] = []
            
            for agent in self.agents:
                was_alive = agent.is_alive
                agent.step()
                
                # Check for death
                if was_alive and not agent.is_alive:
                    deaths.append(agent.id)
                    self.total_deaths += 1
                
                # Check for reproduction
                if agent.can_reproduce() and len(self.agents) + len(newborns) < self.max_agents:
                    child = agent.reproduce(self._next_index)
                    self._next_index += 1
                    newborns.append(child)
                    self.total_births += 1
            
            # Add newborns
            if newborns:
                self.agents.extend(newborns)
            
            # Create snapshot
            frame = [a.snapshot() for a in self.agents if a.is_alive]
            self._history.append(frame)
            if len(self._history) > 100:
                self._history.pop(0)
            
            # Trigger callbacks
            for callback in self._on_tick_callbacks:
                try:
                    callback(self.tick, len(self.agents), newborns, deaths)
                except Exception as e:
                    logger.error(f"Tick callback error: {e}")
            
            for child in newborns:
                for callback in self._on_birth_callbacks:
                    try:
                        callback(child)
                    except Exception as e:
                        logger.error(f"Birth callback error: {e}")
            
            for agent_id in deaths:
                for callback in self._on_death_callbacks:
                    try:
                        callback(agent_id)
                    except Exception as e:
                        logger.error(f"Death callback error: {e}")
            
            return {
                "tick": self.tick,
                "agents_count": len([a for a in self.agents if a.is_alive]),
                "births": len(newborns),
                "deaths": len(deaths)
            }
    
    def snapshot(self) -> List[Dict[str, Any]]:
        """Get current state as list of dicts"""
        with self._lock:
            return [a.to_dict() for a in self.agents if a.is_alive]
    
    def snapshot_all(self) -> List[Dict[str, Any]]:
        """Get all agents including dead ones"""
        with self._lock:
            return [a.to_dict() for a in self.agents]
    
    def get_metrics(self) -> Dict[str, Any]:
        """Calculate universe metrics"""
        with self._lock:
            alive = [a for a in self.agents if a.is_alive]
            if not alive:
                return {
                    "total_agents": len(self.agents),
                    "alive_agents": 0,
                    "dead_agents": len(self.agents),
                    "avg_energy": 0,
                    "avg_generation": 0,
                    "max_generation": 0,
                    "total_births": self.total_births,
                    "total_deaths": self.total_deaths,
                    "tick": self.tick
                }
            
            return {
                "total_agents": len(self.agents),
                "alive_agents": len(alive),
                "dead_agents": len(self.agents) - len(alive),
                "avg_energy": sum(a.energy for a in alive) / len(alive),
                "avg_generation": sum(a.generation for a in alive) / len(alive),
                "max_generation": max(a.generation for a in alive),
                "total_births": self.total_births,
                "total_deaths": self.total_deaths,
                "tick": self.tick,
                "avg_aggressiveness": sum(a.aggressiveness for a in alive) / len(alive),
                "avg_cooperativeness": sum(a.cooperativeness for a in alive) / len(alive),
                "avg_intelligence": sum(a.intelligence for a in alive) / len(alive)
            }
    
    def freeze(self, value: bool = True) -> None:
        with self._lock:
            self._frozen = value
    
    def is_frozen(self) -> bool:
        with self._lock:
            return self._frozen
    
    def find_by_marker(self, marker: str) -> Optional[Agent4D]:
        with self._lock:
            for a in self.agents:
                if a.marker == marker or a.id == marker:
                    return a
        return None
    
    def find_by_id(self, agent_id: str) -> Optional[Agent4D]:
        with self._lock:
            for a in self.agents:
                if a.id == agent_id:
                    return a
        return None
    
    def modify_agent(self, marker: str, updates: Dict[str, float]) -> bool:
        agent = self.find_by_marker(marker)
        if not agent:
            return False
        with self._lock:
            agent.apply_updates(updates)
        return True
    
    def add_agent(self, traits: Optional[Dict] = None, position: Optional[Dict] = None) -> Agent4D:
        """Manually add a new agent"""
        with self._lock:
            agent = Agent4D(self._next_index)
            self._next_index += 1
            
            if traits:
                for k, v in traits.items():
                    if hasattr(agent, k):
                        setattr(agent, k, v)
            
            if position:
                agent.x = position.get('x', agent.x)
                agent.y = position.get('y', agent.y)
                agent.z = position.get('z', agent.z)
            
            agent.marker = f"gen{agent.generation}_{agent.id}"
            self.agents.append(agent)
            self.total_births += 1
            return agent
    
    def remove_agent(self, agent_id: str) -> bool:
        """Kill an agent"""
        agent = self.find_by_id(agent_id)
        if agent:
            with self._lock:
                agent.is_alive = False
                agent.energy = 0
                self.total_deaths += 1
            return True
        return False
    
    def reset(self, count: int = 25) -> None:
        """Reset universe to initial state"""
        with self._lock:
            Agent4D._counter = 0
            self.agents = [Agent4D(i) for i in range(count)]
            self._next_index = count
            self._history = []
            self.tick = 0
            self.total_births = count
            self.total_deaths = 0
    
    def _background_loop(self) -> None:
        """Background simulation loop"""
        while self._running:
            try:
                self.step()
            except Exception as e:
                logger.error(f"Universe step error: {e}")
            time.sleep(self.step_interval_ms / 1000.0)
    
    def start(self) -> None:
        """Start background simulation"""
        if not self._running:
            self._running = True
            self._frozen = False
            self._thread = threading.Thread(target=self._background_loop, daemon=True)
            self._thread.start()
            logger.info("Universe simulation started")
    
    def stop(self) -> None:
        """Stop background simulation"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None
        logger.info("Universe simulation stopped")
    
    def is_running(self) -> bool:
        return self._running


# Global universe instance
_universe: Optional[Universe] = None


def get_universe() -> Universe:
    global _universe
    if _universe is None:
        _universe = Universe(count=25, max_agents=200)
    return _universe


def reset_universe(count: int = 25) -> Universe:
    global _universe
    if _universe:
        _universe.stop()
    _universe = Universe(count=count, max_agents=200)
    return _universe
