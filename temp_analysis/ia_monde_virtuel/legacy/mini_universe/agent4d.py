
import random, uuid, time
class Agent4D:
    def __init__(self):
        self.id = str(uuid.uuid4())[:8]
        self.x = random.random()
        self.y = random.random()
        self.z = random.random()
        self.energy = 1.0
        self.aggressiveness = random.random()
        self.cooperativeness = random.random()
        self.generation = 0
        self.history = []
        self.marker = f"init_{self.id}"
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
        child = Agent4D()
        child.generation = self.generation + 1
        child.marker = f"gen{child.generation}_{child.id}"
        self.energy /= 2
        return child
    def snapshot(self):
        return {
            'id': self.id,
            'position': (self.x, self.y, self.z),
            'energy': self.energy,
            'aggressiveness': self.aggressiveness,
            'cooperativeness': self.cooperativeness,
            'generation': self.generation,
            'marker': self.marker
        }
