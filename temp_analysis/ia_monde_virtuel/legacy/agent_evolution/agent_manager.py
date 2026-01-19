
import os
import json
import time
import random
import math
from collections import defaultdict
from pathlib import Path

AGENT_FILE = 'agent_evolution/agents.json'
EVENT_LOG = 'agent_evolution/evolution_events.log'

# Specialties templates
BASE_JOBS = ['data_analyst', 'result_interpreter', 'optimizer', 'defender']

def current_ts():
    return time.time()

class LanguageInferenceModel:
    def __init__(self, agent_id, n=3):
        self.agent_id = agent_id
        self.n = n
        self.ngrams = defaultdict(int)
        self.context_counts = defaultdict(int)
        self.total = 0

    def ingest_sequence(self, sequence):
        # sequence: list of tokens
        for i in range(len(sequence) - self.n + 1):
            gram = tuple(sequence[i:i+self.n])
            context = tuple(sequence[i:i+self.n-1])
            self.ngrams[gram] += 1
            self.context_counts[context] += 1
            self.total += 1

    def predict_next(self, context):
        # context: tuple of length n-1
        candidates = {}
        for gram, count in self.ngrams.items():
            if gram[:-1] == context:
                candidates[gram[-1]] = count
        # normalize
        if not candidates:
            return {}
        total = sum(candidates.values())
        probs = {token: count/total for token, count in candidates.items()}
        return probs

    def diversity_score(self):
        # entropy of distribution of next tokens averaged over contexts
        import math
        entropies = []
        for context in self.context_counts:
            probs = self.predict_next(context)
            if not probs:
                continue
            ent = -sum(p * math.log(p+1e-9) for p in probs.values())
            entropies.append(ent)
        if not entropies:
            return 0.0
        return sum(entropies)/len(entropies)

    def to_dict(self):
        return {
            'n': self.n,
            'ngrams': {','.join(k): v for k,v in self.ngrams.items()},
            'context_counts': {','.join(k): v for k,v in self.context_counts.items()},
            'total': self.total
        }

    @classmethod
    def from_dict(cls, agent_id, data):
        inst = cls(agent_id, n=data.get('n',3))
        inst.ngrams = defaultdict(int, {tuple(k.split(',')): v for k,v in data.get('ngrams',{}).items()})
        inst.context_counts = defaultdict(int, {tuple(k.split(',')): v for k,v in data.get('context_counts',{}).items()})
        inst.total = data.get('total',0)
        return inst

class NanoAgent:
    def __init__(self, agent_id, specialty=None, genes=None, parents=None):
        self.agent_id = agent_id
        self.specialty = specialty if specialty else random.choice(BASE_JOBS)
        # genes: dict of traits e.g. {'analysis':0.7, 'defense':0.5, 'fusion':0.3}
        self.genes = genes if genes else {
            'analysis': random.random(),
            'interpretation': random.random(),
            'optimization': random.random(),
            'defense': random.random(),
            'fusion': random.random()
        }
        self.language_model = LanguageInferenceModel(agent_id)
        self.activity_log = []
        self.energy = 1.0  # abstract resource
        self.parents = parents if parents else []
        self.children = []
        self.created_at = current_ts()
        self.status = 'active'
        self.specialties = [self.specialty]
        self.history = []

    def act(self):
        # Simulate an action depending on specialty
        action = None
        if self.specialty == 'data_analyst':
            action = 'analyze_raw_data'
        elif self.specialty == 'result_interpreter':
            action = 'interpret_results'
        elif self.specialty == 'optimizer':
            action = 'tune_parameters'
        elif self.specialty == 'defender':
            action = 'defend_against_antagonist'
        # Log action
        entry = {'timestamp': current_ts(), 'action': action}
        self.activity_log.append(entry)
        self.history.append(entry)
        return entry

    def reproduce_with(self, other):
        # Fusion: combine genes and language models to create new agent
        child_id = f"{self.agent_id}_{other.agent_id}_{int(current_ts())}"
        # Combine genes by averaging with some mutation
        new_genes = {}
        for k in set(self.genes.keys()).union(other.genes.keys()):
            a = self.genes.get(k,0)
            b = other.genes.get(k,0)
            mixed = (a + b)/2
            # mutation
            if random.random() < 0.1:
                mixed = min(1.0, max(0.0, mixed + random.uniform(-0.1,0.1)))
            new_genes[k] = mixed
        # Determine specialty probabilistically from parents' specialties
        new_specialty = random.choice([self.specialty, other.specialty])
        child = NanoAgent(child_id, specialty=new_specialty, genes=new_genes, parents=[self.agent_id, other.agent_id])
        # Merge language models: weighted sum
        for gram, count in self.language_model.ngrams.items():
            child.language_model.ngrams[gram] += int(count * 0.6)
        for gram, count in other.language_model.ngrams.items():
            child.language_model.ngrams[gram] += int(count * 0.4)
        for ctx, count in self.language_model.context_counts.items():
            child.language_model.context_counts[ctx] += int(count * 0.6)
        for ctx, count in other.language_model.context_counts.items():
            child.language_model.context_counts[ctx] += int(count * 0.4)
        child.language_model.total = self.language_model.total * 0.6 + other.language_model.total * 0.4
        self.children.append(child.agent_id)
        other.children.append(child.agent_id)
        return child

    def to_dict(self):
        return {
            'agent_id': self.agent_id,
            'specialty': self.specialty,
            'genes': self.genes,
            'energy': self.energy,
            'parents': self.parents,
            'children': self.children,
            'created_at': self.created_at,
            'status': self.status,
            'activity_log': self.activity_log,
            'language_model': self.language_model.to_dict(),
            'history': self.history
        }

    @classmethod
    def from_dict(cls, data):
        agent = cls(data['agent_id'], specialty=data.get('specialty'), genes=data.get('genes', {}), parents=data.get('parents', []))
        agent.energy = data.get('energy',1.0)
        agent.status = data.get('status','active')
        agent.activity_log = data.get('activity_log',[])
        agent.history = data.get('history',[])
        agent.children = data.get('children',[])
        agent.created_at = data.get('created_at', current_ts())
        agent.language_model = LanguageInferenceModel.from_dict(agent.agent_id, data.get('language_model', {}))
        return agent

