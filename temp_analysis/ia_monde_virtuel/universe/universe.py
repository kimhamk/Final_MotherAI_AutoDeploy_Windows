
"""universe.universe
A tiny in-memory "world" with movable agents.
"""
from __future__ import annotations

import random
import threading
import time
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional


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
    ts: float


class Agent4D:
    """Simple agent with a few numeric traits and a position in 3D."""

    def __init__(self, idx: int):
        self.id = f"a{idx:04d}"
        self.x = random.random()
        self.y = random.random()
        self.z = random.random()
        self.energy = 1.0
        self.aggressiveness = random.uniform(0.0, 1.0)
        self.cooperativeness = random.uniform(0.0, 1.0)
        self.generation = 0
        self.marker = f"gen{self.generation}_{self.id}"
        self._last_snapshot: Optional[AgentSnapshot] = None

    def step(self) -> None:
        # movement influenced by traits
        move = 0.03 + 0.1 * self.aggressiveness - 0.05 * self.cooperativeness
        move = max(0.005, min(0.1, move))
        self.x = min(max(self.x + random.uniform(-move, move), 0.0), 1.0)
        self.y = min(max(self.y + random.uniform(-move, move), 0.0), 1.0)
        self.z = min(max(self.z + random.uniform(-move, move), 0.0), 1.0)

        # metabolism
        self.energy += 0.004 * self.cooperativeness - 0.008
        self.energy = max(0.0, min(5.0, self.energy))

    def can_reproduce(self) -> bool:
        return self.energy > 2.2

    def reproduce(self, new_idx: int) -> "Agent4D":
        child = Agent4D(new_idx)
        child.generation = self.generation + 1
        child.marker = f"gen{child.generation}_{child.id}"
        # inherit with slight mutation
        child.aggressiveness = max(0.0, min(1.0, self.aggressiveness + random.uniform(-0.05, 0.05)))
        child.cooperativeness = max(0.0, min(1.0, self.cooperativeness + random.uniform(-0.05, 0.05)))
        child.x, child.y, child.z = self.x, self.y, self.z
        # split energy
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
            ts=time.time(),
        )
        self._last_snapshot = snap
        return snap

    def apply_updates(self, updates: Dict[str, float]) -> None:
        for k, v in updates.items():
            if not hasattr(self, k):
                continue
            cur = getattr(self, k)
            if isinstance(cur, (int, float)):
                setattr(self, k, float(v))


class Universe:
    """Container of agents with basic concurrency protection."""

    def __init__(self, count: int = 25):
        self._lock = threading.Lock()
        self.agents: List[Agent4D] = [Agent4D(i) for i in range(count)]
        self._next_index = count
        self._history: List[List[AgentSnapshot]] = []  # ring buffer of snapshots
        self._frozen = False
        self.projects: Dict[str, Dict] = {}
        self.societies: Dict[str, Dict] = {}

    def step(self) -> None:
        with self._lock:
            if self._frozen:
                return
            newborns: List[Agent4D] = []
            for a in self.agents:
                a.step()
                if a.can_reproduce() and len(self.agents) + len(newborns) < 200:
                    newborns.append(a.reproduce(self._next_index))
                    self._next_index += 1
            if newborns:
                self.agents.extend(newborns)
            frame = [a.snapshot() for a in self.agents]
            # keep last 100 frames
            self._history.append(frame)
            if len(self._history) > 100:
                self._history.pop(0)

    def snapshot(self) -> List[Dict]:
        with self._lock:
            # return latest frame as list of dicts
            if not self._history:
                return [asdict(a.snapshot()) for a in self.agents]
            return [asdict(s) for s in self._history[-1]]

    def freeze(self, value: bool = True) -> None:
        with self._lock:
            self._frozen = value

    def find_by_marker(self, marker: str) -> Optional[Agent4D]:
        with self._lock:
            for a in self.agents:
                if a.marker == marker or a.id == marker:
                    return a
        return None

    def modify_agent(self, marker: str, updates: Dict[str, float]) -> bool:
        a = self.find_by_marker(marker)
        if not a:
            return False
        with self._lock:
            a.apply_updates(updates)
        return True

    # --- "projects" and "societies" minimal demos ---
    def create_project(self, name: str, owner: str, description: str) -> None:
        with self._lock:
            self.projects[name] = {
                "status": "active",
                "owner": owner,
                "description": description,
                "created": time.time(),
            }

    def project_status(self) -> Dict[str, Dict]:
        with self._lock:
            return dict(self.projects)

    def create_society(self, name: str, ethics: str) -> None:
        with self._lock:
            self.societies[name] = {
                "ethics": ethics,
                "members": [],
                "created": time.time(),
            }

    def add_member(self, society: str, agent_marker: str) -> bool:
        with self._lock:
            soc = self.societies.get(society)
            agent = self.find_by_marker(agent_marker)
            if not soc or not agent:
                return False
            if agent_marker not in soc["members"]:
                soc["members"].append(agent_marker)
            return True

    def society_info(self) -> Dict[str, Dict]:
        with self._lock:
            return dict(self.societies)
