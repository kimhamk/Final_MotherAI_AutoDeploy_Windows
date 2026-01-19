"""
Mother AI - FastAPI Server v3
Complete API with Memory, Intelligence, Multi-AI orchestration & Governance
"""
from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from contextlib import asynccontextmanager
import os
import logging
import asyncio
import json
import random
import time
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

from models import (
    Agent, AgentCreate, AgentUpdate, Event, EventType,
    Project, ProjectCreate, ProjectStatus,
    Society, SocietyCreate,
    ChatMessage, ChatRequest, ChatResponse, ChatRole,
    UniverseMetrics
)
from memory_models import SnapshotType, AlertType
from universe_engine import get_universe, reset_universe, Universe
from mother_ai_engine import get_mother_ai, MotherAIEngine
from memory_engine import MemoryEngine, set_memory_engine, get_memory_engine
from intelligence_engine import IntelligenceEngine, set_intelligence_engine, get_intelligence_engine
from orchestration import (
    LLMRouter, AutoPilot, GovernancePanel, TaskType, AIRole,
    setup_orchestration, get_router, get_autopilot, get_governance
)
from voice_engine import get_voice_engine, VoiceEngine, AVAILABLE_VOICES
from web_search_engine import get_web_search_engine, WebSearchEngine
from advanced_evolution import NanoAgent, EliteGroup, AdvancedGenes, get_evolution_manager
from omnipotent_core import get_omnipotent_core, OmnipotentCore, TaskType as OmniTaskType
from enhanced_web_search import get_enhanced_search, EnhancedWebSearch
from ultron_core import (
    get_quantum_core, get_security_core, get_multiverse, get_civilization_manager,
    VirtualQuantumCore, SecurityCore, MultiUniverseManager, CivilizationManager,
    ExistentialDomain
)
from global_awareness import (
    get_global_awareness, get_navigator, get_all_domains,
    GlobalAwarenessSystem, AutonomousNavigator, UniversalDomain
)
from self_maintenance import (
    get_maintenance_system, get_github_connector, get_desktop_agent, get_mt5_connector,
    SelfMaintenanceSystem, GitHubConnector, DesktopAgent, MT5Connector
)
from auto_evolution_core import get_auto_evolution, AutoEvolutionEngine
from real_universe_engine import get_real_multiverse, RealMultiverse
from real_desktop_agent import generate_desktop_agent_installer
from consciousness_engine import get_consciousness, ConsciousnessEngine
from temporal_engine import get_temporal_engine, TemporalEngine
from evolution_analytics import get_evolution_analytics, EvolutionAnalytics
from divine_laws import get_universal_laws, DIVINE_CREATOR, inject_divine_genome
from business_blueprints import get_business_blueprints, BusinessBlueprintsSystem
from cinematic_observation import get_cinematic_engine, CinematicObservationEngine
from routers import evolution_router, real_universe_router, advanced_systems_router, divine_systems_router

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# MongoDB connection
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'mother_ai')
client = AsyncIOMotorClient(mongo_url)
db = client[db_name]

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
        for conn in disconnected:
            self.disconnect(conn)

manager = ConnectionManager()

# Global instances
universe: Universe = get_universe()
mother_ai: MotherAIEngine = get_mother_ai(universe)
memory_engine: Optional[MemoryEngine] = None
intelligence_engine: Optional[IntelligenceEngine] = None
router: Optional[LLMRouter] = None
autopilot: Optional[AutoPilot] = None
governance: Optional[GovernancePanel] = None
voice_engine: VoiceEngine = get_voice_engine()
web_search_engine: WebSearchEngine = get_web_search_engine()
omnipotent_core: OmnipotentCore = get_omnipotent_core()
enhanced_search: EnhancedWebSearch = get_enhanced_search()
quantum_core: VirtualQuantumCore = get_quantum_core()
security_core: SecurityCore = get_security_core()
multiverse: MultiUniverseManager = get_multiverse()
civilization_mgr: CivilizationManager = get_civilization_manager()
global_awareness: GlobalAwarenessSystem = get_global_awareness()
navigator: AutonomousNavigator = get_navigator()
maintenance_sys: SelfMaintenanceSystem = get_maintenance_system()
github_connector: GitHubConnector = get_github_connector()
desktop_agent: DesktopAgent = get_desktop_agent()
mt5_connector: MT5Connector = get_mt5_connector()
auto_evolution: AutoEvolutionEngine = get_auto_evolution()
real_multiverse: RealMultiverse = get_real_multiverse()
consciousness: ConsciousnessEngine = get_consciousness()
temporal_engine: TemporalEngine = get_temporal_engine()
evolution_analytics: EvolutionAnalytics = get_evolution_analytics()
universal_laws = get_universal_laws()
business_blueprints: BusinessBlueprintsSystem = get_business_blueprints()
cinematic_engine: CinematicObservationEngine = get_cinematic_engine()

# Log Divine Creator
logger.info(f"═══════════════════════════════════════════════════")
logger.info(f"DIVINE CREATOR: {DIVINE_CREATOR}")
logger.info(f"All entities will carry the divine mark")
logger.info(f"═══════════════════════════════════════════════════")

# Background task for broadcasting
async def broadcast_universe_state():
    while True:
        try:
            if universe.is_running() and manager.active_connections:
                metrics = universe.get_metrics()
                agents = universe.snapshot()[:100]
                
                await manager.broadcast({
                    "type": "universe_update",
                    "data": {
                        "tick": metrics.get("tick", 0),
                        "metrics": metrics,
                        "agents": agents,
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    }
                })
        except Exception as e:
            logger.error(f"Broadcast error: {e}")
        await asyncio.sleep(0.3)

