"""
Mother AI - Real Universe API Router
Routes pour le système d'univers réel avec créatures vivantes
"""

from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
from real_universe_engine import (
    get_real_multiverse, RealMultiverse, CreatureType, Genome
)

router = APIRouter(prefix="/real-universe", tags=["Real Universe"])


class CreateUniverseRequest(BaseModel):
    name: str
    owner_id: str = "CREATOR"
    initial_population: int = 20


class AddCreatureRequest(BaseModel):
    universe_id: str
    creature_type: Optional[str] = None
    custom_genome: Optional[Dict[str, float]] = None


# ============= Multiverse Management =============

@router.get("/list")
async def list_universes():
    """Lister tous les univers existants"""
    multiverse = get_real_multiverse()
    return {
        "universes": multiverse.list_universes(),
        "count": len(multiverse.universes),
        "main_universe": multiverse.main_universe_id
    }


@router.post("/create")
async def create_universe(request: CreateUniverseRequest):
    """Créer un nouvel univers"""
    multiverse = get_real_multiverse()
    
    universe = multiverse.create_universe(
        owner_id=request.owner_id,
        name=request.name,
        initial_population=request.initial_population
    )
    
    return {
        "success": True,
        "universe": universe.to_dict(),
        "message": f"Universe '{request.name}' created with {request.initial_population} creatures"
    }


@router.get("/{universe_id}")
async def get_universe(universe_id: str):
    """Obtenir les détails d'un univers"""
    multiverse = get_real_multiverse()
    universe = multiverse.get_universe(universe_id)
    
    if not universe:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    return universe.to_dict()


@router.get("/{universe_id}/stats")
async def get_universe_stats(universe_id: str):
    """Obtenir les statistiques d'un univers"""
    multiverse = get_real_multiverse()
    universe = multiverse.get_universe(universe_id)
    
    if not universe:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    return universe.get_stats()


# ============= Universe Control =============

