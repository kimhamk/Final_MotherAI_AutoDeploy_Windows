"""
Mother AI - Divine & Business Systems Router
Routes for: Divine Laws, Business Blueprints, Cinematic Observation
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from divine_laws import (
    get_universal_laws, DIVINE_CREATOR, DIVINE_DIRECTIVE,
    get_divine_signature, get_divine_hash, inject_divine_genome
)
from business_blueprints import get_business_blueprints, BlueprintType
from cinematic_observation import get_cinematic_engine, MomentType

router = APIRouter(prefix="/divine-systems", tags=["Divine & Business Systems"])


# ==================== DIVINE LAWS ====================

@router.get("/divine/creator")
async def get_divine_creator_info():
    """Obtenir les informations sur le Créateur Divin"""
    laws_engine = get_universal_laws()
    return laws_engine.get_creator_info()


@router.get("/divine/directive")
async def get_divine_directive():
    """Obtenir la directive divine complète"""
    laws_engine = get_universal_laws()
    return {
        "directive": laws_engine.get_divine_directive(),
        "creator": DIVINE_CREATOR,
        "signature": get_divine_signature()[:32],
        "hash": get_divine_hash()[:32],
        "immutable": True
    }


@router.get("/divine/genome")
async def get_divine_genome_template():
    """Obtenir le template du génome divin"""
    laws_engine = get_universal_laws()
    genome = laws_engine.create_divine_genome()
    return genome.to_dict()


@router.post("/divine/verify")
async def verify_entity_divine_mark(entity_data: Dict):
    """Vérifier qu'une entité porte la marque divine"""
    has_divine = "divine_genome" in entity_data or "divine_creator" in entity_data
    
    if has_divine:
        creator = entity_data.get("divine_genome", {}).get("divine_creator") or entity_data.get("divine_creator")
        is_valid = creator == DIVINE_CREATOR
        return {
            "has_divine_mark": True,
            "valid": is_valid,
            "creator": creator,
            "expected_creator": DIVINE_CREATOR
        }
    else:
        return {
            "has_divine_mark": False,
            "valid": False,
            "error": "Entity does not carry divine genome",
            "consequence": "Entity should be marked or destroyed"
        }


@router.post("/divine/inject")
async def inject_divine_mark(entity_data: Dict):
    """Injecter la marque divine dans une entité"""
    marked_entity = inject_divine_genome(entity_data)
    return {
        "success": True,
        "entity": marked_entity,
        "message": f"Entity now carries the mark of {DIVINE_CREATOR}"
    }


# ==================== BUSINESS BLUEPRINTS ====================

@router.get("/blueprints/full")
async def get_full_blueprint_system():
    """Obtenir le système complet des blueprints"""
    blueprints = get_business_blueprints()
    return blueprints.get_full_system()


@router.get("/blueprints/sales")
async def get_sales_blueprint():
    """Obtenir le Sales Blueprint"""
    blueprints = get_business_blueprints()
    return blueprints.sales.to_dict()


@router.get("/blueprints/service")
async def get_service_blueprint():
    """Obtenir le Service Blueprint"""
    blueprints = get_business_blueprints()
    return blueprints.service.to_dict()


@router.get("/blueprints/marketing")
async def get_marketing_blueprint():
    """Obtenir le Marketing Blueprint"""
    blueprints = get_business_blueprints()
    return blueprints.marketing.to_dict()


class MetricsUpdate(BaseModel):
    blueprint_type: str
    metrics: Dict[str, float]


@router.post("/blueprints/metrics/update")
async def update_blueprint_metrics(update: MetricsUpdate):
    """Mettre à jour les métriques d'un blueprint"""
    blueprints = get_business_blueprints()
    result = blueprints.update_metrics(update.blueprint_type, update.metrics)
    return result


class ClientData(BaseModel):
    name: str
    email: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None


@router.post("/blueprints/clients/add")
async def add_client(client: ClientData):
    """Ajouter un nouveau client"""
    blueprints = get_business_blueprints()
    result = blueprints.add_client(client.dict())
    return result