@asynccontextmanager
async def lifespan(app: FastAPI):
    global memory_engine, intelligence_engine, router, autopilot, governance
    
    logger.info("Starting Mother AI server v3...")
    
    # Initialize collections
    await db.agents.create_index("id", unique=True)
    await db.events.create_index("timestamp")
    await db.chat_messages.create_index([("session_id", 1), ("timestamp", 1)])
    
    # Initialize Memory Engine
    memory_engine = MemoryEngine(db, universe)
    set_memory_engine(memory_engine)
    await memory_engine.initialize()
    await memory_engine.start()
    
    # Initialize Intelligence Engine
    intelligence_engine = IntelligenceEngine(universe, memory_engine)
    set_intelligence_engine(intelligence_engine)
    
    # Initialize Orchestration (Phase 4-6)
    router, autopilot, governance = setup_orchestration(universe, memory_engine)
    await autopilot.start()
    
    # Start universe simulation
    universe.start()
    
    # Start broadcaster
    broadcast_task = asyncio.create_task(broadcast_universe_state())
    
    yield
    
    # Shutdown
    logger.info("Shutting down Mother AI server...")
    broadcast_task.cancel()
    await autopilot.stop()
    await memory_engine.stop()
    universe.stop()
    client.close()

app = FastAPI(
    title="Mother AI API",
    description="Central Cognitive Organism - Full System with Orchestration & Governance",
    version="3.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

api_router = APIRouter(prefix="/api")


# ============= Health & Status =============

@api_router.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "Mother AI",
        "version": "2.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@api_router.get("/")
async def root():
    return {
        "message": "Mother AI - Central Cognitive Organism",
        "version": "2.0.0",
        "universe_running": universe.is_running(),
        "memory_active": memory_engine is not None,
        "intelligence_active": intelligence_engine is not None
    }


# ============= Universe Control =============

@api_router.get("/universe/metrics")
async def get_universe_metrics():
    metrics = universe.get_metrics()
    metrics["is_running"] = universe.is_running()
    return metrics

@api_router.get("/universe/snapshot")
async def get_universe_snapshot(limit: int = Query(default=100, le=200)):
    agents = universe.snapshot()[:limit]
    metrics = universe.get_metrics()
    return {
        "tick": metrics.get("tick", 0),
        "agents": agents,
        "count": len(agents),
        "is_running": universe.is_running()
    }

@api_router.post("/universe/start")
async def start_universe():
    universe.start()
    await log_event(EventType.UNIVERSE_STARTED, {"tick": universe.tick})
    if memory_engine:
        await memory_engine.log_timeline_event("universe_started", "system", {"tick": universe.tick}, importance=8)
    return {"status": "started", "tick": universe.tick}

@api_router.post("/universe/stop")
async def stop_universe():
    universe.stop()
    await log_event(EventType.UNIVERSE_STOPPED, {"tick": universe.tick})
    if memory_engine:
        await memory_engine.log_timeline_event("universe_stopped", "system", {"tick": universe.tick}, importance=8)
    return {"status": "stopped", "tick": universe.tick}

@api_router.post("/universe/reset")
async def reset_universe_endpoint(count: int = Query(default=25, ge=1, le=100)):
    global universe, mother_ai, memory_engine, intelligence_engine
    universe.stop()
    universe = reset_universe(count)
    mother_ai = get_mother_ai(universe)
    
    if memory_engine:
        memory_engine.universe = universe
        await memory_engine.start_new_epoch(f"Reset_{datetime.now().strftime('%H%M%S')}", f"Universe reset with {count} agents")
    
    if intelligence_engine:
        intelligence_engine.universe = universe
    
    universe.start()
    await log_event(EventType.UNIVERSE_RESET, {"new_count": count})
    return {"status": "reset", "agents_count": count}

@api_router.post("/universe/step")
async def manual_step():
    result = universe.step()
    return result


# ============= Agents =============

@api_router.get("/agents")
async def list_agents(alive_only: bool = Query(default=True), limit: int = Query(default=100, le=200)):
    if alive_only:
        agents = universe.snapshot()[:limit]
    else:
        agents = universe.snapshot_all()[:limit]
    return {"agents": agents, "count": len(agents)}

@api_router.get("/agents/{agent_id}")
async def get_agent(agent_id: str):
    agent = universe.find_by_marker(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent.to_dict()

@api_router.post("/agents")
async def create_agent(agent_data: AgentCreate):
    traits = agent_data.traits.model_dump() if agent_data.traits else None
    position = agent_data.position.model_dump() if agent_data.position else None
    agent = universe.add_agent(traits=traits, position=position)
    if agent_data.energy:
        agent.energy = agent_data.energy
    await log_event(EventType.AGENT_BORN, {"agent_id": agent.id, "manual": True})
    if memory_engine:
        await memory_engine.log_timeline_event("agent_created", "agent", {"agent_id": agent.id}, agent_ids=[agent.id])
    return agent.to_dict()

@api_router.patch("/agents/{agent_id}")
async def update_agent(agent_id: str, updates: AgentUpdate):
    agent = universe.find_by_marker(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    update_dict = {}
    if updates.energy is not None:
        update_dict["energy"] = updates.energy
    if updates.traits:
        update_dict.update(updates.traits.model_dump())
    if updates.position:
        pos = updates.position.model_dump()
        agent.x = pos.get("x", agent.x)
        agent.y = pos.get("y", agent.y)
        agent.z = pos.get("z", agent.z)
    if updates.society_id is not None:
        agent.society_id = updates.society_id
    
    if update_dict:
        universe.modify_agent(agent_id, update_dict)
    
    await log_event(EventType.AGENT_MODIFIED, {"agent_id": agent_id, "updates": update_dict})
    return agent.to_dict()

@api_router.delete("/agents/{agent_id}")
async def delete_agent(agent_id: str):
    success = universe.remove_agent(agent_id)
    if not success:
        raise HTTPException(status_code=404, detail="Agent not found")
    await log_event(EventType.AGENT_DIED, {"agent_id": agent_id, "manual": True})
    return {"status": "deleted", "agent_id": agent_id}


# ============= Mother AI Chat =============

@api_router.post("/chat", response_model=ChatResponse)
async def chat_with_mother(request: ChatRequest):
    user_msg = ChatMessage(role=ChatRole.USER, content=request.message, session_id=request.session_id)
    await db.chat_messages.insert_one(user_msg.model_dump())
    
    response = await mother_ai.respond(request.message)
    
    mother_msg = ChatMessage(
        role=ChatRole.MOTHER,
        content=response.get("reply", ""),
        session_id=request.session_id,
        metadata={"command_type": response.get("command_type")}
    )
    await db.chat_messages.insert_one(mother_msg.model_dump())
    
    # Log decision if it was an LLM response
    if memory_engine and response.get("command_type") == "llm_response":
        await memory_engine.log_decision(
            trigger="user_query",
            input_data={"message": request.message},
            analysis="Natural language query processed",
            decision="Provided AI response",
            reasoning="Used GPT-5.2 for natural language understanding",
            confidence=0.8
        )
    
    return ChatResponse(
        reply=response.get("reply", ""),
        data=response.get("data"),
        command_type=response.get("command_type")
    )

@api_router.get("/chat/history")
async def get_chat_history(session_id: str = Query(default="default"), limit: int = Query(default=50, le=200)):
    messages = await db.chat_messages.find({"session_id": session_id}, {"_id": 0}).sort("timestamp", -1).limit(limit).to_list(limit)
    messages.reverse()
    return {"messages": messages, "session_id": session_id}

@api_router.delete("/chat/history")
async def clear_chat_history(session_id: str = Query(default="default")):
    result = await db.chat_messages.delete_many({"session_id": session_id})
    return {"deleted": result.deleted_count, "session_id": session_id}


# ============= Memory & Timeline =============

@api_router.get("/memory/stats")
async def get_memory_stats():
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    return await memory_engine.get_memory_stats()

@api_router.post("/memory/snapshot")
async def create_snapshot(
    label: str = Query(default=None),
    notes: str = Query(default=None)
):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    snapshot = await memory_engine.create_snapshot(SnapshotType.MANUAL, label, notes)
    return {"id": snapshot.id, "tick": snapshot.tick, "label": label}

@api_router.get("/memory/snapshots")
async def list_snapshots(
    limit: int = Query(default=50, le=200),
    snapshot_type: str = Query(default=None)
):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    stype = SnapshotType(snapshot_type) if snapshot_type else None
    return await memory_engine.list_snapshots(limit=limit, snapshot_type=stype)

@api_router.get("/memory/snapshots/{snapshot_id}")
async def get_snapshot(snapshot_id: str):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    snapshot = await memory_engine.get_snapshot(snapshot_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return snapshot.model_dump()

@api_router.get("/memory/timeline")
async def get_timeline(
    start_tick: int = Query(default=None),
    end_tick: int = Query(default=None),
    categories: str = Query(default=None),
    min_importance: int = Query(default=None),
    limit: int = Query(default=100, le=500)
):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    cats = categories.split(",") if categories else None
    return await memory_engine.get_timeline(start_tick, end_tick, cats, min_importance, limit)

@api_router.get("/memory/epochs")
async def get_epochs(limit: int = Query(default=20)):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    return await memory_engine.get_epochs(limit)

@api_router.get("/memory/epochs/current")
async def get_current_epoch():
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    return await memory_engine.get_current_epoch()

@api_router.post("/memory/epochs")
async def start_new_epoch(name: str = Query(...), description: str = Query(default="")):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    epoch = await memory_engine.start_new_epoch(name, description)
    return epoch.model_dump()


# ============= Replay =============

@api_router.get("/replay/range")
async def get_replay_range():
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    return await memory_engine.get_replay_range()

@api_router.get("/replay/frame/{tick}")
async def get_replay_frame(tick: int):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    return await memory_engine.get_replay_frame(tick)

@api_router.post("/replay/session")
async def create_replay_session(start_tick: int = Query(...), end_tick: int = Query(default=None)):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    session = await memory_engine.create_replay_session(start_tick, end_tick)
    return session.model_dump()


# ============= Alerts =============

@api_router.get("/alerts")
async def get_alerts(unresolved_only: bool = Query(default=True), limit: int = Query(default=50)):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    return await memory_engine.get_alerts(unresolved_only, limit)

@api_router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    success = await memory_engine.acknowledge_alert(alert_id)
    if not success:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"status": "acknowledged"}

@api_router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str, notes: str = Query(default=None)):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    success = await memory_engine.resolve_alert(alert_id, notes)
    if not success:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"status": "resolved"}


# ============= Intelligence =============

@api_router.post("/intelligence/analyze/population")
async def analyze_population():
    if not intelligence_engine:
        raise HTTPException(status_code=503, detail="Intelligence engine not available")
    return await intelligence_engine.analyze_population()

@api_router.post("/intelligence/analyze/agent/{agent_id}")
async def analyze_agent(agent_id: str):
    if not intelligence_engine:
        raise HTTPException(status_code=503, detail="Intelligence engine not available")
    return await intelligence_engine.analyze_agent(agent_id)

@api_router.post("/intelligence/patterns")
async def detect_patterns():
    if not intelligence_engine:
        raise HTTPException(status_code=503, detail="Intelligence engine not available")
    return await intelligence_engine.detect_patterns()

@api_router.post("/intelligence/predict")
async def predict_future(ticks_ahead: int = Query(default=100, ge=10, le=1000)):
    if not intelligence_engine:
        raise HTTPException(status_code=503, detail="Intelligence engine not available")
    return await intelligence_engine.predict_future(ticks_ahead)

@api_router.post("/intelligence/report")
async def generate_report():
    if not intelligence_engine:
        raise HTTPException(status_code=503, detail="Intelligence engine not available")
    return await intelligence_engine.generate_report()

@api_router.post("/intelligence/ask")
async def ask_intelligence(question: str = Query(...)):
    if not intelligence_engine:
        raise HTTPException(status_code=503, detail="Intelligence engine not available")
    answer = await intelligence_engine.answer_question(question)
    return {"question": question, "answer": answer}


# ============= Semantic Memory =============

@api_router.get("/memory/search")
async def search_memory(
    query: str = Query(default=None),
    memory_type: str = Query(default=None),
    tags: str = Query(default=None),
    limit: int = Query(default=20)
):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    tag_list = tags.split(",") if tags else None
    return await memory_engine.search_memory(query, memory_type, tag_list, limit)

@api_router.post("/memory/store")
async def store_memory(
    memory_type: str = Query(...),
    title: str = Query(...),
    content: str = Query(...),
    importance: float = Query(default=0.5),
    tags: str = Query(default=None)
):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    tag_list = tags.split(",") if tags else None
    memory = await memory_engine.store_memory(memory_type, title, content, importance, tag_list)
    return memory.model_dump()


# ============= Decisions Log =============

@api_router.get("/decisions")
async def get_decisions(limit: int = Query(default=50)):
    if not memory_engine:
        raise HTTPException(status_code=503, detail="Memory engine not available")
    return await memory_engine.get_decisions(limit)


# ============= Projects =============

@api_router.get("/projects")
async def list_projects():
    projects = await db.projects.find({}, {"_id": 0}).to_list(100)
    return {"projects": projects}

@api_router.post("/projects")
async def create_project(project: ProjectCreate):
    proj = Project(name=project.name, description=project.description, owner=project.owner)
    await db.projects.insert_one(proj.model_dump())
    await log_event(EventType.PROJECT_CREATED, {"project_id": proj.id, "name": proj.name})
    if memory_engine:
        await memory_engine.log_timeline_event("project_created", "project", {"name": proj.name}, importance=6)
    return proj.model_dump()

@api_router.get("/projects/{project_id}")
async def get_project(project_id: str):
    project = await db.projects.find_one({"id": project_id}, {"_id": 0})
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@api_router.delete("/projects/{project_id}")
async def delete_project(project_id: str):
    result = await db.projects.delete_one({"id": project_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"status": "deleted", "project_id": project_id}


# ============= Societies =============

@api_router.get("/societies")
async def list_societies():
    societies = await db.societies.find({}, {"_id": 0}).to_list(100)
    return {"societies": societies}

@api_router.post("/societies")
async def create_society(society: SocietyCreate):
    soc = Society(name=society.name, ethics=society.ethics, description=society.description)
    await db.societies.insert_one(soc.model_dump())
    await log_event(EventType.SOCIETY_CREATED, {"society_id": soc.id, "name": soc.name})
    if memory_engine:
        await memory_engine.log_timeline_event("society_created", "society", {"name": soc.name}, importance=6)
    return soc.model_dump()

@api_router.get("/societies/{society_id}")
async def get_society(society_id: str):
    society = await db.societies.find_one({"id": society_id}, {"_id": 0})
    if not society:
        raise HTTPException(status_code=404, detail="Society not found")
    return society

@api_router.post("/societies/{society_id}/members")
async def add_society_member(society_id: str, agent_id: str = Query(...)):
    society = await db.societies.find_one({"id": society_id})
    if not society:
        raise HTTPException(status_code=404, detail="Society not found")
    agent = universe.find_by_id(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    await db.societies.update_one({"id": society_id}, {"$addToSet": {"member_ids": agent_id}})
    agent.society_id = society_id
    return {"status": "added", "society_id": society_id, "agent_id": agent_id}


# ============= Events / Logs =============

async def log_event(event_type: EventType, data: Dict[str, Any], agent_id: str = None):
    event = Event(event_type=event_type, tick=universe.tick, data=data, agent_id=agent_id)
    await db.events.insert_one(event.model_dump())

@api_router.get("/events")
async def get_events(event_type: Optional[EventType] = None, limit: int = Query(default=100, le=500)):
    query = {}
    if event_type:
        query["event_type"] = event_type
    events = await db.events.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit).to_list(limit)
    return {"events": events}

@api_router.delete("/events")
async def clear_events():
    result = await db.events.delete_many({})
    return {"deleted": result.deleted_count}


# ============= Orchestration (Phase 4) =============

@api_router.get("/orchestration/stats")
async def get_orchestration_stats():
    if not router:
        raise HTTPException(status_code=503, detail="Router not available")
    return router.get_stats()

@api_router.post("/orchestration/route")
async def route_task(
    task_type: str = Query(...),
    prompt: str = Query(...),
    force_agent: str = Query(default=None)
):
    if not router:
        raise HTTPException(status_code=503, detail="Router not available")
    try:
        ttype = TaskType(task_type)
        fagent = AIRole(force_agent) if force_agent else None
        result = await router.route_task(ttype, prompt, fagent)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/orchestration/consensus")
async def get_consensus(
    prompt: str = Query(...),
    require_auditor: bool = Query(default=False)
):
    if not router:
        raise HTTPException(status_code=503, detail="Router not available")
    return await router.get_consensus(prompt, require_auditor)

@api_router.get("/orchestration/auto-reports")
async def get_auto_reports(limit: int = Query(default=20)):
    if not autopilot:
        raise HTTPException(status_code=503, detail="AutoPilot not available")
    return autopilot.get_auto_reports(limit)

@api_router.post("/orchestration/compare-epochs")
async def compare_epochs(
    epoch1_id: str = Query(...),
    epoch2_id: str = Query(...)
):
    if not autopilot:
        raise HTTPException(status_code=503, detail="AutoPilot not available")
    return await autopilot.compare_epochs(epoch1_id, epoch2_id)


# ============= Governance (Phase 6) =============

class EventInjection(BaseModel):
    event_type: str
    params: Dict[str, Any] = {}

@api_router.post("/governance/inject")
async def inject_event(event: EventInjection):
    if not governance:
        raise HTTPException(status_code=503, detail="Governance not available")
    return await governance.inject_event(event.event_type, event.params)

@api_router.get("/governance/interventions")
async def get_interventions(limit: int = Query(default=50)):
    if not governance:
        raise HTTPException(status_code=503, detail="Governance not available")
    return governance.get_interventions(limit)

@api_router.post("/governance/scenario")
async def create_scenario(
    name: str = Query(...),
    description: str = Query(default=""),
    events: str = Query(...)  # JSON string of events array
):
    if not governance:
        raise HTTPException(status_code=503, detail="Governance not available")
    try:
        events_list = json.loads(events)
        return await governance.create_scenario(name, description, events_list)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid events JSON")

@api_router.get("/governance/scenarios")
async def get_scenarios():
    if not governance:
        raise HTTPException(status_code=503, detail="Governance not available")
    return governance.get_scenarios()

@api_router.post("/governance/scenario/{scenario_id}/execute")
async def execute_scenario(scenario_id: str):
    if not governance:
        raise HTTPException(status_code=503, detail="Governance not available")
    return await governance.execute_scenario(scenario_id)

@api_router.post("/governance/recommend")
async def get_recommendation(context: str = Query(...)):
    if not governance:
        raise HTTPException(status_code=503, detail="Governance not available")
    return await governance.get_ai_recommendation(context)


# ============= Voice Interface (Jarvis) =============

class TTSRequest(BaseModel):
    text: str
    voice: Optional[str] = None
    speed: Optional[float] = None

class STTRequest(BaseModel):
    audio_base64: str
    language: Optional[str] = None

@api_router.get("/voice/config")
async def get_voice_config():
    """Get current voice configuration and available voices"""
    return voice_engine.get_config()

@api_router.post("/voice/tts")
async def text_to_speech(request: TTSRequest):
    """Convert text to speech audio (returns base64)"""
    result = await voice_engine.text_to_speech(
        text=request.text,
        voice=request.voice,
        speed=request.speed
    )
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "TTS failed"))
    return result

