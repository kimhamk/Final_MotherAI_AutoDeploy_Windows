"""
Mother AI - Advanced Agent Evolution System
Integrates advanced genetics, language inference, and elite group concepts
from the original legacy code
"""
import random
import time
import math
import logging
from typing import Dict, List, Optional, Any, Tuple
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# Base job specializations from legacy
BASE_JOBS = ['data_analyst', 'result_interpreter', 'optimizer', 'defender', 'explorer']

# Extended trait keys
ADVANCED_TRAITS = ['analysis', 'interpretation', 'optimization', 'defense', 'fusion', 'exploration', 'creativity']


class LanguageInferenceModel:
    """N-gram based language model for agent communication patterns"""
    
    def __init__(self, agent_id: str, n: int = 3):
        self.agent_id = agent_id
        self.n = n
        self.ngrams: Dict[tuple, int] = defaultdict(int)
        self.context_counts: Dict[tuple, int] = defaultdict(int)
        self.total = 0
    
    def ingest_sequence(self, sequence: List[str]) -> None:
        """Learn from a sequence of tokens"""
        for i in range(len(sequence) - self.n + 1):
            gram = tuple(sequence[i:i+self.n])
            context = tuple(sequence[i:i+self.n-1])
            self.ngrams[gram] += 1
            self.context_counts[context] += 1
            self.total += 1
    
    def predict_next(self, context: tuple) -> Dict[str, float]:
        """Predict probability distribution of next token"""
        candidates = {}
        for gram, count in self.ngrams.items():
            if gram[:-1] == context:
                candidates[gram[-1]] = count
        
        if not candidates:
            return {}
        
        total = sum(candidates.values())
        return {token: count/total for token, count in candidates.items()}
    
    def diversity_score(self) -> float:
        """Calculate entropy-based diversity score"""
        entropies = []
        for context in self.context_counts:
            probs = self.predict_next(context)
            if not probs:
                continue
            ent = -sum(p * math.log(p + 1e-9) for p in probs.values())
            entropies.append(ent)
        
        return sum(entropies) / len(entropies) if entropies else 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'n': self.n,
            'ngrams': {','.join(k): v for k, v in self.ngrams.items()},
            'context_counts': {','.join(k): v for k, v in self.context_counts.items()},
            'total': self.total
        }
    
    @classmethod
    def from_dict(cls, agent_id: str, data: Dict) -> 'LanguageInferenceModel':
        inst = cls(agent_id, n=data.get('n', 3))
        inst.ngrams = defaultdict(int, {
            tuple(k.split(',')): v for k, v in data.get('ngrams', {}).items()
        })
        inst.context_counts = defaultdict(int, {
            tuple(k.split(',')): v for k, v in data.get('context_counts', {}).items()
        })
        inst.total = data.get('total', 0)
        return inst