class EvolutionManager:
    def __init__(self):
        self.agents = {}
        self.load_agents()
        self.event_log_path = EVENT_LOG
        self.log_event('evolution_manager_initialized', {})

    def log_event(self, event_type, payload):
        entry = {'timestamp': current_ts(), 'type': event_type, 'payload': payload}
        with open(EVENT_LOG, 'a') as f:
            f.write(json.dumps(entry) + '\n')

    def load_agents(self):
        if os.path.exists(AGENT_FILE):
            with open(AGENT_FILE,'r') as f:
                data = json.load(f)
                for aid, ad in data.items():
                    self.agents[aid] = NanoAgent.from_dict(ad)
        else:
            # initialize some base agents
            for i in range(4):
                aid = f"agent_{i}"
                specialty = BASE_JOBS[i % len(BASE_JOBS)]
                agent = NanoAgent(aid, specialty=specialty)
                self.agents[aid] = agent
            self.save_agents()

    def save_agents(self):
        data = {aid: agent.to_dict() for aid, agent in self.agents.items()}
        with open(AGENT_FILE,'w') as f:
            json.dump(data, f, indent=2)

    def step(self):
        # Each agent acts, some may reproduce or conflict
        active_agents = [a for a in self.agents.values() if a.status=='active']
        # Random pair reproduction with probability based on fusion gene
        for agent in active_agents:
            # action
            action = agent.act()
            self.log_event('agent_action', {'agent': agent.agent_id, 'action': action})
        # pairwise reproduction
        for a1, a2 in zip(active_agents[::2], active_agents[1::2]):
            if random.random() < (a1.genes.get('fusion',0)+a2.genes.get('fusion',0))/2 * 0.3:
                child = a1.reproduce_with(a2)
                self.agents[child.agent_id] = child
                self.log_event('reproduction', {'parents':[a1.agent_id,a2.agent_id], 'child': child.agent_id})
        # simple antagonistic conflict: defender agents can suppress random other agents
        for agent in active_agents:
            if agent.specialty == 'defender':
                target = random.choice(active_agents)
                if target.agent_id != agent.agent_id:
                    # suppression chance depends on defense vs optimization
                    strength = agent.genes.get('defense',0)
                    resistance = target.genes.get('optimization',0)
                    if random.random() < (strength - resistance + 1)/2 * 0.2:
                        # suppress target temporarily
                        target.status = 'suppressed'
                        self.log_event('suppression', {'by':agent.agent_id, 'target':target.agent_id})
        # restore some suppressed
        for agent in active_agents:
            if agent.status == 'suppressed' and random.random() < 0.1:
                agent.status = 'active'
                self.log_event('recovery', {'agent':agent.agent_id})
        self.save_agents()

    def get_snapshot(self):
        return {aid: a.to_dict() for aid,a in self.agents.items()}
