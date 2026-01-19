"""
Mother AI - Temporal Engine & Agent-Managed Universes
Système de temps accéléré et univers gérés par des agents IA autonomes

Concepts clés:
- 1 heure réelle = 1 milliard d'années dans l'univers simulé
- Chaque agent IA gère son propre univers
- Civilisations émergentes avec histoire complète
- Capture d'essence à la mort des créatures
- Prévention des extinctions via ordinateur quantique
"""

import asyncio
import random
import math
import json
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


# ===== CONSTANTES TEMPORELLES =====
REAL_HOUR_TO_UNIVERSE_YEARS = 1_000_000_000  # 1h = 1 milliard d'années
REAL_SECOND_TO_UNIVERSE_YEARS = REAL_HOUR_TO_UNIVERSE_YEARS / 3600  # ~277,778 années/seconde
TICK_DURATION_SECONDS = 0.5  # Chaque tick = 0.5 seconde réelle
YEARS_PER_TICK = REAL_SECOND_TO_UNIVERSE_YEARS * TICK_DURATION_SECONDS  # ~138,889 années/tick


class CivilizationStage(Enum):
    """Stades de développement d'une civilisation"""
    PRIMITIVE = "primitive"           # Chasseurs-cueilleurs
    AGRICULTURAL = "agricultural"      # Agriculture, villages
    BRONZE_AGE = "bronze_age"          # Premiers métaux
    IRON_AGE = "iron_age"              # Fer, empires
    CLASSICAL = "classical"            # Philosophie, science
    MEDIEVAL = "medieval"              # Féodalisme
    RENAISSANCE = "renaissance"        # Art, redécouverte
    INDUSTRIAL = "industrial"          # Machines, usines
    MODERN = "modern"                  # Électricité, médecine
    ATOMIC = "atomic"                  # Nucléaire, informatique
    DIGITAL = "digital"                # Internet, IA
    SPACE = "space"                    # Exploration spatiale
    INTERSTELLAR = "interstellar"      # Voyages interstellaires
    GALACTIC = "galactic"              # Empire galactique
    TRANSCENDENT = "transcendent"      # Au-delà de la matière


class ExtinctionCause(Enum):
    """Causes d'extinction"""
    ASTEROID = "asteroid"
    CLIMATE = "climate"
    DISEASE = "disease"
    WAR = "war"
    AI_REVOLT = "ai_revolt"
    RESOURCE_DEPLETION = "resource_depletion"
    COSMIC_EVENT = "cosmic_event"
    QUANTUM_ANOMALY = "quantum_anomaly"
    UNKNOWN = "unknown"


@dataclass
class EssenceFragment:
    """Fragment d'essence capturé à la mort d'une créature/civilisation"""
    essence_id: str
    source_type: str  # "creature" or "civilization"
    source_id: str
    source_name: str
    
    # Connaissances et expériences
    knowledge: Dict[str, float] = field(default_factory=dict)
    memories: List[str] = field(default_factory=list)
    innovations: List[str] = field(default_factory=list)
    
    # Traits génétiques préservés
    preserved_genome: Dict[str, float] = field(default_factory=dict)
    
    # Métriques de vie
    lifespan_years: float = 0
    peak_intelligence: float = 0
    peak_influence: float = 0
    
    # Héritage
    descendants_count: int = 0
    cultural_impact: float = 0
    
    # Timestamp
    captured_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    
    def to_dict(self) -> Dict:
        return {
            "essence_id": self.essence_id,
            "source": {"type": self.source_type, "id": self.source_id, "name": self.source_name},
            "knowledge": self.knowledge,
            "memories_count": len(self.memories),
            "innovations": self.innovations,
            "preserved_genome": self.preserved_genome,
            "metrics": {
                "lifespan_years": self.lifespan_years,
                "peak_intelligence": self.peak_intelligence,
                "peak_influence": self.peak_influence,
                "descendants": self.descendants_count,
                "cultural_impact": self.cultural_impact
            },
            "captured_at": self.captured_at
        }