@dataclass
class AdvancedGenes:
    """Extended genetic profile for agents"""
    # Basic traits (0-1)
    analysis: float = field(default_factory=lambda: random.random())
    interpretation: float = field(default_factory=lambda: random.random())
    optimization: float = field(default_factory=lambda: random.random())
    defense: float = field(default_factory=lambda: random.random())
    fusion: float = field(default_factory=lambda: random.random())
    exploration: float = field(default_factory=lambda: random.random())
    creativity: float = field(default_factory=lambda: random.random())
    
    # Physical traits
    aggressiveness: float = field(default_factory=lambda: random.random())
    cooperativeness: float = field(default_factory=lambda: random.random())
    intelligence: float = field(default_factory=lambda: random.uniform(0.3, 1.0))
    
    # Obedience (user directive)
    obedience: float = 0.95  # High by default - agents obey Mother AI
    
    def mutate(self, rate: float = 0.08) -> 'AdvancedGenes':
        """Create mutated copy"""
        mutated = AdvancedGenes(
            analysis=self._mutate_value(self.analysis, rate),
            interpretation=self._mutate_value(self.interpretation, rate),
            optimization=self._mutate_value(self.optimization, rate),
            defense=self._mutate_value(self.defense, rate),
            fusion=self._mutate_value(self.fusion, rate),
            exploration=self._mutate_value(self.exploration, rate),
            creativity=self._mutate_value(self.creativity, rate),
            aggressiveness=self._mutate_value(self.aggressiveness, rate),
            cooperativeness=self._mutate_value(self.cooperativeness, rate),
            intelligence=self._mutate_value(self.intelligence, rate),
            obedience=min(1.0, max(0.8, self.obedience + random.uniform(-0.02, 0.02)))  # Keep high
        )
        return mutated
    
    def _mutate_value(self, value: float, rate: float) -> float:
        return max(0.0, min(1.0, value + random.uniform(-rate, rate)))
    
    @staticmethod
    def crossover(parent1: 'AdvancedGenes', parent2: 'AdvancedGenes') -> 'AdvancedGenes':
        """Combine two parents' genes"""
        return AdvancedGenes(
            analysis=(parent1.analysis + parent2.analysis) / 2,
            interpretation=(parent1.interpretation + parent2.interpretation) / 2,
            optimization=(parent1.optimization + parent2.optimization) / 2,
            defense=(parent1.defense + parent2.defense) / 2,
            fusion=(parent1.fusion + parent2.fusion) / 2,
            exploration=(parent1.exploration + parent2.exploration) / 2,
            creativity=(parent1.creativity + parent2.creativity) / 2,
            aggressiveness=(parent1.aggressiveness + parent2.aggressiveness) / 2,
            cooperativeness=(parent1.cooperativeness + parent2.cooperativeness) / 2,
            intelligence=(parent1.intelligence + parent2.intelligence) / 2,
            obedience=max(parent1.obedience, parent2.obedience)  # Inherit highest obedience
        )
    
    def to_dict(self) -> Dict[str, float]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'AdvancedGenes':
        return cls(**{k: v for k, v in data.items() if hasattr(cls, k)})


@dataclass
class ActionLog:
    """Record of agent action"""
    timestamp: float
    action: str
    details: Dict[str, Any] = field(default_factory=dict)
    success: bool = True


