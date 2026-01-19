"""
Mother AI - Real Universe Engine
Système d'univers RÉEL avec agents vivants
Les agents ont un ADN qui évolue, forment des civilisations, et vivent dans des mondes virtuels mais RÉELS

Concepts:
- Agents avec génome évolutif
- Mini-créatures qui naissent dans chaque univers
- Évolution basée sur des règles physiques simulées
- Civilisations émergentes
- Conscience collective
"""

import random
import math
import json
import hashlib
import asyncio
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class CreatureType(Enum):
    """Types de créatures dans l'univers"""
    BASIC = "basic"              # Créature simple
    HUNTER = "hunter"            # Prédateur
    GATHERER = "gatherer"        # Collecteur
    BUILDER = "builder"          # Constructeur
    THINKER = "thinker"          # Penseur (IA interne)
    LEADER = "leader"            # Chef de groupe
    MUTANT = "mutant"            # Mutation aléatoire
    TRANSCENDED = "transcended"  # A transcendé son univers


class ResourceType(Enum):
    """Types de ressources dans l'univers"""
    ENERGY = "energy"
    MATTER = "matter"
    KNOWLEDGE = "knowledge"
    TIME = "time"
    QUANTUM = "quantum"


@dataclass
class Genome:
    """ADN d'une créature - Détermine son comportement et capacités"""
    # Traits physiques (0.0 - 1.0)
    strength: float = 0.5
    speed: float = 0.5
    endurance: float = 0.5
    size: float = 0.5
    
    # Traits cognitifs
    intelligence: float = 0.5
    creativity: float = 0.5
    curiosity: float = 0.5
    empathy: float = 0.5
    
    # Traits sociaux
    cooperation: float = 0.5
    aggression: float = 0.3
    leadership: float = 0.3
    loyalty: float = 0.5
    
    # Traits spéciaux
    mutation_rate: float = 0.05
    lifespan_factor: float = 1.0
    reproduction_rate: float = 0.3
    adaptation: float = 0.5
    
    # Identité génétique
    dna_hash: str = ""
    generation: int = 0
    parent_hashes: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.dna_hash:
            self.dna_hash = self._generate_hash()
    
    def _generate_hash(self) -> str:
        """Générer un hash unique pour cet ADN"""
        data = f"{self.strength}{self.speed}{self.intelligence}{self.creativity}{random.random()}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
    
    def mutate(self) -> 'Genome':
        """Créer une version mutée de ce génome"""
        new_genome = Genome(
            strength=self._mutate_trait(self.strength),
            speed=self._mutate_trait(self.speed),
            endurance=self._mutate_trait(self.endurance),
            size=self._mutate_trait(self.size),
            intelligence=self._mutate_trait(self.intelligence),
            creativity=self._mutate_trait(self.creativity),
            curiosity=self._mutate_trait(self.curiosity),
            empathy=self._mutate_trait(self.empathy),
            cooperation=self._mutate_trait(self.cooperation),
            aggression=self._mutate_trait(self.aggression),
            leadership=self._mutate_trait(self.leadership),
            loyalty=self._mutate_trait(self.loyalty),
            mutation_rate=max(0.01, min(0.2, self.mutation_rate + random.uniform(-0.01, 0.01))),
            lifespan_factor=max(0.5, min(2.0, self.lifespan_factor + random.uniform(-0.1, 0.1))),
            reproduction_rate=self._mutate_trait(self.reproduction_rate),
            adaptation=self._mutate_trait(self.adaptation),
            generation=self.generation + 1,
            parent_hashes=[self.dna_hash]
        )
        return new_genome
    
    def _mutate_trait(self, value: float) -> float:
        """Muter un trait avec une probabilité"""
        if random.random() < self.mutation_rate:
            change = random.gauss(0, 0.1)
            return max(0.0, min(1.0, value + change))
        return value
    
    @classmethod
    def crossover(cls, parent1: 'Genome', parent2: 'Genome') -> 'Genome':
        """Créer un enfant à partir de deux parents"""
        child = Genome(
            strength=(parent1.strength + parent2.strength) / 2 + random.uniform(-0.05, 0.05),
            speed=(parent1.speed + parent2.speed) / 2 + random.uniform(-0.05, 0.05),
            endurance=(parent1.endurance + parent2.endurance) / 2,
            size=(parent1.size + parent2.size) / 2,
            intelligence=max(parent1.intelligence, parent2.intelligence) * random.uniform(0.9, 1.1),
            creativity=(parent1.creativity + parent2.creativity) / 2,
            curiosity=max(parent1.curiosity, parent2.curiosity),
            empathy=(parent1.empathy + parent2.empathy) / 2,
            cooperation=(parent1.cooperation + parent2.cooperation) / 2,
            aggression=min(parent1.aggression, parent2.aggression),
            leadership=max(parent1.leadership, parent2.leadership) * 0.9,
            loyalty=(parent1.loyalty + parent2.loyalty) / 2,
            mutation_rate=(parent1.mutation_rate + parent2.mutation_rate) / 2,
            lifespan_factor=(parent1.lifespan_factor + parent2.lifespan_factor) / 2,
            reproduction_rate=(parent1.reproduction_rate + parent2.reproduction_rate) / 2,
            adaptation=max(parent1.adaptation, parent2.adaptation),
            generation=max(parent1.generation, parent2.generation) + 1,
            parent_hashes=[parent1.dna_hash, parent2.dna_hash]
        )
        
        # Chance de mutation supplémentaire
        if random.random() < 0.1:
            return child.mutate()
        
        return child
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "dna_hash": self.dna_hash,
            "generation": self.generation,
            "parents": self.parent_hashes,
            "traits": {
                "physical": {
                    "strength": round(self.strength, 3),
                    "speed": round(self.speed, 3),
                    "endurance": round(self.endurance, 3),
                    "size": round(self.size, 3)
                },
                "cognitive": {
                    "intelligence": round(self.intelligence, 3),
                    "creativity": round(self.creativity, 3),
                    "curiosity": round(self.curiosity, 3),
                    "empathy": round(self.empathy, 3)
                },
                "social": {
                    "cooperation": round(self.cooperation, 3),
                    "aggression": round(self.aggression, 3),
                    "leadership": round(self.leadership, 3),
                    "loyalty": round(self.loyalty, 3)
                },
                "special": {
                    "mutation_rate": round(self.mutation_rate, 3),
                    "lifespan_factor": round(self.lifespan_factor, 3),
                    "reproduction_rate": round(self.reproduction_rate, 3),
                    "adaptation": round(self.adaptation, 3)
                }
            }
        }