@api_router.post("/voice/stt")
async def speech_to_text(request: STTRequest):
    """Convert speech audio to text (accepts base64)"""
    result = await voice_engine.speech_to_text_base64(
        audio_base64=request.audio_base64,
        language=request.language
    )
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "STT failed"))
    return result

@api_router.post("/voice/set-voice")
async def set_voice(voice: str = Query(...)):
    """Change the current voice"""
    if voice not in AVAILABLE_VOICES:
        raise HTTPException(status_code=400, detail=f"Invalid voice. Available: {list(AVAILABLE_VOICES.keys())}")
    voice_engine.set_voice(voice)
    return {"success": True, "voice": voice}

@api_router.post("/voice/set-speed")
async def set_speed(speed: float = Query(..., ge=0.25, le=4.0)):
    """Change speech speed (0.25 to 4.0)"""
    voice_engine.set_speed(speed)
    return {"success": True, "speed": speed}


# ============= Web Search =============

class WebSearchRequest(BaseModel):
    query: str
    num_results: int = 5

class WebFetchRequest(BaseModel):
    url: str
    extract_text: bool = True

@api_router.post("/web/search")
async def web_search(request: WebSearchRequest):
    """Search the web for information"""
    result = await web_search_engine.search_web(request.query, request.num_results)
    return result