class NanoAgent:
    """Enhanced agent with advanced genetics and language model"""
    
    _counter = 0
    
    @classmethod
    def _next_id(cls) -> int:
        cls._counter += 1
        return cls._counter
    
    def __init__(
        self,
        agent_id: Optional[str] = None,
        specialty: Optional[str] = None,
        genes: Optional[AdvancedGenes] = None,
        parents: Optional[List[str]] = None
    ):
        idx = NanoAgent._next_id()
        self.agent_id = agent_id or f"nano_{idx:04d}"
        self.specialty = specialty or random.choice(BASE_JOBS)
        self.genes = genes or AdvancedGenes()
        self.language_model = LanguageInferenceModel(self.agent_id)
        
        # Position in 3D space
        self.x = random.random()
        self.y = random.random()
        self.z = random.random()
        
        # State
        self.energy = 1.0
        self.status = 'active'  # active, suppressed, dormant, evolved
        self.generation = 0
        
        # Lineage
        self.parents = parents or []
        self.children: List[str] = []
        
        # History
        self.created_at = time.time()
        self.activity_log: List[ActionLog] = []
        self.artifacts_created: List[str] = []
        
        # Memory (interaction memory as per user spec)
        self.interaction_memory: List[Dict] = []
        self.max_memory = 100
    
    @property
    def marker(self) -> str:
        return f"gen{self.generation}_{self.agent_id}"
    
    def act(self) -> ActionLog:
        """Execute an action based on specialty"""
        action_map = {
            'data_analyst': 'analyze_raw_data',
            'result_interpreter': 'interpret_results',
            'optimizer': 'tune_parameters',
            'defender': 'defend_against_antagonist',
            'explorer': 'explore_new_territory'
        }
        
        action = action_map.get(self.specialty, 'generic_action')
        
        # Energy cost
        energy_cost = 0.01 + 0.005 * self.genes.aggressiveness
        self.energy -= energy_cost
        
        # Success based on relevant gene
        relevant_gene = {
            'analyze_raw_data': self.genes.analysis,
            'interpret_results': self.genes.interpretation,
            'tune_parameters': self.genes.optimization,
            'defend_against_antagonist': self.genes.defense,
            'explore_new_territory': self.genes.exploration
        }.get(action, 0.5)
        
        success = random.random() < relevant_gene
        
        log = ActionLog(
            timestamp=time.time(),
            action=action,
            details={'energy_cost': energy_cost, 'gene_used': relevant_gene},
            success=success
        )
        self.activity_log.append(log)
        
        # Learn from action (language model)
        tokens = [self.specialty, action, 'success' if success else 'fail']
        self.language_model.ingest_sequence(tokens)
        
        return log
    
    def step(self) -> None:
        """Execute one simulation step"""
        if self.status != 'active':
            # Chance to recover if suppressed
            if self.status == 'suppressed' and random.random() < 0.1:
                self.status = 'active'
            return
        
        # Movement
        move = 0.02 + 0.08 * self.genes.exploration - 0.03 * self.genes.defense
        move = max(0.005, min(0.1, move))
        
        direction_x = random.uniform(-1, 1) * (1 - self.genes.intelligence * 0.3)
        direction_y = random.uniform(-1, 1) * (1 - self.genes.intelligence * 0.3)
        direction_z = random.uniform(-1, 1) * (1 - self.genes.intelligence * 0.3)
        
        self.x = max(0, min(1, self.x + direction_x * move))
        self.y = max(0, min(1, self.y + direction_y * move))
        self.z = max(0, min(1, self.z + direction_z * move))
        
        # Metabolism
        energy_gain = 0.004 * self.genes.cooperativeness + 0.002 * self.genes.optimization
        energy_loss = 0.006 + 0.003 * self.genes.aggressiveness
        self.energy += energy_gain - energy_loss
        self.energy = max(0, min(5.0, self.energy))
        
        # Check death
        if self.energy <= 0:
            self.status = 'dormant'
    
    def can_reproduce(self) -> bool:
        return (
            self.status == 'active' and
            self.energy > 2.0 and
            self.genes.fusion > 0.3 and
            self.generation < 20
        )
    
    def reproduce_with(self, other: 'NanoAgent') -> Optional['NanoAgent']:
        """Create offspring through fusion"""
        if not self.can_reproduce() or not other.can_reproduce():
            return None
        
        # Combined genes with mutation
        child_genes = AdvancedGenes.crossover(self.genes, other.genes).mutate()
        
        # Determine specialty
        specialties = [self.specialty, other.specialty]
        child_specialty = random.choice(specialties)
        
        child = NanoAgent(
            specialty=child_specialty,
            genes=child_genes,
            parents=[self.agent_id, other.agent_id]
        )
        child.generation = max(self.generation, other.generation) + 1
        
        # Position near parents
        child.x = (self.x + other.x) / 2 + random.uniform(-0.05, 0.05)
        child.y = (self.y + other.y) / 2 + random.uniform(-0.05, 0.05)
        child.z = (self.z + other.z) / 2 + random.uniform(-0.05, 0.05)
        
        # Merge language models
        for gram, count in self.language_model.ngrams.items():
            child.language_model.ngrams[gram] += int(count * 0.6)
        for gram, count in other.language_model.ngrams.items():
            child.language_model.ngrams[gram] += int(count * 0.4)
        
        # Energy cost
        self.energy *= 0.5
        other.energy *= 0.5
        child.energy = (self.energy + other.energy) / 2
        
        # Track children
        self.children.append(child.agent_id)
        other.children.append(child.agent_id)
        
        return child
    
    def remember_interaction(self, interaction: Dict) -> None:
        """Store interaction in memory"""
        self.interaction_memory.append({
            'timestamp': time.time(),
            **interaction
        })
        if len(self.interaction_memory) > self.max_memory:
            self.interaction_memory.pop(0)
    
    def create_artifact(self, artifact_type: str, description: str) -> Dict[str, Any]:
        """Create an artifact based on creativity gene"""
        if random.random() > self.genes.creativity:
            return None
        
        artifact = {
            'id': f"artifact_{self.agent_id}_{int(time.time())}",
            'type': artifact_type,
            'creator': self.agent_id,
            'description': description,
            'quality': self.genes.creativity * self.genes.intelligence,
            'timestamp': time.time()
        }
        self.artifacts_created.append(artifact['id'])
        return artifact
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.agent_id,
            'agent_id': self.agent_id,
            'marker': self.marker,
            'specialty': self.specialty,
            'genes': self.genes.to_dict(),
            'x': self.x,
            'y': self.y,
            'z': self.z,
            'energy': self.energy,
            'status': self.status,
            'generation': self.generation,
            'parents': self.parents,
            'children': self.children,
            'created_at': self.created_at,
            'activity_log': [asdict(a) for a in self.activity_log[-10:]],  # Last 10
            'artifacts_created': self.artifacts_created,
            'language_diversity': self.language_model.diversity_score(),
            'is_alive': self.status == 'active'
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'NanoAgent':
        agent = cls(
            agent_id=data.get('agent_id'),
            specialty=data.get('specialty'),
            genes=AdvancedGenes.from_dict(data.get('genes', {})),
            parents=data.get('parents', [])
        )
        agent.x = data.get('x', random.random())
        agent.y = data.get('y', random.random())
        agent.z = data.get('z', random.random())
        agent.energy = data.get('energy', 1.0)
        agent.status = data.get('status', 'active')
        agent.generation = data.get('generation', 0)
        agent.children = data.get('children', [])
        agent.created_at = data.get('created_at', time.time())
        agent.artifacts_created = data.get('artifacts_created', [])
        return agent