@router.post("/{universe_id}/start")
async def start_universe(universe_id: str):
    """Démarrer la simulation d'un univers"""
    multiverse = get_real_multiverse()
    success = multiverse.start_universe(universe_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    return {"success": True, "message": "Universe simulation started"}


@router.post("/{universe_id}/stop")
async def stop_universe(universe_id: str):
    """Arrêter la simulation d'un univers"""
    multiverse = get_real_multiverse()
    success = multiverse.stop_universe(universe_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    return {"success": True, "message": "Universe simulation stopped"}


@router.post("/{universe_id}/step")
async def step_universe(universe_id: str, steps: int = Query(default=1, le=100)):
    """Exécuter des ticks de simulation"""
    multiverse = get_real_multiverse()
    universe = multiverse.get_universe(universe_id)
    
    if not universe:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    # Démarrer temporairement pour les steps
    was_running = universe.is_running
    universe.is_running = True
    
    results = []
    for _ in range(steps):
        result = universe.step()
        results.append(result)
    
    if not was_running:
        universe.is_running = False
    
    return {
        "success": True,
        "steps_executed": steps,
        "final_tick": universe.tick,
        "results": results if steps <= 10 else results[-10:]  # Limiter pour gros steps
    }


# ============= Creatures =============

@router.get("/{universe_id}/creatures")
async def get_creatures(
    universe_id: str,
    alive_only: bool = Query(default=True),
    limit: int = Query(default=100, le=500)
):
    """Obtenir les créatures d'un univers"""
    multiverse = get_real_multiverse()
    creatures = multiverse.get_all_creatures(universe_id, alive_only)
    
    return {
        "creatures": creatures[:limit],
        "count": len(creatures),
        "total": len(creatures)
    }


@router.get("/{universe_id}/creatures/{creature_id}")
async def get_creature(universe_id: str, creature_id: str):
    """Obtenir une créature spécifique"""
    multiverse = get_real_multiverse()
    creature = multiverse.get_creature(universe_id, creature_id)
    
    if not creature:
        raise HTTPException(status_code=404, detail="Creature not found")
    
    return creature


@router.post("/{universe_id}/creatures/add")
async def add_creature(universe_id: str, request: AddCreatureRequest = None):
    """Ajouter une créature à un univers"""
    multiverse = get_real_multiverse()
    universe = multiverse.get_universe(universe_id)
    
    if not universe:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    creature_type = None
    if request and request.creature_type:
        try:
            creature_type = CreatureType(request.creature_type)
        except ValueError:
            pass
    
    genome = None
    if request and request.custom_genome:
        genome = Genome(**{k: v for k, v in request.custom_genome.items() if hasattr(Genome, k)})
    
    creature = universe.add_creature(creature_type, genome)
    
    return {
        "success": True,
        "creature": creature.to_dict()
    }


@router.get("/{universe_id}/creatures/{creature_id}/lineage")
async def get_creature_lineage(universe_id: str, creature_id: str):
    """Obtenir la lignée d'une créature"""
    multiverse = get_real_multiverse()
    creature_data = multiverse.get_creature(universe_id, creature_id)
    
    if not creature_data:
        raise HTTPException(status_code=404, detail="Creature not found")
    
    # Construire l'arbre généalogique
    universe = multiverse.get_universe(universe_id)
    
    def get_ancestor(creature_id: str, depth: int = 0) -> Optional[Dict]:
        if depth > 5:
            return None
        
        creature = universe.creatures.get(creature_id)
        if not creature:
            return {"id": creature_id, "status": "unknown"}
        
        return {
            "id": creature.id,
            "name": creature.name,
            "generation": creature.genome.generation,
            "is_alive": creature.is_alive,
            "parents": [get_ancestor(pid, depth + 1) for pid in creature.genome.parent_hashes[:2]]
        }
    
    return {
        "creature_id": creature_id,
        "lineage": get_ancestor(creature_id)
    }


# ============= Events & History =============

@router.get("/{universe_id}/events")
async def get_universe_events(
    universe_id: str,
    limit: int = Query(default=50, le=200),
    event_type: Optional[str] = None
):
    """Obtenir les événements d'un univers"""
    multiverse = get_real_multiverse()
    universe = multiverse.get_universe(universe_id)
    
    if not universe:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    events = universe.events_history
    
    if event_type:
        events = [e for e in events if e.get("type") == event_type]
    
    return {
        "events": events[-limit:],
        "total_events": len(universe.events_history)
    }


# ============= Analysis =============

@router.get("/{universe_id}/analysis")
async def analyze_universe(universe_id: str):
    """Analyse approfondie d'un univers"""
    multiverse = get_real_multiverse()
    universe = multiverse.get_universe(universe_id)
    
    if not universe:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    alive = [c for c in universe.creatures.values() if c.is_alive]
    
    # Analyse génétique
    if alive:
        avg_traits = {
            "strength": sum(c.genome.strength for c in alive) / len(alive),
            "speed": sum(c.genome.speed for c in alive) / len(alive),
            "intelligence": sum(c.genome.intelligence for c in alive) / len(alive),
            "creativity": sum(c.genome.creativity for c in alive) / len(alive),
            "cooperation": sum(c.genome.cooperation for c in alive) / len(alive),
            "aggression": sum(c.genome.aggression for c in alive) / len(alive),
        }
        
        # Top performers
        top_intelligent = sorted(alive, key=lambda c: c.genome.intelligence, reverse=True)[:5]
        top_survivors = sorted(alive, key=lambda c: c.age, reverse=True)[:5]
        top_social = sorted(alive, key=lambda c: len(c.friends), reverse=True)[:5]
    else:
        avg_traits = {}
        top_intelligent = []
        top_survivors = []
        top_social = []
    
    return {
        "universe_id": universe_id,
        "tick": universe.tick,
        "population": len(alive),
        "genetic_analysis": {
            "average_traits": {k: round(v, 3) for k, v in avg_traits.items()},
            "genetic_diversity": len(set(c.genome.dna_hash for c in alive)) / max(1, len(alive))
        },
        "top_performers": {
            "most_intelligent": [{"id": c.id, "name": c.name, "intelligence": round(c.genome.intelligence, 3)} for c in top_intelligent],
            "oldest_survivors": [{"id": c.id, "name": c.name, "age": c.age} for c in top_survivors],
            "most_social": [{"id": c.id, "name": c.name, "friends": len(c.friends)} for c in top_social]
        },
        "evolution_metrics": {
            "total_births": universe.total_births,
            "total_deaths": universe.total_deaths,
            "survival_rate": round(len(alive) / max(1, universe.total_births), 3),
            "max_generation": max((c.genome.generation for c in alive), default=0)
        }
    }


# ============= God Mode =============

@router.post("/{universe_id}/god/rain-resources")
async def god_rain_resources(universe_id: str, amount: float = Query(default=50)):
    """Mode Dieu: Donner des ressources à toutes les créatures"""
    multiverse = get_real_multiverse()
    universe = multiverse.get_universe(universe_id)
    
    if not universe:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    affected = 0
    for creature in universe.creatures.values():
        if creature.is_alive:
            creature.energy = min(100, creature.energy + amount)
            affected += 1
    
    return {
        "success": True,
        "creatures_affected": affected,
        "amount": amount
    }


@router.post("/{universe_id}/god/mass-mutation")
async def god_mass_mutation(universe_id: str, mutation_strength: float = Query(default=0.1)):
    """Mode Dieu: Déclencher une mutation de masse"""
    multiverse = get_real_multiverse()
    universe = multiverse.get_universe(universe_id)
    
    if not universe:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    mutated = 0
    for creature in universe.creatures.values():
        if creature.is_alive and creature.genome.mutation_rate > 0:
            creature.genome = creature.genome.mutate()
            mutated += 1
    
    return {
        "success": True,
        "creatures_mutated": mutated
    }


@router.post("/{universe_id}/god/extinction-event")
async def god_extinction_event(universe_id: str, survival_chance: float = Query(default=0.3)):
    """Mode Dieu: Déclencher un événement d'extinction"""
    multiverse = get_real_multiverse()
    universe = multiverse.get_universe(universe_id)
    
    if not universe:
        raise HTTPException(status_code=404, detail="Universe not found")
    
    import random
    killed = 0
    survivors = 0
    
    for creature in universe.creatures.values():
        if creature.is_alive:
            # Les plus adaptés ont plus de chances
            actual_chance = survival_chance + (creature.genome.adaptation * 0.3)
            if random.random() > actual_chance:
                creature.die("extinction_event")
                killed += 1
            else:
                survivors += 1
    
    return {
        "success": True,
        "killed": killed,
        "survivors": survivors,
        "message": f"Extinction event! {killed} died, {survivors} survived"
    }