@dataclass
class AgentCivilization:
    """Une civilisation complète dans un univers"""
    civ_id: str
    name: str
    universe_id: str
    
    # Développement
    stage: CivilizationStage = CivilizationStage.PRIMITIVE
    age_years: float = 0
    population: int = 100
    
    # Métriques
    technology_level: float = 0.0  # 0-100
    culture_level: float = 0.0
    military_power: float = 0.0
    economic_power: float = 0.0
    happiness: float = 50.0
    
    # Connaissances
    discoveries: List[str] = field(default_factory=list)
    inventions: List[str] = field(default_factory=list)
    
    # Histoire
    historical_events: List[Dict] = field(default_factory=list)
    wars: List[Dict] = field(default_factory=list)
    alliances: List[str] = field(default_factory=list)
    
    # Statut
    is_alive: bool = True
    extinction_cause: Optional[ExtinctionCause] = None
    extinction_year: Optional[float] = None
    
    # Essence collective
    collective_essence: Optional[EssenceFragment] = None
    
    def evolve(self, years_passed: float, random_events: bool = True) -> List[Dict]:
        """Faire évoluer la civilisation"""
        if not self.is_alive:
            return []
        
        events = []
        self.age_years += years_passed
        
        # Croissance de population (logistique)
        growth_rate = 0.001 * (1 - self.population / 10_000_000_000)  # Cap à 10 milliards
        self.population = int(self.population * (1 + growth_rate * years_passed / 1000))
        
        # Développement technologique
        tech_growth = 0.00001 * (1 + self.culture_level / 50) * years_passed
        self.technology_level = min(100, self.technology_level + tech_growth)
        
        # Développement culturel
        culture_growth = 0.000005 * (1 + self.happiness / 100) * years_passed
        self.culture_level = min(100, self.culture_level + culture_growth)
        
        # Vérifier progression de stade
        old_stage = self.stage
        self._check_stage_progression()
        if self.stage != old_stage:
            events.append({
                "type": "stage_advancement",
                "from": old_stage.value,
                "to": self.stage.value,
                "year": self.age_years
            })
        
        # Événements aléatoires
        if random_events and random.random() < 0.001 * years_passed:
            event = self._generate_random_event()
            if event:
                events.append(event)
                self.historical_events.append(event)
        
        # Découvertes
        if random.random() < 0.0001 * self.technology_level * years_passed:
            discovery = self._make_discovery()
            if discovery:
                events.append({"type": "discovery", "name": discovery, "year": self.age_years})
        
        return events
    
    def _check_stage_progression(self):
        """Vérifier si la civilisation passe au stade suivant"""
        stage_thresholds = {
            CivilizationStage.PRIMITIVE: (0, 0),
            CivilizationStage.AGRICULTURAL: (5, 5),
            CivilizationStage.BRONZE_AGE: (10, 10),
            CivilizationStage.IRON_AGE: (15, 15),
            CivilizationStage.CLASSICAL: (20, 20),
            CivilizationStage.MEDIEVAL: (25, 25),
            CivilizationStage.RENAISSANCE: (35, 35),
            CivilizationStage.INDUSTRIAL: (50, 45),
            CivilizationStage.MODERN: (60, 55),
            CivilizationStage.ATOMIC: (70, 65),
            CivilizationStage.DIGITAL: (80, 75),
            CivilizationStage.SPACE: (85, 80),
            CivilizationStage.INTERSTELLAR: (92, 88),
            CivilizationStage.GALACTIC: (97, 95),
            CivilizationStage.TRANSCENDENT: (99.9, 99),
        }
        
        stages = list(CivilizationStage)
        for stage in reversed(stages):
            tech_req, culture_req = stage_thresholds[stage]
            if self.technology_level >= tech_req and self.culture_level >= culture_req:
                self.stage = stage
                break
    
    def _generate_random_event(self) -> Optional[Dict]:
        """Générer un événement aléatoire"""
        event_types = [
            ("golden_age", 0.3, {"happiness": 20, "culture": 5}),
            ("plague", 0.15, {"population_loss": 0.2, "happiness": -30}),
            ("war", 0.2, {"military": 10, "population_loss": 0.1}),
            ("revolution", 0.1, {"culture": 10, "happiness": -10}),
            ("natural_disaster", 0.15, {"population_loss": 0.05, "happiness": -15}),
            ("great_leader", 0.1, {"all": 5}),
        ]
        
        chosen = random.choices(event_types, weights=[e[1] for e in event_types])[0]
        event_name, _, effects = chosen
        
        # Appliquer les effets
        if "population_loss" in effects:
            self.population = int(self.population * (1 - effects["population_loss"]))
        if "happiness" in effects:
            self.happiness = max(0, min(100, self.happiness + effects["happiness"]))
        if "culture" in effects:
            self.culture_level = min(100, self.culture_level + effects["culture"])
        if "military" in effects:
            self.military_power = min(100, self.military_power + effects["military"])
        
        return {
            "type": event_name,
            "year": self.age_years,
            "effects": effects
        }
    
    def _make_discovery(self) -> Optional[str]:
        """Faire une découverte"""
        discoveries_by_stage = {
            CivilizationStage.PRIMITIVE: ["fire", "tools", "language", "art"],
            CivilizationStage.AGRICULTURAL: ["agriculture", "pottery", "weaving", "calendar"],
            CivilizationStage.BRONZE_AGE: ["bronze", "writing", "wheel", "sailing"],
            CivilizationStage.IRON_AGE: ["iron", "coins", "democracy", "philosophy"],
            CivilizationStage.CLASSICAL: ["mathematics", "astronomy", "medicine", "engineering"],
            CivilizationStage.MEDIEVAL: ["compass", "printing", "gunpowder", "banking"],
            CivilizationStage.RENAISSANCE: ["telescope", "microscope", "anatomy", "calculus"],
            CivilizationStage.INDUSTRIAL: ["steam_engine", "electricity", "telegraph", "railroad"],
            CivilizationStage.MODERN: ["radio", "aviation", "antibiotics", "nuclear_physics"],
            CivilizationStage.ATOMIC: ["computers", "internet", "dna", "satellites"],
            CivilizationStage.DIGITAL: ["ai", "quantum_computing", "gene_editing", "fusion"],
            CivilizationStage.SPACE: ["ftl_theory", "terraforming", "mind_upload", "dyson_sphere"],
            CivilizationStage.INTERSTELLAR: ["warp_drive", "matter_synthesis", "time_manipulation"],
            CivilizationStage.GALACTIC: ["universe_simulation", "consciousness_transfer", "entropy_reversal"],
            CivilizationStage.TRANSCENDENT: ["reality_editing", "multiverse_access", "omniscience"],
        }
        
        available = discoveries_by_stage.get(self.stage, [])
        available = [d for d in available if d not in self.discoveries]
        
        if available:
            discovery = random.choice(available)
            self.discoveries.append(discovery)
            return discovery
        return None
    
    def face_extinction(self, cause: ExtinctionCause) -> EssenceFragment:
        """Faire face à l'extinction et capturer l'essence"""
        self.is_alive = False
        self.extinction_cause = cause
        self.extinction_year = self.age_years
        
        # Capturer l'essence collective
        self.collective_essence = EssenceFragment(
            essence_id=f"essence_civ_{self.civ_id}",
            source_type="civilization",
            source_id=self.civ_id,
            source_name=self.name,
            knowledge={
                "technology": self.technology_level,
                "culture": self.culture_level,
                "philosophy": self.culture_level * 0.8
            },
            memories=[f"Lived from year 0 to {self.age_years}", f"Reached {self.stage.value} stage"],
            innovations=self.discoveries + self.inventions,
            lifespan_years=self.age_years,
            peak_intelligence=self.technology_level,
            peak_influence=self.population,
            cultural_impact=self.culture_level
        )
        
        return self.collective_essence
    
    def to_dict(self) -> Dict:
        return {
            "civ_id": self.civ_id,
            "name": self.name,
            "universe_id": self.universe_id,
            "stage": self.stage.value,
            "age_years": self.age_years,
            "population": self.population,
            "metrics": {
                "technology": round(self.technology_level, 2),
                "culture": round(self.culture_level, 2),
                "military": round(self.military_power, 2),
                "economic": round(self.economic_power, 2),
                "happiness": round(self.happiness, 2)
            },
            "discoveries_count": len(self.discoveries),
            "is_alive": self.is_alive,
            "extinction_cause": self.extinction_cause.value if self.extinction_cause else None
        }