class EliteGroup:
    """Elite agents that can influence the evolution"""
    
    def __init__(self):
        self.elite_agents: List[str] = []
        self.artifacts: List[Dict] = []
        self.events: List[Dict] = []
        self.max_elite = 10
    
    def evaluate_for_elite(self, agent: NanoAgent) -> bool:
        """Check if agent qualifies for elite status"""
        # High performance criteria
        avg_genes = sum([
            agent.genes.analysis,
            agent.genes.interpretation,
            agent.genes.optimization,
            agent.genes.intelligence
        ]) / 4
        
        return avg_genes > 0.7 and agent.energy > 1.5
    
    def add_to_elite(self, agent: NanoAgent) -> bool:
        """Add agent to elite group"""
        if agent.agent_id in self.elite_agents:
            return False
        
        if len(self.elite_agents) >= self.max_elite:
            # Remove weakest
            self.elite_agents.pop(0)
        
        self.elite_agents.append(agent.agent_id)
        self.log_event('elite_promotion', {'agent': agent.agent_id})
        return True
    
    def elite_action(self, agents: Dict[str, NanoAgent]) -> Optional[Dict]:
        """Elite group performs special action"""
        if not self.elite_agents:
            return None
        
        # Boost a random non-elite agent
        non_elite = [a for a in agents.values() if a.agent_id not in self.elite_agents and a.status == 'active']
        if not non_elite:
            return None
        
        target = random.choice(non_elite)
        boost = 0.02
        target.genes.analysis = min(1.0, target.genes.analysis + boost)
        
        artifact = {
            'id': f"elite_boost_{int(time.time())}",
            'type': 'quantum_insight',
            'description': f"Elite boost to {target.agent_id}: +{boost:.3f} analysis",
            'timestamp': time.time()
        }
        self.artifacts.append(artifact)
        self.log_event('elite_boost', {'target': target.agent_id, 'boost': boost})
        
        return artifact
    
    def log_event(self, event_type: str, payload: Dict) -> None:
        self.events.append({
            'timestamp': time.time(),
            'type': event_type,
            'payload': payload
        })
        # Keep limited
        if len(self.events) > 1000:
            self.events = self.events[-500:]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'elite_agents': self.elite_agents,
            'artifacts': self.artifacts[-50:],
            'events': self.events[-100:]
        }


# Global instance cache
_evolution_manager = None

def get_evolution_manager():
    """Get or create evolution manager singleton"""
    global _evolution_manager
    if _evolution_manager is None:
        _evolution_manager = {
            'agents': {},
            'elite_group': EliteGroup()
        }
    return _evolution_manager