@api_router.post("/web/fetch")
async def web_fetch(request: WebFetchRequest):
    """Fetch content from a webpage"""
    result = await web_search_engine.fetch_webpage(request.url, request.extract_text)
    return result

@api_router.post("/web/search-summarize")
async def web_search_summarize(request: WebSearchRequest):
    """Search web and get AI-summarized results"""
    result = await web_search_engine.search_and_summarize(request.query, request.num_results)
    return result

@api_router.get("/web/history")
async def web_history(limit: int = Query(default=20, le=100)):
    """Get web search history"""
    return {"history": web_search_engine.get_history(limit)}


# ============= Advanced Evolution (NanoAgents) =============

@api_router.get("/evolution/agents")
async def get_evolution_agents():
    """Get all NanoAgents with advanced genetics"""
    evo = get_evolution_manager()
    return {
        "agents": {aid: a.to_dict() for aid, a in evo['agents'].items()},
        "count": len(evo['agents'])
    }

@api_router.post("/evolution/create-agent")
async def create_nano_agent(
    specialty: str = Query(default=None),
    custom_genes: str = Query(default=None)
):
    """Create a new NanoAgent"""
    evo = get_evolution_manager()
    genes = None
    if custom_genes:
        try:
            genes = AdvancedGenes.from_dict(json.loads(custom_genes))
        except:
            pass
    
    agent = NanoAgent(specialty=specialty, genes=genes)
    evo['agents'][agent.agent_id] = agent
    
    return agent.to_dict()

