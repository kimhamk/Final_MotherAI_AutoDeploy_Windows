
import uuid, random, time
from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class Agent4D:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    x: float = field(default_factory=lambda: random.random())
    y: float = field(default_factory=lambda: random.random())
    z: float = field(default_factory=lambda: random.random())
    energy: float = 1.0
    aggressiveness: float = field(default_factory=lambda: random.random())
    cooperativeness: float = field(default_factory=lambda: random.random())
    generation: int = 0
    created_at: float = field(default_factory=lambda: time.time())
    history: list = field(default_factory=list)
    marker: str = field(default_factory=lambda: "")

    def step(self):
        move = 0.03 + 0.1*self.aggressiveness - 0.05*self.cooperativeness
        self.x = min(max(self.x + random.uniform(-move, move), 0.0), 1.0)
        self.y = min(max(self.y + random.uniform(-move, move), 0.0), 1.0)
        self.z = min(max(self.z + random.uniform(-move, move), 0.0), 1.0)
        self.energy += 0.005*self.cooperativeness - 0.01
        self.history.append(self.snapshot())

    def can_reproduce(self):
        return self.energy > 2.5

    def reproduce(self):
        child = Agent4D(
            x=min(max(self.x + random.uniform(-0.02,0.02),0.0),1.0),
            y=min(max(self.y + random.uniform(-0.02,0.02),0.0),1.0),
            z=min(max(self.z + random.uniform(-0.02,0.02),0.0),1.0),
            energy=self.energy/2,
            aggressiveness=min(max(self.aggressiveness + random.uniform(-0.05,0.05),0.0),1.0),
            cooperativeness=min(max(self.cooperativeness + random.uniform(-0.05,0.05),0.0),1.0),
            generation=self.generation+1,
        )
        self.energy /= 2
        child.marker = f"gen{child.generation}_{child.id}"
        return child

    def snapshot(self):
        return {
            'id': self.id,
            'position': (self.x,self.y,self.z),
            'energy': self.energy,
            'aggressiveness': self.aggressiveness,
            'cooperativeness': self.cooperativeness,
            'generation': self.generation,
            'marker': self.marker or f"gen{self.generation}_{self.id}",
        }