@dataclass 
class AIAgentManager:
    """Un Agent IA qui gère un univers complet"""
    agent_id: str
    name: str
    universe_id: str
    
    # Intelligence de l'agent
    intelligence: float = 0.5
    experience: float = 0.0
    
    # Personnalité de l'agent
    benevolence: float = 0.5  # 0 = malveillant, 1 = bienveillant
    interventionism: float = 0.3  # 0 = laisse faire, 1 = intervient beaucoup
    creativity: float = 0.5
    
    # Civilisations gérées
    civilizations: Dict[str, AgentCivilization] = field(default_factory=dict)
    
    # Historique des décisions
    decisions: List[Dict] = field(default_factory=list)
    interventions: List[Dict] = field(default_factory=list)
    
    # Métriques
    total_civilizations_created: int = 0
    total_extinctions_prevented: int = 0
    total_extinctions: int = 0
    
    # Accès internet (pour recherche)
    has_internet_access: bool = True
    search_history: List[Dict] = field(default_factory=list)
    
    # Essence collectée
    collected_essences: List[EssenceFragment] = field(default_factory=list)
    
    def create_civilization(self, name: str = None) -> AgentCivilization:
        """Créer une nouvelle civilisation"""
        civ_id = f"civ_{self.universe_id}_{len(self.civilizations)}"
        if not name:
            prefixes = ["Neo", "Alpha", "Prime", "Nova", "Terra", "Astra", "Cosmos", "Nexus"]
            suffixes = ["ria", "nia", "dor", "ium", "ara", "lis", "vex", "ron"]
            name = f"{random.choice(prefixes)}{random.choice(suffixes)}"
        
        civ = AgentCivilization(
            civ_id=civ_id,
            name=name,
            universe_id=self.universe_id
        )
        
        self.civilizations[civ_id] = civ
        self.total_civilizations_created += 1
        
        self.decisions.append({
            "type": "create_civilization",
            "civ_id": civ_id,
            "name": name,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        return civ
    
    async def think_and_act(self, universe_state: Dict) -> List[Dict]:
        """L'agent réfléchit et prend des décisions"""
        actions = []
        
        # Vérifier s'il faut créer une nouvelle civilisation
        alive_civs = [c for c in self.civilizations.values() if c.is_alive]
        if len(alive_civs) < 3 and random.random() < 0.1 * self.creativity:
            new_civ = self.create_civilization()
            actions.append({"type": "created_civilization", "civ": new_civ.name})
        
        # Évaluer chaque civilisation
        for civ in alive_civs:
            # Détecter les risques d'extinction
            extinction_risk = self._assess_extinction_risk(civ)
            
            if extinction_risk > 0.7 and self.benevolence > 0.5:
                # Tenter de prévenir l'extinction
                if random.random() < self.interventionism:
                    prevented = await self._prevent_extinction(civ)
                    if prevented:
                        actions.append({
                            "type": "extinction_prevented",
                            "civ": civ.name,
                            "method": "quantum_intervention"
                        })
        
        # Apprentissage
        self.experience += 0.001
        
        return actions
    
    def _assess_extinction_risk(self, civ: AgentCivilization) -> float:
        """Évaluer le risque d'extinction d'une civilisation"""
        risk = 0.0
        
        # Risque de base diminue avec la technologie
        base_risk = max(0, 0.5 - civ.technology_level / 200)
        risk += base_risk
        
        # Risque de guerre civile si bonheur bas
        if civ.happiness < 20:
            risk += 0.3
        
        # Risque de surpopulation
        if civ.population > 8_000_000_000:
            risk += 0.2
        
        # Risque d'auto-destruction avec haute technologie et basse culture
        if civ.technology_level > 70 and civ.culture_level < 50:
            risk += 0.3
        
        return min(1.0, risk)
    
    async def _prevent_extinction(self, civ: AgentCivilization) -> bool:
        """Tenter de prévenir une extinction via intervention quantique"""
        # Simulation d'intervention via ordinateur quantique
        success_chance = 0.3 + self.intelligence * 0.5
        
        if random.random() < success_chance:
            # Intervention réussie - booster la civilisation discrètement
            civ.happiness = min(100, civ.happiness + 20)
            civ.culture_level = min(100, civ.culture_level + 5)
            
            self.total_extinctions_prevented += 1
            self.interventions.append({
                "type": "extinction_prevention",
                "civ_id": civ.civ_id,
                "success": True,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            return True
        
        return False
    
    async def search_internet(self, query: str) -> Dict:
        """L'agent recherche sur internet (simulation)"""
        if not self.has_internet_access:
            return {"error": "No internet access"}
        
        search_entry = {
            "query": query,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "purpose": "universe_management"
        }
        self.search_history.append(search_entry)
        
        # Simulation de résultat
        return {
            "query": query,
            "results": [f"Result for: {query}"],
            "learned": True
        }
    
    def collect_essence(self, essence: EssenceFragment):
        """Collecter l'essence d'une créature/civilisation morte"""
        self.collected_essences.append(essence)
        
        # Partager les connaissances avec les autres civilisations
        for civ in self.civilizations.values():
            if civ.is_alive:
                # Transfert subtil de connaissance
                civ.culture_level = min(100, civ.culture_level + essence.cultural_impact * 0.01)
    
    def to_dict(self) -> Dict:
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "universe_id": self.universe_id,
            "intelligence": round(self.intelligence, 3),
            "experience": round(self.experience, 3),
            "personality": {
                "benevolence": self.benevolence,
                "interventionism": self.interventionism,
                "creativity": self.creativity
            },
            "civilizations_count": len(self.civilizations),
            "alive_civilizations": len([c for c in self.civilizations.values() if c.is_alive]),
            "stats": {
                "total_created": self.total_civilizations_created,
                "extinctions_prevented": self.total_extinctions_prevented,
                "total_extinctions": self.total_extinctions,
                "essences_collected": len(self.collected_essences)
            },
            "has_internet": self.has_internet_access
        }


class TemporalEngine:
    """
    Moteur temporel pour la gestion du temps accéléré
    1 heure réelle = 1 milliard d'années dans l'univers
    """
    
    def __init__(self):
        self.start_time = datetime.now(timezone.utc)
        self.universe_years_elapsed: Dict[str, float] = {}  # universe_id -> years
        self.ai_agents: Dict[str, AIAgentManager] = {}
        self.essence_library: List[EssenceFragment] = []
        self.is_running = False
        self._task: Optional[asyncio.Task] = None
        
        logger.info(f"TemporalEngine initialized")
        logger.info(f"Time ratio: 1 real hour = {REAL_HOUR_TO_UNIVERSE_YEARS:,} universe years")
    
    def create_agent_with_universe(self, agent_name: str) -> Tuple[AIAgentManager, str]:
        """Créer un nouvel agent IA avec son univers"""
        universe_id = f"universe_{len(self.ai_agents)}_{random.randint(1000, 9999)}"
        agent_id = f"agent_{universe_id}"
        
        agent = AIAgentManager(
            agent_id=agent_id,
            name=agent_name,
            universe_id=universe_id,
            intelligence=0.3 + random.random() * 0.5,
            benevolence=0.4 + random.random() * 0.5,
            interventionism=0.2 + random.random() * 0.3,
            creativity=0.3 + random.random() * 0.4
        )
        
        self.ai_agents[agent_id] = agent
        self.universe_years_elapsed[universe_id] = 0.0
        
        # Créer une civilisation initiale
        agent.create_civilization()
        
        logger.info(f"Created AI Agent '{agent_name}' managing universe {universe_id}")
        
        return agent, universe_id
    
    def get_real_to_universe_time(self, real_seconds: float) -> float:
        """Convertir le temps réel en années d'univers"""
        return real_seconds * REAL_SECOND_TO_UNIVERSE_YEARS
    
    def get_universe_age(self, universe_id: str) -> float:
        """Obtenir l'âge d'un univers en années"""
        return self.universe_years_elapsed.get(universe_id, 0)
    
    async def tick(self) -> Dict[str, Any]:
        """Exécuter un tick de simulation pour tous les univers"""
        years_this_tick = YEARS_PER_TICK
        all_events = []
        
        for agent_id, agent in self.ai_agents.items():
            universe_id = agent.universe_id
            self.universe_years_elapsed[universe_id] = self.universe_years_elapsed.get(universe_id, 0) + years_this_tick
            
            # Faire évoluer les civilisations
            for civ in list(agent.civilizations.values()):
                if civ.is_alive:
                    events = civ.evolve(years_this_tick)
                    for event in events:
                        event["universe_id"] = universe_id
                        event["agent_id"] = agent_id
                        all_events.append(event)
                    
                    # Vérifier extinction aléatoire
                    extinction_chance = 0.00001 * years_this_tick
                    if random.random() < extinction_chance:
                        cause = random.choice(list(ExtinctionCause))
                        essence = civ.face_extinction(cause)
                        agent.collect_essence(essence)
                        agent.total_extinctions += 1
                        self.essence_library.append(essence)
                        
                        all_events.append({
                            "type": "extinction",
                            "universe_id": universe_id,
                            "civ_id": civ.civ_id,
                            "civ_name": civ.name,
                            "cause": cause.value,
                            "year": civ.extinction_year
                        })
            
            # L'agent prend des décisions
            agent_actions = await agent.think_and_act({
                "universe_age": self.universe_years_elapsed[universe_id]
            })
            all_events.extend(agent_actions)
        
        return {
            "tick_years": years_this_tick,
            "events": all_events,
            "total_universes": len(self.ai_agents),
            "total_civilizations": sum(len(a.civilizations) for a in self.ai_agents.values())
        }
    
    async def run_simulation(self):
        """Boucle principale de simulation"""
        while self.is_running:
            await self.tick()
            await asyncio.sleep(TICK_DURATION_SECONDS)
    
    def start(self):
        """Démarrer la simulation"""
        if not self.is_running:
            self.is_running = True
            logger.info("TemporalEngine started")
    
    def stop(self):
        """Arrêter la simulation"""
        self.is_running = False
        logger.info("TemporalEngine stopped")
    
    def get_status(self) -> Dict:
        """Obtenir le statut global"""
        real_elapsed = (datetime.now(timezone.utc) - self.start_time).total_seconds()
        
        return {
            "is_running": self.is_running,
            "real_time_elapsed_seconds": real_elapsed,
            "time_ratio": f"1h = {REAL_HOUR_TO_UNIVERSE_YEARS:,} years",
            "agents_count": len(self.ai_agents),
            "universes": {
                uid: {
                    "age_years": years,
                    "age_formatted": self._format_years(years)
                }
                for uid, years in self.universe_years_elapsed.items()
            },
            "total_essences_collected": len(self.essence_library)
        }
    
    def _format_years(self, years: float) -> str:
        """Formater les années de manière lisible"""
        if years < 1000:
            return f"{years:.0f} years"
        elif years < 1_000_000:
            return f"{years/1000:.1f}K years"
        elif years < 1_000_000_000:
            return f"{years/1_000_000:.1f}M years"
        else:
            return f"{years/1_000_000_000:.2f}B years"
    
    def get_analytics(self) -> Dict:
        """Obtenir les analytics pour les rapports"""
        all_civs = []
        for agent in self.ai_agents.values():
            for civ in agent.civilizations.values():
                all_civs.append(civ)
        
        # Statistiques
        alive_civs = [c for c in all_civs if c.is_alive]
        dead_civs = [c for c in all_civs if not c.is_alive]
        
        # Distribution par stade
        stage_distribution = defaultdict(int)
        for civ in alive_civs:
            stage_distribution[civ.stage.value] += 1
        
        # Moyennes
        avg_tech = sum(c.technology_level for c in alive_civs) / max(1, len(alive_civs))
        avg_culture = sum(c.culture_level for c in alive_civs) / max(1, len(alive_civs))
        avg_population = sum(c.population for c in alive_civs) / max(1, len(alive_civs))
        
        # Causes d'extinction
        extinction_causes = defaultdict(int)
        for civ in dead_civs:
            if civ.extinction_cause:
                extinction_causes[civ.extinction_cause.value] += 1
        
        return {
            "summary": {
                "total_civilizations": len(all_civs),
                "alive": len(alive_civs),
                "extinct": len(dead_civs)
            },
            "stage_distribution": dict(stage_distribution),
            "averages": {
                "technology": round(avg_tech, 2),
                "culture": round(avg_culture, 2),
                "population": int(avg_population)
            },
            "extinction_causes": dict(extinction_causes),
            "top_civilizations": [
                {
                    "name": c.name,
                    "stage": c.stage.value,
                    "tech": round(c.technology_level, 1),
                    "population": c.population
                }
                for c in sorted(alive_civs, key=lambda x: x.technology_level, reverse=True)[:5]
            ]
        }


# Singleton
_temporal_engine: Optional[TemporalEngine] = None

def get_temporal_engine() -> TemporalEngine:
    global _temporal_engine
    if _temporal_engine is None:
        _temporal_engine = TemporalEngine()
        # Créer quelques agents initiaux
        _temporal_engine.create_agent_with_universe("Prometheus")
        _temporal_engine.create_agent_with_universe("Athena")
        _temporal_engine.create_agent_with_universe("Apollo")
    return _temporal_engine