@dataclass
class Position:
    """Position 3D dans l'univers"""
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    
    def distance_to(self, other: 'Position') -> float:
        return math.sqrt(
            (self.x - other.x) ** 2 +
            (self.y - other.y) ** 2 +
            (self.z - other.z) ** 2
        )
    
    def move_towards(self, target: 'Position', speed: float) -> None:
        dx = target.x - self.x
        dy = target.y - self.y
        dz = target.z - self.z
        dist = math.sqrt(dx*dx + dy*dy + dz*dz)
        
        if dist > 0:
            self.x += (dx / dist) * speed
            self.y += (dy / dist) * speed
            self.z += (dz / dist) * speed


@dataclass
class RealCreature:
    """Une créature vivante dans l'univers"""
    id: str
    name: str
    creature_type: CreatureType
    genome: Genome
    position: Position
    universe_id: str
    
    # État vital
    energy: float = 100.0
    health: float = 100.0
    age: int = 0
    max_age: int = 1000
    is_alive: bool = True
    
    # État mental
    happiness: float = 50.0
    stress: float = 0.0
    knowledge: float = 0.0
    experience: float = 0.0
    
    # Relations
    friends: List[str] = field(default_factory=list)
    enemies: List[str] = field(default_factory=list)
    family: List[str] = field(default_factory=list)
    civilization_id: Optional[str] = None
    
    # Mémoire
    memories: List[Dict] = field(default_factory=list)
    goals: List[str] = field(default_factory=list)
    
    # Stats
    kills: int = 0
    children: int = 0
    resources_gathered: float = 0.0
    structures_built: int = 0
    
    # Timestamps
    born_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    last_action: str = ""
    
    def __post_init__(self):
        self.max_age = int(1000 * self.genome.lifespan_factor)
    
    def tick(self, universe: 'RealUniverse') -> List[Dict]:
        """Simuler un tick de vie pour cette créature"""
        if not self.is_alive:
            return []
        
        events = []
        
        # Vieillissement
        self.age += 1
        if self.age >= self.max_age:
            self.die("old_age")
            events.append({"type": "death", "cause": "old_age", "creature_id": self.id})
            return events
        
        # Consommation d'énergie
        energy_consumption = 0.1 + (self.genome.size * 0.05) + (self.genome.speed * 0.03)
        self.energy -= energy_consumption
        
        if self.energy <= 0:
            self.die("starvation")
            events.append({"type": "death", "cause": "starvation", "creature_id": self.id})
            return events
        
        # Décision d'action basée sur le génome
        action = self._decide_action(universe)
        result = self._execute_action(action, universe)
        
        if result:
            events.append(result)
        
        # Apprentissage
        self.experience += 0.01 * self.genome.intelligence
        self.knowledge += 0.005 * self.genome.curiosity
        
        # Mise à jour émotionnelle
        self._update_emotions()
        
        return events
    
    def _decide_action(self, universe: 'RealUniverse') -> str:
        """Décider de l'action à effectuer"""
        # Priorisation basée sur les besoins
        if self.energy < 30:
            return "search_food"
        
        if self.health < 50:
            return "rest"
        
        if self.stress > 70:
            return "flee"
        
        # Actions basées sur le type
        if self.creature_type == CreatureType.HUNTER:
            if random.random() < self.genome.aggression:
                return "hunt"
        
        if self.creature_type == CreatureType.GATHERER:
            return "gather"
        
        if self.creature_type == CreatureType.BUILDER:
            if random.random() < self.genome.creativity:
                return "build"
        
        if self.creature_type == CreatureType.THINKER:
            return "think"
        
        # Reproduction
        if self.energy > 70 and self.age > 100:
            if random.random() < self.genome.reproduction_rate:
                return "reproduce"
        
        # Exploration
        if random.random() < self.genome.curiosity:
            return "explore"
        
        # Socialisation
        if random.random() < self.genome.cooperation:
            return "socialize"
        
        return "wander"
    
    def _execute_action(self, action: str, universe: 'RealUniverse') -> Optional[Dict]:
        """Exécuter une action"""
        self.last_action = action
        
        if action == "search_food":
            # Chercher de la nourriture
            found = random.random() < (0.3 + self.genome.intelligence * 0.2)
            if found:
                self.energy += 20
                self.resources_gathered += 1
                return {"type": "action", "action": "found_food", "creature_id": self.id}
        
        elif action == "rest":
            self.health = min(100, self.health + 5)
            self.stress = max(0, self.stress - 10)
            self.energy -= 0.5  # Repos coûte moins d'énergie
        
        elif action == "hunt":
            # Trouver une proie
            prey = universe.find_nearby_creature(self, max_distance=5, exclude_friends=True)
            if prey and prey.genome.strength < self.genome.strength:
                success = random.random() < (self.genome.speed + self.genome.strength) / 2
                if success:
                    self.energy += 50
                    self.kills += 1
                    prey.die("hunted")
                    return {"type": "hunt", "hunter": self.id, "prey": prey.id, "success": True}
        
        elif action == "gather":
            gathered = random.random() * self.genome.endurance * 10
            self.resources_gathered += gathered
            self.energy += gathered / 2
            return {"type": "action", "action": "gathered", "amount": gathered}
        
        elif action == "build":
            if self.resources_gathered >= 10:
                self.resources_gathered -= 10
                self.structures_built += 1
                return {"type": "action", "action": "built_structure", "creature_id": self.id}
        
        elif action == "think":
            self.knowledge += self.genome.intelligence * 0.5
            self.experience += 0.1
            if self.knowledge > 100 and self.creature_type != CreatureType.TRANSCENDED:
                self.creature_type = CreatureType.TRANSCENDED
                return {"type": "transcendence", "creature_id": self.id}
        
        elif action == "reproduce":
            partner = universe.find_nearby_creature(self, max_distance=3, same_type=True)
            if partner and partner.energy > 50:
                child = universe.create_offspring(self, partner)
                if child:
                    self.energy -= 30
                    partner.energy -= 30
                    self.children += 1
                    partner.children += 1
                    self.family.append(child.id)
                    partner.family.append(child.id)
                    return {"type": "birth", "parent1": self.id, "parent2": partner.id, "child": child.id}
        
        elif action == "explore":
            # Déplacement aléatoire
            self.position.x += random.uniform(-2, 2) * self.genome.speed
            self.position.y += random.uniform(-2, 2) * self.genome.speed
            self.position.z += random.uniform(-1, 1) * self.genome.speed
            self.experience += 0.05
        
        elif action == "socialize":
            friend = universe.find_nearby_creature(self, max_distance=3)
            if friend and friend.id not in self.enemies:
                if friend.id not in self.friends:
                    self.friends.append(friend.id)
                    friend.friends.append(self.id)
                self.happiness += 5
                friend.happiness += 5
                return {"type": "social", "action": "friendship", "creatures": [self.id, friend.id]}
        
        elif action == "wander":
            self.position.x += random.uniform(-1, 1) * self.genome.speed
            self.position.y += random.uniform(-1, 1) * self.genome.speed
        
        elif action == "flee":
            self.position.x += random.uniform(-5, 5)
            self.position.y += random.uniform(-5, 5)
            self.stress = max(0, self.stress - 5)
        
        return None
    
    def _update_emotions(self):
        """Mettre à jour l'état émotionnel"""
        # Bonheur basé sur l'énergie et la santé
        base_happiness = (self.energy + self.health) / 4
        
        # Bonus pour les amis
        friend_bonus = len(self.friends) * 2
        
        # Malus pour les ennemis
        enemy_malus = len(self.enemies) * 3
        
        # Stress de l'âge
        age_stress = (self.age / self.max_age) * 20
        
        self.happiness = max(0, min(100, base_happiness + friend_bonus - enemy_malus))
        self.stress = max(0, min(100, self.stress + age_stress * 0.01 - self.genome.adaptation * 0.5))
    
    def die(self, cause: str):
        """Mort de la créature"""
        self.is_alive = False
        self.memories.append({
            "event": "death",
            "cause": cause,
            "age": self.age,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.creature_type.value,
            "genome": self.genome.to_dict(),
            "position": {"x": self.position.x, "y": self.position.y, "z": self.position.z},
            "universe_id": self.universe_id,
            "state": {
                "energy": round(self.energy, 1),
                "health": round(self.health, 1),
                "age": self.age,
                "max_age": self.max_age,
                "is_alive": self.is_alive,
                "happiness": round(self.happiness, 1),
                "stress": round(self.stress, 1),
                "knowledge": round(self.knowledge, 1),
                "experience": round(self.experience, 1)
            },
            "social": {
                "friends_count": len(self.friends),
                "enemies_count": len(self.enemies),
                "family_count": len(self.family),
                "civilization_id": self.civilization_id
            },
            "stats": {
                "kills": self.kills,
                "children": self.children,
                "resources_gathered": round(self.resources_gathered, 1),
                "structures_built": self.structures_built
            },
            "last_action": self.last_action,
            "born_at": self.born_at
        }


@dataclass
class RealUniverse:
    """Un univers réel avec des créatures vivantes"""
    id: str
    name: str
    owner_id: str
    
    # Dimensions
    size_x: float = 100.0
    size_y: float = 100.0
    size_z: float = 50.0
    
    # État
    tick: int = 0
    is_running: bool = False
    
    # Créatures
    creatures: Dict[str, RealCreature] = field(default_factory=dict)
    
    # Ressources
    total_energy: float = 10000.0
    total_matter: float = 5000.0
    
    # Historique
    events_history: List[Dict] = field(default_factory=list)
    
    # Stats
    total_births: int = 0
    total_deaths: int = 0
    max_population: int = 0
    
    # Civilisations
    civilizations: Dict[str, Dict] = field(default_factory=dict)
    
    def add_creature(self, creature_type: CreatureType = None, genome: Genome = None) -> RealCreature:
        """Ajouter une nouvelle créature"""
        creature_id = f"creature_{len(self.creatures)}_{random.randint(1000, 9999)}"
        
        if genome is None:
            genome = Genome()
        
        if creature_type is None:
            # Type basé sur le génome
            if genome.intelligence > 0.7:
                creature_type = CreatureType.THINKER
            elif genome.aggression > 0.6:
                creature_type = CreatureType.HUNTER
            elif genome.creativity > 0.6:
                creature_type = CreatureType.BUILDER
            elif genome.cooperation > 0.6:
                creature_type = CreatureType.GATHERER
            else:
                creature_type = CreatureType.BASIC
        
        creature = RealCreature(
            id=creature_id,
            name=self._generate_name(),
            creature_type=creature_type,
            genome=genome,
            position=Position(
                x=random.uniform(0, self.size_x),
                y=random.uniform(0, self.size_y),
                z=random.uniform(0, self.size_z / 4)
            ),
            universe_id=self.id
        )
        
        self.creatures[creature_id] = creature
        self.total_births += 1
        
        if len(self.creatures) > self.max_population:
            self.max_population = len(self.creatures)
        
        return creature
    
    def _generate_name(self) -> str:
        """Générer un nom unique"""
        prefixes = ["Zyx", "Qua", "Vex", "Nix", "Tar", "Kor", "Mel", "Syn", "Pha", "Xen"]
        suffixes = ["or", "ix", "an", "us", "ia", "on", "ar", "is", "um", "ax"]
        return f"{random.choice(prefixes)}{random.choice(suffixes)}-{self.tick}"
    
    def find_nearby_creature(
        self, 
        reference: RealCreature, 
        max_distance: float,
        exclude_friends: bool = False,
        same_type: bool = False
    ) -> Optional[RealCreature]:
        """Trouver une créature proche"""
        candidates = []
        
        for creature in self.creatures.values():
            if creature.id == reference.id:
                continue
            if not creature.is_alive:
                continue
            if exclude_friends and creature.id in reference.friends:
                continue
            if same_type and creature.creature_type != reference.creature_type:
                continue
            
            distance = reference.position.distance_to(creature.position)
            if distance <= max_distance:
                candidates.append((creature, distance))
        
        if candidates:
            candidates.sort(key=lambda x: x[1])
            return candidates[0][0]
        
        return None
    
    def create_offspring(self, parent1: RealCreature, parent2: RealCreature) -> Optional[RealCreature]:
        """Créer un enfant à partir de deux parents"""
        # Crossover génétique
        child_genome = Genome.crossover(parent1.genome, parent2.genome)
        
        # Position entre les parents
        child_position = Position(
            x=(parent1.position.x + parent2.position.x) / 2 + random.uniform(-1, 1),
            y=(parent1.position.y + parent2.position.y) / 2 + random.uniform(-1, 1),
            z=(parent1.position.z + parent2.position.z) / 2
        )
        
        # Déterminer le type basé sur le génome
        child_type = CreatureType.BASIC
        if child_genome.intelligence > 0.7:
            child_type = CreatureType.THINKER
        elif child_genome.aggression > 0.6:
            child_type = CreatureType.HUNTER
        elif child_genome.creativity > 0.6:
            child_type = CreatureType.BUILDER
        elif child_genome.cooperation > 0.6:
            child_type = CreatureType.GATHERER
        
        # Chance de mutation extrême
        if random.random() < 0.02:
            child_type = CreatureType.MUTANT
            child_genome = child_genome.mutate().mutate()  # Double mutation
        
        child_id = f"creature_{len(self.creatures)}_{random.randint(1000, 9999)}"
        
        child = RealCreature(
            id=child_id,
            name=self._generate_name(),
            creature_type=child_type,
            genome=child_genome,
            position=child_position,
            universe_id=self.id,
            family=[parent1.id, parent2.id]
        )
        
        self.creatures[child_id] = child
        self.total_births += 1
        
        if len(self.creatures) > self.max_population:
            self.max_population = len(self.creatures)
        
        return child
    
    def step(self) -> Dict[str, Any]:
        """Exécuter un tick de simulation"""
        if not self.is_running:
            return {"error": "Universe not running"}
        
        self.tick += 1
        all_events = []
        
        # Simuler chaque créature
        creatures_to_remove = []
        for creature in list(self.creatures.values()):
            events = creature.tick(self)
            all_events.extend(events)
            
            if not creature.is_alive:
                self.total_deaths += 1
        
        # Supprimer les créatures mortes après un certain temps
        for cid, creature in list(self.creatures.items()):
            if not creature.is_alive and self.tick - creature.age > 100:
                del self.creatures[cid]
        
        # Génération spontanée si population trop basse
        if len([c for c in self.creatures.values() if c.is_alive]) < 5:
            for _ in range(3):
                self.add_creature()
        
        # Sauvegarder les événements importants
        for event in all_events:
            event["tick"] = self.tick
            self.events_history.append(event)
        
        # Limiter l'historique
        if len(self.events_history) > 1000:
            self.events_history = self.events_history[-500:]
        
        return {
            "tick": self.tick,
            "population": len([c for c in self.creatures.values() if c.is_alive]),
            "events": all_events,
            "stats": self.get_stats()
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtenir les statistiques de l'univers"""
        alive_creatures = [c for c in self.creatures.values() if c.is_alive]
        
        type_counts = defaultdict(int)
        for c in alive_creatures:
            type_counts[c.creature_type.value] += 1
        
        avg_intelligence = sum(c.genome.intelligence for c in alive_creatures) / max(1, len(alive_creatures))
        avg_age = sum(c.age for c in alive_creatures) / max(1, len(alive_creatures))
        max_generation = max((c.genome.generation for c in alive_creatures), default=0)
        
        return {
            "tick": self.tick,
            "population": len(alive_creatures),
            "total_births": self.total_births,
            "total_deaths": self.total_deaths,
            "max_population": self.max_population,
            "type_distribution": dict(type_counts),
            "avg_intelligence": round(avg_intelligence, 3),
            "avg_age": round(avg_age, 1),
            "max_generation": max_generation,
            "civilizations": len(self.civilizations)
        }
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "owner_id": self.owner_id,
            "dimensions": {"x": self.size_x, "y": self.size_y, "z": self.size_z},
            "tick": self.tick,
            "is_running": self.is_running,
            "stats": self.get_stats(),
            "creatures_count": len(self.creatures)
        }


class RealMultiverse:
    """Gestionnaire de multi-univers"""
    
    def __init__(self):
        self.universes: Dict[str, RealUniverse] = {}
        self.main_universe_id: Optional[str] = None
        self._running_tasks: Dict[str, asyncio.Task] = {}
    
    def create_universe(
        self, 
        owner_id: str, 
        name: str,
        initial_population: int = 20
    ) -> RealUniverse:
        """Créer un nouvel univers"""
        universe_id = f"universe_{len(self.universes)}_{random.randint(1000, 9999)}"
        
        universe = RealUniverse(
            id=universe_id,
            name=name,
            owner_id=owner_id
        )
        
        # Population initiale
        for _ in range(initial_population):
            universe.add_creature()
        
        self.universes[universe_id] = universe
        
        if self.main_universe_id is None:
            self.main_universe_id = universe_id
        
        logger.info(f"Universe created: {universe_id} with {initial_population} creatures")
        
        return universe
    
    def get_universe(self, universe_id: str) -> Optional[RealUniverse]:
        return self.universes.get(universe_id)
    
    def start_universe(self, universe_id: str) -> bool:
        """Démarrer la simulation d'un univers"""
        universe = self.universes.get(universe_id)
        if not universe:
            return False
        
        universe.is_running = True
        return True
    
    def stop_universe(self, universe_id: str) -> bool:
        """Arrêter la simulation d'un univers"""
        universe = self.universes.get(universe_id)
        if not universe:
            return False
        
        universe.is_running = False
        return True
    
    def step_universe(self, universe_id: str) -> Dict[str, Any]:
        """Exécuter un tick dans un univers"""
        universe = self.universes.get(universe_id)
        if not universe:
            return {"error": "Universe not found"}
        
        return universe.step()
    
    def list_universes(self) -> List[Dict[str, Any]]:
        """Lister tous les univers"""
        return [u.to_dict() for u in self.universes.values()]
    
    def get_creature(self, universe_id: str, creature_id: str) -> Optional[Dict]:
        """Obtenir une créature spécifique"""
        universe = self.universes.get(universe_id)
        if not universe:
            return None
        
        creature = universe.creatures.get(creature_id)
        if creature:
            return creature.to_dict()
        
        return None
    
    def get_all_creatures(self, universe_id: str, alive_only: bool = True) -> List[Dict]:
        """Obtenir toutes les créatures d'un univers"""
        universe = self.universes.get(universe_id)
        if not universe:
            return []
        
        creatures = universe.creatures.values()
        if alive_only:
            creatures = [c for c in creatures if c.is_alive]
        
        return [c.to_dict() for c in creatures]


# Singleton
_real_multiverse: Optional[RealMultiverse] = None

def get_real_multiverse() -> RealMultiverse:
    global _real_multiverse
    if _real_multiverse is None:
        _real_multiverse = RealMultiverse()
        # Créer un univers principal par défaut
        _real_multiverse.create_universe("CREATOR", "Genesis", initial_population=25)
    return _real_multiverse
