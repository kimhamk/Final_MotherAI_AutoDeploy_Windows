
import random, ast, traceback, json, os
from dataclasses import dataclass, field
import time

@dataclass
class CodeProposal:
    code: str
    timestamp: float = field(default_factory=time.time)
    fitness: float = 0.0
    approved: bool = False
    id: str = field(default_factory=lambda: str(int(time.time()*1000)))
    target_agent: str = ""

class NanoEvolver:
    def __init__(self, simulation):
        self.simulation = simulation
        self.proposals = []  # list of CodeProposal
        self.approved_history = []

    def step(self):
        # Evaluate existing proposals fitness (dummy: random)
        for p in self.proposals:
            if not p.approved:
                p.fitness = random.random()
        # Accept high fitness proposals automatically for demo (threshold 0.9)
        for p in list(self.proposals):
            if p.fitness > 0.9 and not p.approved:
                p.approved = True
                self.apply_proposal(p)
                self.approved_history.append(p)

    def inject_random_mutation(self):
        # create a toy code suggestion that modifies aggression slightly
        agent = random.choice(self.simulation.agents)
        delta = random.uniform(-0.1, 0.1)
        code = f"""# Suggestion to change agent aggressiveness by {delta}
agent = simulation.find_by_marker('{agent.marker}')
if agent:
    agent.aggressiveness = min(max(agent.aggressiveness + ({delta}),0),1)
"""
        proposal = CodeProposal(code=code, target_agent=agent.marker)
        self.proposals.append(proposal)

    def apply_proposal(self, proposal: CodeProposal):
        # sandboxed execution (very limited) - evaluate suggestion safely
        try:
            # create limited globals
            local_ctx = {'simulation': self.simulation}
            exec(proposal.code, {}, local_ctx)
        except Exception as e:
            print('Proposal execution error', e)