@api_router.post("/evolution/step")
async def evolution_step():
    """Run one evolution step for all NanoAgents"""
    evo = get_evolution_manager()
    elite = evo['elite_group']
    
    active_agents = [a for a in evo['agents'].values() if a.status == 'active']
    births = []
    deaths = []
    actions = []
    
    # Each agent acts and steps
    for agent in active_agents:
        action = agent.act()
        actions.append({'agent': agent.agent_id, 'action': action.action, 'success': action.success})
        agent.step()
        
        # Check for elite status
        if elite.evaluate_for_elite(agent):
            elite.add_to_elite(agent)
        
        # Check death
        if agent.status == 'dormant':
            deaths.append(agent.agent_id)
    
    # Reproduction pairs
    reproducible = [a for a in active_agents if a.can_reproduce()]
    for i in range(0, len(reproducible) - 1, 2):
        parent1 = reproducible[i]
        parent2 = reproducible[i + 1]
        
        fusion_chance = (parent1.genes.fusion + parent2.genes.fusion) / 2 * 0.3
        if random.random() < fusion_chance:
            child = parent1.reproduce_with(parent2)
            if child:
                evo['agents'][child.agent_id] = child
                births.append({
                    'child': child.agent_id,
                    'parents': [parent1.agent_id, parent2.agent_id]
                })
    
    # Elite action
    artifact = elite.elite_action(evo['agents'])
    
    return {
        "tick": int(time.time()),
        "active_agents": len([a for a in evo['agents'].values() if a.status == 'active']),
        "total_agents": len(evo['agents']),
        "births": births,
        "deaths": deaths,
        "actions_count": len(actions),
        "elite_artifact": artifact
    }

@api_router.get("/evolution/elite")
async def get_elite_group():
    """Get elite group status"""
    evo = get_evolution_manager()
    return evo['elite_group'].to_dict()

@api_router.get("/evolution/lineage/{agent_id}")
async def get_agent_lineage(agent_id: str):
    """Get lineage tree for an agent"""
    evo = get_evolution_manager()
    
    def build_lineage(aid: str, depth: int = 0) -> Optional[Dict]:
        if depth > 10 or aid not in evo['agents']:
            return None
        
        agent = evo['agents'][aid]
        return {
            'id': agent.agent_id,
            'marker': agent.marker,
            'generation': agent.generation,
            'specialty': agent.specialty,
            'status': agent.status,
            'parents': [build_lineage(p, depth + 1) for p in agent.parents if p in evo['agents']],
            'children': [build_lineage(c, depth + 1) for c in agent.children[:5] if c in evo['agents']]
        }
    
    return build_lineage(agent_id)

@api_router.get("/evolution/artifacts")
async def get_artifacts(limit: int = Query(default=50)):
    """Get artifacts created by agents and elite"""
    evo = get_evolution_manager()
    all_artifacts = list(evo['elite_group'].artifacts)
    
    for agent in evo['agents'].values():
        if agent.artifacts_created:
            all_artifacts.extend([{'id': aid} for aid in agent.artifacts_created[-10:]])
    
    return {"artifacts": all_artifacts[-limit:]}

