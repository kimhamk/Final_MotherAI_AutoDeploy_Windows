
import uuid
from typing import List, Dict

class NanoNetwork:
    def __init__(self):
        self.nodes = {}  # agent_id -> info
        self.edges = {}  # agent_id -> list of connected agent_ids

    def register_agent(self, agent_id, metadata=None):
        self.nodes[agent_id] = metadata or {}
        self.edges.setdefault(agent_id, [])

    def connect(self, a, b):
        self.edges.setdefault(a, []).append(b)
        self.edges.setdefault(b, []).append(a)

    def neighbors(self, agent_id):
        return self.edges.get(agent_id, [])

    def network_structure(self):
        return {"nodes": list(self.nodes.keys()), "edges": self.edges}