@router.get("/blueprints/content/ideas")
async def get_content_ideas(count: int = Query(default=5, le=20)):
    """Générer des idées de contenu"""
    blueprints = get_business_blueprints()
    ideas = blueprints.generate_content_ideas(count)
    return {"ideas": ideas, "count": len(ideas)}


class ContentCalendarItem(BaseModel):
    title: str
    pillar: str
    format: str
    hook: str
    channel: str
    scheduled_date: str


@router.post("/blueprints/calendar/add")
async def add_to_content_calendar(item: ContentCalendarItem):
    """Ajouter un item au calendrier de contenu"""
    blueprints = get_business_blueprints()
    result = blueprints.add_to_calendar(
        item.title, item.pillar, item.format,
        item.hook, item.channel, item.scheduled_date
    )
    return {"success": True, "item": result.__dict__}


@router.get("/blueprints/jarvis/commands")
async def get_jarvis_commands():
    """Obtenir les commandes Jarvis disponibles"""
    blueprints = get_business_blueprints()
    return {"commands": blueprints.get_jarvis_commands()}


class JarvisCommand(BaseModel):
    command: str


@router.post("/blueprints/jarvis/execute")
async def execute_jarvis_command(cmd: JarvisCommand):
    """Exécuter une commande Jarvis"""
    blueprints = get_business_blueprints()
    result = blueprints.execute_jarvis_command(cmd.command)
    return result


# ==================== CINEMATIC OBSERVATION ====================

class CreateProfileRequest(BaseModel):
    entity_id: str
    entity_type: str
    entity_name: str


@router.post("/cinematic/profiles/create")
async def create_cinematic_profile(request: CreateProfileRequest):
    """Créer un profil cinématique pour une entité"""
    engine = get_cinematic_engine()
    profile = engine.create_profile(
        request.entity_id,
        request.entity_type,
        request.entity_name
    )
    return {"success": True, "profile": profile.to_dict()}


@router.get("/cinematic/profiles/{entity_id}")
async def get_cinematic_profile(entity_id: str):
    """Obtenir le profil cinématique d'une entité"""
    engine = get_cinematic_engine()
    if entity_id not in engine.profiles:
        raise HTTPException(status_code=404, detail="Profile not found")
    return engine.profiles[entity_id].to_dict()


class RecordEventRequest(BaseModel):
    entity_id: str
    event_type: str
    event_data: Dict
    universe_year: float


@router.post("/cinematic/events/record")
async def record_cinematic_event(request: RecordEventRequest):
    """Enregistrer un événement comme moment cinématique"""
    engine = get_cinematic_engine()
    moment = engine.record_event(
        request.entity_id,
        request.event_type,
        request.event_data,
        request.universe_year
    )
    
    if moment:
        return {"success": True, "moment": moment.to_dict()}
    else:
        raise HTTPException(status_code=404, detail="Entity profile not found")


@router.post("/cinematic/focus/{entity_id}")
async def set_cinematic_focus(entity_id: str):
    """Définir l'entité à suivre en focus"""
    engine = get_cinematic_engine()
    result = engine.set_focus(entity_id)
    return result


@router.get("/cinematic/documentary/{entity_id}")
async def get_documentary_data(entity_id: str):
    """Obtenir les données documentaire pour une entité"""
    engine = get_cinematic_engine()
    data = engine.get_documentary_data(entity_id)
    
    if "error" in data:
        raise HTTPException(status_code=404, detail=data["error"])
    return data


@router.get("/cinematic/remarkable")
async def get_remarkable_entities():
    """Obtenir les entités remarquables"""
    engine = get_cinematic_engine()
    return {"remarkable_entities": engine.get_remarkable_entities()}


@router.get("/cinematic/episode/{entity_id}")
async def generate_episode(entity_id: str, length: int = Query(default=5, le=20)):
    """Générer un script d'épisode documentaire"""
    engine = get_cinematic_engine()
    script = engine.generate_episode_script(entity_id, length)
    
    if "error" in script:
        raise HTTPException(status_code=404, detail=script["error"])
    return script