@api_router.get("/evolution/language-stats")
async def get_language_evolution_stats():
    """Get language model diversity stats for all agents"""
    evo = get_evolution_manager()
    stats = {}
    
    for aid, agent in evo['agents'].items():
        stats[aid] = {
            'diversity_score': agent.language_model.diversity_score(),
            'total_ngrams': agent.language_model.total,
            'specialty': agent.specialty,
            'status': agent.status
        }
    
    return stats


# ============= Omnipotent Core (Multi-AI, APIs, Development) =============

class OmniAIRequest(BaseModel):
    message: str
    task_type: str = "chat"
    model: Optional[str] = None
    session_id: str = "default"

class OmniAPIRequest(BaseModel):
    api_name: str
    endpoint: str
    method: str = "GET"
    headers: Optional[Dict] = None
    data: Optional[Dict] = None
    auth_token: Optional[str] = None

class OmniCodeRequest(BaseModel):
    requirements: str
    language: str = "python"
    framework: Optional[str] = None

class OmniAppRequest(BaseModel):
    description: str
    app_type: str = "web"
    tech_stack: Optional[List[str]] = None

@api_router.get("/omni/capabilities")
async def get_capabilities():
    """Get Mother AI capabilities and permissions"""
    return omnipotent_core.get_capabilities()

@api_router.get("/omni/models")
async def get_available_models():
    """Get all available AI models"""
    return {"models": omnipotent_core.get_available_models()}

@api_router.post("/omni/ai")
async def omni_ai_query(request: OmniAIRequest):
    """Route query to appropriate AI model"""
    task_map = {
        "chat": OmniTaskType.CHAT,
        "analysis": OmniTaskType.ANALYSIS,
        "code": OmniTaskType.CODE,
        "creative": OmniTaskType.CREATIVE,
        "search": OmniTaskType.SEARCH,
        "system": OmniTaskType.SYSTEM,
        "development": OmniTaskType.DEVELOPMENT,
    }
    task_type = task_map.get(request.task_type, OmniTaskType.CHAT)
    
    result = await omnipotent_core.route_to_ai(
        message=request.message,
        task_type=task_type,
        model_override=request.model,
        session_id=request.session_id
    )
    return result

@api_router.post("/omni/connect-api")
async def omni_connect_api(request: OmniAPIRequest):
    """Connect to external API"""
    result = await omnipotent_core.connect_external_api(
        api_name=request.api_name,
        endpoint=request.endpoint,
        method=request.method,
        headers=request.headers,
        data=request.data,
        auth_token=request.auth_token
    )
    return result

@api_router.post("/omni/generate-code")
async def omni_generate_code(request: OmniCodeRequest):
    """Generate code using AI"""
    result = await omnipotent_core.generate_code(
        requirements=request.requirements,
        language=request.language,
        framework=request.framework
    )
    return result

@api_router.post("/omni/develop-app")
async def omni_develop_app(request: OmniAppRequest):
    """Generate complete app specification"""
    result = await omnipotent_core.develop_app(
        app_description=request.description,
        app_type=request.app_type,
        tech_stack=request.tech_stack
    )
    return result

@api_router.post("/omni/analyze")
async def omni_analyze_data(
    data: Dict[str, Any],
    analysis_type: str = Query(default="general"),
    questions: List[str] = Query(default=[])
):
    """Analyze data using AI"""
    result = await omnipotent_core.analyze_data(
        data=data,
        analysis_type=analysis_type,
        questions=questions
    )
    return result

@api_router.get("/omni/action-log")
async def get_action_log(limit: int = Query(default=50)):
    """Get Mother AI action log"""
    return {"log": omnipotent_core.get_action_log(limit)}

@api_router.post("/omni/set-permission")
async def set_permission(permission: str = Query(...), value: bool = Query(...)):
    """Set a permission (code_execution, etc.)"""
    success = omnipotent_core.set_permission(permission, value)
    return {"success": success, "permission": permission, "value": value}


# ============= Enhanced Web Search =============

@api_router.post("/search/query")
async def enhanced_search_query(request: WebSearchRequest):
    """Enhanced web search with multiple fallbacks"""
    result = await enhanced_search.search(request.query, request.num_results)
    return result

@api_router.post("/search/fetch")
async def enhanced_fetch_page(request: WebFetchRequest):
    """Fetch webpage content"""
    result = await enhanced_search.fetch_page(request.url)
    return result

@api_router.post("/search/summarize")
async def enhanced_search_summarize(request: WebSearchRequest):
    """Search and get AI summary"""
    result = await enhanced_search.search_and_summarize(request.query, request.num_results)
    return result

@api_router.get("/search/history")
async def enhanced_search_history(limit: int = Query(default=20)):
    """Get search history"""
    return {"history": enhanced_search.get_history(limit)}


# ============= ULTRON SYSTEM - Quantum, Security, Multiverse, Civilizations =============

# --- Quantum Core ---

class QuantumJobRequest(BaseModel):
    circuit_description: str
    num_qubits: int = 8
    shots: int = 1000

class QuantumOptimizeRequest(BaseModel):
    variables: int = 4
    iterations: int = 100
    objective: str = "minimize"

@api_router.get("/quantum/state")
async def get_quantum_state():
    """Get quantum core state"""
    return quantum_core.get_state()

@api_router.post("/quantum/submit")
async def submit_quantum_job(request: QuantumJobRequest):
    """Submit a quantum circuit job"""
    job_id = quantum_core.submit_circuit(
        request.circuit_description,
        request.num_qubits,
        request.shots
    )
    return {"job_id": job_id, "status": "submitted"}

@api_router.get("/quantum/job/{job_id}")
async def get_quantum_job(job_id: str):
    """Get quantum job result"""
    result = quantum_core.get_job_result(job_id)
    if not result:
        raise HTTPException(status_code=404, detail="Job not found")
    return result

@api_router.post("/quantum/optimize")
async def quantum_optimize(request: QuantumOptimizeRequest):
    """Run quantum optimization"""
    result = quantum_core.quantum_optimize({
        'variables': request.variables,
        'iterations': request.iterations
    })
    return result

@api_router.get("/quantum/random")
async def quantum_random(bits: int = Query(default=64, le=128)):
    """Generate quantum random number"""
    return {"random": quantum_core.quantum_random(bits), "bits": bits}


