
import random, threading, time
from modules.nano_code_evolver.agent4d import Agent4D

class Simulation4D:
    def __init__(self, initial=25):
        self.agents = [Agent4D() for _ in range(initial)]
        self.history = []
        self.frozen = False
        self.lock = threading.Lock()

    def step(self):
        if self.frozen: return
        with self.lock:
            new_agents = []
            for a in self.agents:
                a.step()
                if a.can_reproduce():
                    child = a.reproduce()
                    new_agents.append(child)
            self.agents.extend(new_agents)
            # prune agents with low energy or too old
            self.agents = [a for a in self.agents if a.energy > 0 and a.generation < 15]
            self.history.append([a.snapshot() for a in self.agents])

    def get_snapshot_history(self, limit=100):
        with self.lock:
            return self.history[-limit:] if len(self.history) >= limit else self.history

    def find_by_marker(self, marker):
        with self.lock:
            for a in self.agents:
                if a.marker == marker:
                    return a
        return None

    def apply_suggestion_to_core(self, suggestion):
        # placeholder: integrate suggestion modifies some agent traits
        with self.lock:
            for a in self.agents:
                if suggestion.get('target_marker') == a.marker:
                    delta_aggr = suggestion.get('aggressiveness_delta', 0)
                    a.aggressiveness = min(max(a.aggressiveness + delta_aggr, 0), 1)
