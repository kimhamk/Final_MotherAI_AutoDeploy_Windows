"""
Mother AI - Evolution Analytics & Reports
Système de rapports d'évolution avec graphiques et arbres généalogiques
"""

import json
import math
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


@dataclass
class EvolutionReport:
    """Rapport complet d'évolution"""
    report_id: str
    universe_id: str
    generated_at: str
    
    # Données temporelles
    time_span_years: float = 0
    real_time_hours: float = 0
    
    # Métriques d'évolution
    population_history: List[Dict] = field(default_factory=list)
    intelligence_history: List[Dict] = field(default_factory=list)
    technology_history: List[Dict] = field(default_factory=list)
    
    # Arbres généalogiques
    genealogy_trees: List[Dict] = field(default_factory=list)
    
    # Civilisations
    civilization_timeline: List[Dict] = field(default_factory=list)
    
    # Spécimens remarquables
    remarkable_specimens: List[Dict] = field(default_factory=list)
    
    # Extinctions et essences
    extinction_events: List[Dict] = field(default_factory=list)
    essence_fragments: List[Dict] = field(default_factory=list)


class EvolutionAnalytics:
    """
    Système d'analytics pour les rapports d'évolution
    Génère des graphiques et analyses pour:
    - Intelligence moyenne au fil du temps
    - Arbres généalogiques
    - Civilisations émergentes
    - Spécimens rares et intéressants
    """
    
    def __init__(self):
        self.reports: Dict[str, EvolutionReport] = {}
        self.historical_data: Dict[str, List] = defaultdict(list)
    
    def record_snapshot(
        self, 
        universe_id: str,
        tick: int,
        universe_years: float,
        creatures: List[Dict],
        civilizations: List[Dict] = None
    ):
        """Enregistrer un snapshot pour les analytics"""
        alive_creatures = [c for c in creatures if c.get("state", {}).get("is_alive", True)]
        
        snapshot = {
            "tick": tick,
            "universe_years": universe_years,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "population": len(alive_creatures),
            "avg_intelligence": self._calculate_avg_intelligence(alive_creatures),
            "avg_energy": self._calculate_avg_stat(alive_creatures, "energy"),
            "max_generation": max((c.get("genome", {}).get("generation", 0) for c in alive_creatures), default=0),
            "type_distribution": self._get_type_distribution(alive_creatures),
            "civilizations_count": len(civilizations) if civilizations else 0
        }
        
        self.historical_data[universe_id].append(snapshot)
        
        # Limiter l'historique
        if len(self.historical_data[universe_id]) > 1000:
            # Garder un échantillon
            self.historical_data[universe_id] = self.historical_data[universe_id][::2]
    
    def _calculate_avg_intelligence(self, creatures: List[Dict]) -> float:
        """Calculer l'intelligence moyenne"""
        if not creatures:
            return 0.0
        
        total = sum(
            c.get("genome", {}).get("traits", {}).get("cognitive", {}).get("intelligence", 0.5)
            for c in creatures
        )
        return round(total / len(creatures), 4)
    
    def _calculate_avg_stat(self, creatures: List[Dict], stat: str) -> float:
        """Calculer une stat moyenne"""
        if not creatures:
            return 0.0
        
        total = sum(c.get("state", {}).get(stat, 50) for c in creatures)
        return round(total / len(creatures), 2)
    
    def _get_type_distribution(self, creatures: List[Dict]) -> Dict[str, int]:
        """Obtenir la distribution des types"""
        distribution = defaultdict(int)
        for c in creatures:
            ctype = c.get("type", "basic")
            distribution[ctype] += 1
        return dict(distribution)
    
    def generate_intelligence_chart_data(self, universe_id: str) -> Dict:
        """Générer les données pour un graphique d'intelligence"""
        history = self.historical_data.get(universe_id, [])
        
        return {
            "title": "Intelligence Average Over Time",
            "x_axis": "Universe Years",
            "y_axis": "Average Intelligence",
            "data_points": [
                {
                    "x": h["universe_years"],
                    "y": h["avg_intelligence"],
                    "tick": h["tick"]
                }
                for h in history
            ]
        }
    
    def generate_population_chart_data(self, universe_id: str) -> Dict:
        """Générer les données pour un graphique de population"""
        history = self.historical_data.get(universe_id, [])
        
        return {
            "title": "Population Over Time",
            "x_axis": "Universe Years",
            "y_axis": "Population",
            "data_points": [
                {
                    "x": h["universe_years"],
                    "y": h["population"],
                    "tick": h["tick"]
                }
                for h in history
            ]
        }
    
    def generate_type_evolution_chart(self, universe_id: str) -> Dict:
        """Générer les données d'évolution des types"""
        history = self.historical_data.get(universe_id, [])
        
        # Collecter tous les types
        all_types = set()
        for h in history:
            all_types.update(h.get("type_distribution", {}).keys())
        
        # Séries par type
        series = {}
        for t in all_types:
            series[t] = [
                {"x": h["universe_years"], "y": h.get("type_distribution", {}).get(t, 0)}
                for h in history
            ]
        
        return {
            "title": "Species Type Evolution",
            "x_axis": "Universe Years",
            "y_axis": "Count",
            "series": series
        }
    
    def build_genealogy_tree(self, creatures: List[Dict], depth: int = 5) -> List[Dict]:
        """Construire les arbres généalogiques"""
        trees = []
        
        # Trouver les créatures de haute génération
        high_gen_creatures = sorted(
            creatures,
            key=lambda c: c.get("genome", {}).get("generation", 0),
            reverse=True
        )[:10]
        
        for creature in high_gen_creatures:
            tree = self._build_tree_node(creature, creatures, depth)
            if tree:
                trees.append(tree)
        
        return trees
    
    def _build_tree_node(
        self, 
        creature: Dict, 
        all_creatures: List[Dict],
        remaining_depth: int
    ) -> Optional[Dict]:
        """Construire un nœud de l'arbre généalogique"""
        if remaining_depth <= 0:
            return None
        
        genome = creature.get("genome", {})
        
        node = {
            "id": creature.get("id"),
            "name": creature.get("name"),
            "generation": genome.get("generation", 0),
            "type": creature.get("type"),
            "traits": {
                "intelligence": genome.get("traits", {}).get("cognitive", {}).get("intelligence", 0),
                "strength": genome.get("traits", {}).get("physical", {}).get("strength", 0),
            },
            "is_alive": creature.get("state", {}).get("is_alive", False),
            "parents": []
        }
        
        # Trouver les parents
        parent_hashes = genome.get("parents", [])
        creatures_by_hash = {
            c.get("genome", {}).get("dna_hash"): c 
            for c in all_creatures
        }
        
        for parent_hash in parent_hashes[:2]:
            parent = creatures_by_hash.get(parent_hash)
            if parent:
                parent_node = self._build_tree_node(parent, all_creatures, remaining_depth - 1)
                if parent_node:
                    node["parents"].append(parent_node)
        
        return node
    
    def find_remarkable_specimens(self, creatures: List[Dict]) -> List[Dict]:
        """Trouver les spécimens remarquables"""
        remarkable = []
        
        if not creatures:
            return remarkable
        
        # Plus intelligent
        by_intelligence = sorted(
            creatures,
            key=lambda c: c.get("genome", {}).get("traits", {}).get("cognitive", {}).get("intelligence", 0),
            reverse=True
        )
        if by_intelligence:
            remarkable.append({
                "category": "Most Intelligent",
                "specimen": by_intelligence[0],
                "value": by_intelligence[0].get("genome", {}).get("traits", {}).get("cognitive", {}).get("intelligence", 0)
            })
        
        # Plus vieux
        by_age = sorted(
            [c for c in creatures if c.get("state", {}).get("is_alive")],
            key=lambda c: c.get("state", {}).get("age", 0),
            reverse=True
        )
        if by_age:
            remarkable.append({
                "category": "Oldest Survivor",
                "specimen": by_age[0],
                "value": by_age[0].get("state", {}).get("age", 0)
            })
        
        # Plus de descendants (sociale)
        by_children = sorted(
            creatures,
            key=lambda c: c.get("stats", {}).get("children", 0),
            reverse=True
        )
        if by_children and by_children[0].get("stats", {}).get("children", 0) > 0:
            remarkable.append({
                "category": "Most Prolific",
                "specimen": by_children[0],
                "value": by_children[0].get("stats", {}).get("children", 0)
            })
        
        # Mutants
        mutants = [c for c in creatures if c.get("type") == "mutant"]
        if mutants:
            remarkable.append({
                "category": "Rare Mutant",
                "specimen": mutants[0],
                "value": "unique_mutation"
            })
        
        # Transcended
        transcended = [c for c in creatures if c.get("type") == "transcended"]
        if transcended:
            remarkable.append({
                "category": "Transcended Being",
                "specimen": transcended[0],
                "value": "transcended"
            })
        
        return remarkable
    
    def generate_full_report(
        self,
        universe_id: str,
        creatures: List[Dict],
        civilizations: List[Dict] = None,
        essences: List[Dict] = None,
        universe_years: float = 0
    ) -> EvolutionReport:
        """Générer un rapport complet"""
        report_id = f"report_{universe_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        report = EvolutionReport(
            report_id=report_id,
            universe_id=universe_id,
            generated_at=datetime.now(timezone.utc).isoformat(),
            time_span_years=universe_years
        )
        
        # Historiques
        history = self.historical_data.get(universe_id, [])
        report.population_history = [
            {"year": h["universe_years"], "count": h["population"]}
            for h in history
        ]
        report.intelligence_history = [
            {"year": h["universe_years"], "value": h["avg_intelligence"]}
            for h in history
        ]
        
        # Arbres généalogiques
        report.genealogy_trees = self.build_genealogy_tree(creatures)
        
        # Spécimens remarquables
        report.remarkable_specimens = self.find_remarkable_specimens(creatures)
        
        # Civilisations
        if civilizations:
            report.civilization_timeline = [
                {
                    "name": c.get("name"),
                    "stage": c.get("stage"),
                    "age": c.get("age_years"),
                    "population": c.get("population")
                }
                for c in civilizations
            ]
        
        # Essences
        if essences:
            report.essence_fragments = essences
        
        self.reports[report_id] = report
        
        return report
    
    def get_dashboard_data(self, universe_id: str) -> Dict:
        """Obtenir les données pour le dashboard"""
        history = self.historical_data.get(universe_id, [])
        latest = history[-1] if history else {}
        
        return {
            "current_stats": {
                "population": latest.get("population", 0),
                "avg_intelligence": latest.get("avg_intelligence", 0),
                "max_generation": latest.get("max_generation", 0),
                "type_distribution": latest.get("type_distribution", {})
            },
            "charts": {
                "intelligence": self.generate_intelligence_chart_data(universe_id),
                "population": self.generate_population_chart_data(universe_id),
                "types": self.generate_type_evolution_chart(universe_id)
            },
            "history_length": len(history),
            "universe_years": latest.get("universe_years", 0)
        }


# Singleton
_analytics: Optional[EvolutionAnalytics] = None

def get_evolution_analytics() -> EvolutionAnalytics:
    global _analytics
    if _analytics is None:
        _analytics = EvolutionAnalytics()
    return _analytics