# --- Security Core ---

@api_router.get("/security/stats")
async def get_security_stats():
    """Get security statistics"""
    return security_core.get_stats()

@api_router.get("/security/events")
async def get_security_events(
    limit: int = Query(default=50),
    include_neutralized: bool = Query(default=True)
):
    """Get security events"""
    return {"events": security_core.get_events(limit, include_neutralized)}

@api_router.post("/security/neutralize/{event_id}")
async def neutralize_threat(event_id: str, action: str = Query(default="block")):
    """Neutralize a security threat"""
    success = security_core.neutralize_threat(event_id, action)
    return {"success": success, "event_id": event_id, "action": action}

@api_router.post("/security/scan")
async def scan_activity(agent_id: str, action: str, data: Dict[str, Any] = {}):
    """Scan activity for threats"""
    event = security_core.scan_activity(agent_id, action, data)
    if event:
        return {"threat_detected": True, "event": event.__dict__}
    return {"threat_detected": False}


# --- Multiverse ---

class CreateUniverseRequest(BaseModel):
    owner_id: str
    name: str
    initial_resources: float = 100.0

@api_router.get("/multiverse/list")
async def list_universes():
    """List all universes"""
    return {"universes": multiverse.list_universes(), "count": len(multiverse.universes)}

@api_router.post("/multiverse/create")
async def create_universe(request: CreateUniverseRequest):
    """Create a new universe"""
    universe = multiverse.create_universe(
        request.owner_id,
        request.name,
        request.initial_resources
    )
    return {"success": True, "universe": universe.__dict__}

@api_router.get("/multiverse/{universe_id}")
async def get_universe_details(universe_id: str):
    """Get universe details"""
    univ = multiverse.get_universe(universe_id)
    if not univ:
        raise HTTPException(status_code=404, detail="Universe not found")
    return univ.__dict__

@api_router.post("/multiverse/{universe_id}/evolve")
async def evolve_universe(universe_id: str):
    """Evolve a universe"""
    result = multiverse.evolve_universe(universe_id)
    return result

@api_router.post("/multiverse/transfer")
async def transfer_resources(from_id: str, to_id: str, amount: float):
    """Transfer resources between universes"""
    success = multiverse.transfer_between_universes(from_id, to_id, amount)
    return {"success": success}


# --- Civilizations ---

class FoundCivilizationRequest(BaseModel):
    name: str
    founder_id: str
    universe_id: str
    government_type: str = "autonomous"

@api_router.get("/civilizations/list")
async def list_civilizations():
    """List all civilizations"""
    return {"civilizations": civilization_mgr.list_civilizations()}

@api_router.post("/civilizations/found")
async def found_civilization(request: FoundCivilizationRequest):
    """Found a new civilization"""
    civ = civilization_mgr.found_civilization(
        request.name,
        request.founder_id,
        request.universe_id,
        request.government_type
    )
    return {"success": True, "civilization": civ.__dict__}

@api_router.get("/civilizations/{civ_id}")
async def get_civilization(civ_id: str):
    """Get civilization details"""
    civ = civilization_mgr.get_civilization(civ_id)
    if not civ:
        raise HTTPException(status_code=404, detail="Civilization not found")
    return civ

@api_router.post("/civilizations/{civ_id}/join")
async def join_civilization(civ_id: str, agent_id: str):
    """Join a civilization"""
    success = civilization_mgr.join_civilization(civ_id, agent_id)
    return {"success": success}

@api_router.post("/civilizations/{civ_id}/develop")
async def develop_civilization_tech(civ_id: str, research_points: float = Query(default=10.0)):
    """Develop civilization technology"""
    result = civilization_mgr.develop_technology(civ_id, research_points)
    return result

@api_router.post("/civilizations/{civ_id}/evolve")
async def evolve_civilization(civ_id: str):
    """Evolve a civilization"""
    result = civilization_mgr.evolve_civilization(civ_id)
    return result


# --- Existential Domains ---

@api_router.get("/domains/list")
async def list_existential_domains():
    """List all existential domains"""
    return {
        "domains": [
            {"id": d.value, "name": d.name.replace("_", " ").title()}
            for d in ExistentialDomain
        ],
        "count": len(ExistentialDomain)
    }


# ============= Global Awareness & Navigation =============

@api_router.get("/awareness/status")
async def get_awareness_status():
    """Get Mother AI global awareness status"""
    return global_awareness.get_awareness_status()

@api_router.get("/awareness/domains")
async def get_all_universal_domains():
    """Get ALL domains of existence (140+)"""
    return {
        "domains": get_all_domains(),
        "total": len(UniversalDomain)
    }

@api_router.post("/awareness/scan")
async def scan_for_info(topics: List[str] = []):
    """Scan internet for new information"""
    result = await global_awareness.scan_for_information(topics if topics else None)
    return result

@api_router.post("/awareness/ask")
async def ask_mother_ai(question: str, use_web: bool = True):
    """Ask Mother AI anything - she knows everything"""
    result = await global_awareness.ask_about(question, use_web)
    return result

@api_router.post("/awareness/monitor/{domain}")
async def monitor_domain(domain: str):
    """Monitor a specific domain for updates"""
    try:
        domain_enum = UniversalDomain(domain)
        result = await global_awareness.monitor_domain(domain_enum)
        return result
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Unknown domain: {domain}")

@api_router.get("/awareness/news")
async def get_news_feed(domain: str = None, limit: int = Query(default=20)):
    """Get news feed, optionally filtered by domain"""
    return {"news": global_awareness.get_news_feed(domain, limit)}


# --- Autonomous Navigation ---

@api_router.post("/navigate/explore")
async def explore_web(starting_url: str = None, depth: int = Query(default=2)):
    """Explore internet from a starting point"""
    result = await navigator.explore(starting_url, depth)
    return result

@api_router.post("/navigate/search-everywhere")
async def search_everywhere(query: str):
    """Search everywhere on internet"""
    result = await navigator.search_everywhere(query)
    return result

@api_router.post("/navigate/fetch-analyze")
async def fetch_and_analyze(url: str):
    """Fetch URL and analyze with AI"""
    result = await navigator.fetch_and_analyze(url)
    return result

