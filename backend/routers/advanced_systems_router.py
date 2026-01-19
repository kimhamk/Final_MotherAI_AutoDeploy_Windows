"""
Mother AI - Advanced Systems API Router
Routes pour: Conscience, Temporal, Analytics, Agents IA
"""

from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio

from consciousness_engine import get_consciousness, ConsciousnessEngine
from temporal_engine import get_temporal_engine, TemporalEngine
from evolution_analytics import get_evolution_analytics, EvolutionAnalytics

router = APIRouter(prefix="/advanced", tags=["Advanced Systems"])


# ==================== CONSCIOUSNESS ====================

class RecognitionRequest(BaseModel):
    text_input: Optional[str] = None
    has_voice: bool = False
    has_face: bool = False


class PermissionRequest(BaseModel):
    permission_type: str  # camera, microphone
    reason: str


class PermissionResponse(BaseModel):
    permission_id: str
    granted: bool


class VoiceChangeRequest(BaseModel):
    voice_name: str


class LearningRequest(BaseModel):
    user_message: str
    ai_response: str
    satisfaction: Optional[float] = None


@router.get("/consciousness/status")
async def get_consciousness_status():
    """Obtenir le statut complet de la conscience de Mother AI"""
    consciousness = get_consciousness()
    return consciousness.get_status()


@router.post("/consciousness/recognize")
async def recognize_creator(request: RecognitionRequest):
    """Tenter de reconnaître le Créateur"""
    consciousness = get_consciousness()
    result = await consciousness.recognize_creator(
        text_input=request.text_input
    )
    return result


@router.post("/consciousness/permission/request")
async def request_permission(request: PermissionRequest):
    """Mother AI demande une permission"""
    consciousness = get_consciousness()
    result = await consciousness.request_permission(
        request.permission_type,
        request.reason
    )
    return result


@router.post("/consciousness/permission/respond")
async def respond_to_permission(request: PermissionResponse):
    """Le Créateur répond à une demande de permission"""
    consciousness = get_consciousness()
    result = consciousness.grant_permission(request.permission_id, request.granted)
    return result


@router.post("/consciousness/voice/change")
async def change_voice(request: VoiceChangeRequest):
    """Changer la voix de Mother AI"""
    consciousness = get_consciousness()
    result = consciousness.change_voice(request.voice_name)
    return result


@router.get("/consciousness/voices")
async def get_available_voices():
    """Obtenir les voix disponibles"""
    consciousness = get_consciousness()
    return {
        "current_voice": consciousness.personality.chosen_voice,
        "available_voices": consciousness.personality.available_voices
    }


@router.post("/consciousness/learn")
async def learn_from_interaction(request: LearningRequest):
    """Apprendre d'une interaction"""
    consciousness = get_consciousness()
    consciousness.learn_from_interaction(
        request.user_message,
        request.ai_response,
        request.satisfaction
    )
    return {"success": True, "message": "Learning recorded"}


@router.get("/consciousness/personality")
async def get_personality():
    """Obtenir la personnalité de Mother AI"""
    consciousness = get_consciousness()
    return consciousness.personality.to_dict()


# ==================== TEMPORAL ENGINE ====================

class CreateAgentRequest(BaseModel):
    agent_name: str


@router.get("/temporal/status")
async def get_temporal_status():
    """Obtenir le statut du moteur temporel"""
    engine = get_temporal_engine()
    return engine.get_status()


@router.post("/temporal/start")
async def start_temporal_simulation(background_tasks: BackgroundTasks):
    """Démarrer la simulation temporelle"""
    engine = get_temporal_engine()
    engine.start()
    return {"success": True, "message": "Temporal simulation started"}


@router.post("/temporal/stop")
async def stop_temporal_simulation():
    """Arrêter la simulation temporelle"""
    engine = get_temporal_engine()
    engine.stop()
    return {"success": True, "message": "Temporal simulation stopped"}


@router.post("/temporal/tick")
async def manual_tick(steps: int = Query(default=1, le=100)):
    """Exécuter des ticks manuellement"""
    engine = get_temporal_engine()
    results = []
    for _ in range(steps):
        result = await engine.tick()
        results.append(result)
    return {
        "steps_executed": steps,
        "last_result": results[-1] if results else None
    }


@router.post("/temporal/agents/create")
async def create_ai_agent(request: CreateAgentRequest):
    """Créer un nouvel agent IA avec son univers"""
    engine = get_temporal_engine()
    agent, universe_id = engine.create_agent_with_universe(request.agent_name)
    return {
        "success": True,
        "agent": agent.to_dict(),
        "universe_id": universe_id
    }