@api_router.get("/navigate/history")
async def get_navigation_history(limit: int = Query(default=50)):
    """Get navigation history"""
    return {"history": navigator.get_history(limit)}

@api_router.get("/navigate/stats")
async def get_navigation_stats():
    """Get navigation statistics"""
    return navigator.get_stats()


# ============= Self-Maintenance System =============

@api_router.get("/maintenance/status")
async def get_maintenance_status():
    """Get system maintenance status"""
    return maintenance_sys.get_system_status()

@api_router.post("/maintenance/diagnostics")
async def run_system_diagnostics():
    """Run full system diagnostics"""
    result = await maintenance_sys.run_diagnostics()
    return {
        "health": result.health.value,
        "cpu": result.cpu_usage,
        "memory": result.memory_usage,
        "errors": result.errors_detected,
        "warnings": result.warnings,
        "recommendations": result.recommendations
    }

@api_router.post("/maintenance/repair")
async def auto_repair_system(issue_type: str = None):
    """Auto-repair detected issues"""
    result = await maintenance_sys.auto_repair(issue_type)
    return result

@api_router.post("/maintenance/security-harden")
async def harden_security():
    """Harden system security"""
    result = await maintenance_sys.security_hardening()
    return result

@api_router.post("/maintenance/optimize")
async def optimize_performance():
    """Optimize system performance"""
    result = await maintenance_sys.optimize_performance()
    return result

@api_router.post("/maintenance/generate-fix")
async def generate_code_fix(bug_description: str):
    """Generate code fix for a bug using AI"""
    result = await maintenance_sys.generate_code_fix(bug_description)
    return result

@api_router.get("/maintenance/log")
async def get_maintenance_log(limit: int = Query(default=50)):
    """Get maintenance log"""
    return {"log": maintenance_sys.get_maintenance_log(limit)}


# ============= GitHub Connector =============

@api_router.post("/github/search")
async def search_github(query: str, limit: int = Query(default=10)):
    """Search GitHub repositories"""
    result = await github_connector.search_repos(query, limit)
    return result

@api_router.get("/github/trending")
async def get_trending_repos(language: str = None):
    """Get trending repositories"""
    result = await github_connector.get_trending(language)
    return result

@api_router.get("/github/repo/{owner}/{repo}")
async def get_repo_content(owner: str, repo: str, path: str = ""):
    """Get repository content"""
    result = await github_connector.fetch_repo_content(f"{owner}/{repo}", path)
    return result

@api_router.post("/github/examples")
async def get_code_examples(topic: str):
    """Find code examples on GitHub"""
    result = await github_connector.get_code_examples(topic)
    return result


# ============= Desktop Agent =============

@api_router.get("/desktop/capabilities")
async def get_desktop_capabilities():
    """Get desktop agent capabilities"""
    return {"capabilities": desktop_agent.get_capabilities()}

@api_router.post("/desktop/execute")
async def execute_desktop_command(command: str, safe_mode: bool = True):
    """Execute system command"""
    result = await desktop_agent.execute_command(command, safe_mode)
    return result

@api_router.get("/desktop/system-info")
async def get_desktop_system_info():
    """Get system information"""
    result = await desktop_agent.get_system_info()
    return result

@api_router.get("/desktop/history")
async def get_command_history(limit: int = Query(default=20)):
    """Get command history"""
    return {"history": desktop_agent.get_history(limit)}


# ============= MT5 Trading =============

@api_router.post("/trading/connect")
async def connect_mt5(account: int = None, password: str = None, server: str = None):
    """Connect to MetaTrader 5"""
    result = await mt5_connector.connect(account, password, server)
    return result

@api_router.get("/trading/account")
async def get_trading_account():
    """Get trading account info"""
    result = await mt5_connector.get_account_info()
    return result

@api_router.get("/trading/positions")
async def get_trading_positions():
    """Get open positions"""
    result = await mt5_connector.get_positions()
    return result

class TradeOrderRequest(BaseModel):
    symbol: str
    order_type: str
    volume: float
    price: float = None
    stop_loss: float = None
    take_profit: float = None
    comment: str = ""

@api_router.post("/trading/order")
async def place_trade_order(request: TradeOrderRequest):
    """Place a trading order"""
    result = await mt5_connector.place_order(
        symbol=request.symbol,
        order_type=request.order_type,
        volume=request.volume,
        price=request.price,
        stop_loss=request.stop_loss,
        take_profit=request.take_profit,
        comment=request.comment
    )
    return result

@api_router.post("/trading/close/{ticket}")
async def close_trading_position(ticket: int):
    """Close a trading position"""
    result = await mt5_connector.close_position(ticket)
    return result

@api_router.get("/trading/market/{symbol}")
async def get_market_data(symbol: str):
    """Get market data for a symbol"""
    result = await mt5_connector.get_market_data(symbol)
    return result

@api_router.get("/trading/history")
async def get_trading_history(limit: int = Query(default=50)):
    """Get trading history"""
    return {"history": mt5_connector.get_trade_history(limit)}


# ============= WebSocket =============


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        metrics = universe.get_metrics()
        agents = universe.snapshot()[:100]
        await websocket.send_json({
            "type": "initial",
            "data": {"metrics": metrics, "agents": agents, "is_running": universe.is_running()}
        })
        
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30)
                message = json.loads(data)
                
                if message.get("type") == "command":
                    response = await mother_ai.respond(message.get("command", ""))
                    await websocket.send_json({"type": "command_response", "data": response})
                elif message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
            except asyncio.TimeoutError:
                await websocket.send_json({"type": "keepalive"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


# ============= Desktop Agent Download =============

from fastapi.responses import PlainTextResponse

@api_router.get("/desktop/download-agent")
async def download_desktop_agent():
    """Télécharger le script de l'agent desktop Mother AI"""
    code = generate_desktop_agent_installer()
    
    return PlainTextResponse(
        content=code,
        media_type="text/x-python",
        headers={
            "Content-Disposition": "attachment; filename=mother_ai_desktop_agent.py"
        }
    )


# Include all routers
app.include_router(api_router)
app.include_router(evolution_router.router, prefix="/api")
app.include_router(real_universe_router.router, prefix="/api")
app.include_router(advanced_systems_router.router, prefix="/api")
app.include_router(divine_systems_router.router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