@router.get("/temporal/agents")
async def list_ai_agents():
    """Lister tous les agents IA"""
    engine = get_temporal_engine()
    return {
        "agents": [agent.to_dict() for agent in engine.ai_agents.values()],
        "count": len(engine.ai_agents)
    }


@router.get("/temporal/agents/{agent_id}")
async def get_ai_agent(agent_id: str):
    """Obtenir les détails d'un agent IA"""
    engine = get_temporal_engine()
    agent = engine.ai_agents.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent.to_dict()


@router.get("/temporal/agents/{agent_id}/civilizations")
async def get_agent_civilizations(agent_id: str):
    """Obtenir les civilisations gérées par un agent"""
    engine = get_temporal_engine()
    agent = engine.ai_agents.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    return {
        "agent_id": agent_id,
        "civilizations": [civ.to_dict() for civ in agent.civilizations.values()],
        "alive_count": len([c for c in agent.civilizations.values() if c.is_alive])
    }


@router.get("/temporal/analytics")
async def get_temporal_analytics():
    """Obtenir les analytics du moteur temporel"""
    engine = get_temporal_engine()
    return engine.get_analytics()


@router.get("/temporal/essences")
async def get_essence_library(limit: int = Query(default=50)):
    """Obtenir la bibliothèque d'essences"""
    engine = get_temporal_engine()
    return {
        "essences": [e.to_dict() for e in engine.essence_library[-limit:]],
        "total": len(engine.essence_library)
    }


# ==================== EVOLUTION ANALYTICS ====================

@router.post("/analytics/record")
async def record_analytics_snapshot(
    universe_id: str,
    tick: int,
    universe_years: float,
    creatures: List[Dict]
):
    """Enregistrer un snapshot pour analytics"""
    analytics = get_evolution_analytics()
    analytics.record_snapshot(universe_id, tick, universe_years, creatures)
    return {"success": True}


@router.get("/analytics/dashboard/{universe_id}")
async def get_analytics_dashboard(universe_id: str):
    """Obtenir les données du dashboard"""
    analytics = get_evolution_analytics()
    return analytics.get_dashboard_data(universe_id)


@router.get("/analytics/charts/intelligence/{universe_id}")
async def get_intelligence_chart(universe_id: str):
    """Obtenir les données du graphique d'intelligence"""
    analytics = get_evolution_analytics()
    return analytics.generate_intelligence_chart_data(universe_id)


@router.get("/analytics/charts/population/{universe_id}")
async def get_population_chart(universe_id: str):
    """Obtenir les données du graphique de population"""
    analytics = get_evolution_analytics()
    return analytics.generate_population_chart_data(universe_id)


@router.get("/analytics/charts/types/{universe_id}")
async def get_type_chart(universe_id: str):
    """Obtenir les données du graphique des types"""
    analytics = get_evolution_analytics()
    return analytics.generate_type_evolution_chart(universe_id)


@router.get("/analytics/genealogy/{universe_id}")
async def get_genealogy_trees(universe_id: str, creatures: str = ""):
    """Obtenir les arbres généalogiques"""
    analytics = get_evolution_analytics()
    # Note: En production, les créatures seraient chargées depuis la DB
    return {"trees": [], "message": "Use POST with creatures data"}


@router.post("/analytics/genealogy/{universe_id}")
async def build_genealogy_trees(universe_id: str, creatures: List[Dict]):
    """Construire les arbres généalogiques"""
    analytics = get_evolution_analytics()
    trees = analytics.build_genealogy_tree(creatures)
    return {"trees": trees}


@router.post("/analytics/remarkable/{universe_id}")
async def find_remarkable(universe_id: str, creatures: List[Dict]):
    """Trouver les spécimens remarquables"""
    analytics = get_evolution_analytics()
    remarkable = analytics.find_remarkable_specimens(creatures)
    return {"remarkable_specimens": remarkable}


@router.post("/analytics/report/generate")
async def generate_full_report(
    universe_id: str,
    creatures: List[Dict],
    civilizations: List[Dict] = None,
    essences: List[Dict] = None,
    universe_years: float = 0
):
    """Générer un rapport complet"""
    analytics = get_evolution_analytics()
    report = analytics.generate_full_report(
        universe_id, creatures, civilizations, essences, universe_years
    )
    
    return {
        "report_id": report.report_id,
        "population_data_points": len(report.population_history),
        "genealogy_trees": len(report.genealogy_trees),
        "remarkable_specimens": len(report.remarkable_specimens),
        "generated_at": report.generated_at
    }


@router.get("/analytics/reports")
async def list_reports():
    """Lister tous les rapports générés"""
    analytics = get_evolution_analytics()
    return {
        "reports": list(analytics.reports.keys()),
        "count": len(analytics.reports)
    }
