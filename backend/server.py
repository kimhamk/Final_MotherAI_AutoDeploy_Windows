"""
Mother AI - FastAPI Server
Main API server with WebSocket support for real-time updates
"""
from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from contextlib import asynccontextmanager
import os
import logging
import asyncio
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

from models import (
    Agent, AgentCreate, AgentUpdate, Event, EventType,
    Project, ProjectCreate, ProjectStatus,
    Society, SocietyCreate,
    ChatMessage, ChatRequest, ChatResponse, ChatRole,
    UniverseMetrics, UniverseSnapshot
)
from universe_engine import get_universe, reset_universe, Universe
from mother_ai_engine import get_mother_ai, MotherAIEngine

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

# Universe instance
universe: Universe = get_universe()
mother_ai: MotherAIEngine = get_mother_ai(universe)

# Background task for broadcasting universe state
async def broadcast_universe_state():
    """Periodically broadcast universe state to all connected clients"""
    while True:
        try:
            if universe.is_running() and manager.active_connections:
                metrics = universe.get_metrics()
                agents = universe.snapshot()[:100]  # Limit for performance
                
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
        
        await asyncio.sleep(0.3)  # 3 updates per second

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Mother AI server...")
    
    # Initialize collections
    await db.agents.create_index("id", unique=True)
    await db.events.create_index("timestamp")
    await db.chat_messages.create_index([("session_id", 1), ("timestamp", 1)])
    
    # Start universe simulation
    universe.start()
    
    # Start background broadcaster
    broadcast_task = asyncio.create_task(broadcast_universe_state())
    
    yield
    
    # Shutdown
    logger.info("Shutting down Mother AI server...")
    broadcast_task.cancel()
    universe.stop()
    client.close()

app = FastAPI(
    title="Mother AI API",
    description="Central Cognitive Organism - Universe Simulation & AI Orchestration",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Router
api_router = APIRouter(prefix="/api")


# ============= Health & Status =============

@api_router.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "Mother AI",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@api_router.get("/")
async def root():
    return {
        "message": "Mother AI - Central Cognitive Organism",
        "version": "1.0.0",
        "universe_running": universe.is_running()
    }


# ============= Universe Control =============

@api_router.get("/universe/metrics", response_model=Dict[str, Any])
async def get_universe_metrics():
    """Get current universe metrics"""
    metrics = universe.get_metrics()
    metrics["is_running"] = universe.is_running()
    return metrics


@api_router.get("/universe/snapshot")
async def get_universe_snapshot(limit: int = Query(default=100, le=200)):
    """Get current universe snapshot with agents"""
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
    """Start universe simulation"""
    universe.start()
    await log_event(EventType.UNIVERSE_STARTED, {"tick": universe.tick})
    return {"status": "started", "tick": universe.tick}


@api_router.post("/universe/stop")
async def stop_universe():
    """Stop universe simulation"""
    universe.stop()
    await log_event(EventType.UNIVERSE_STOPPED, {"tick": universe.tick})
    return {"status": "stopped", "tick": universe.tick}


@api_router.post("/universe/reset")
async def reset_universe_endpoint(count: int = Query(default=25, ge=1, le=100)):
    """Reset universe with new agents"""
    global universe, mother_ai
    universe.stop()
    universe = reset_universe(count)
    mother_ai = get_mother_ai(universe)
    universe.start()
    await log_event(EventType.UNIVERSE_RESET, {"new_count": count})
    return {"status": "reset", "agents_count": count}


@api_router.post("/universe/step")
async def manual_step():
    """Execute single simulation step"""
    result = universe.step()
    return result


# ============= Agents =============

@api_router.get("/agents")
async def list_agents(
    alive_only: bool = Query(default=True),
    limit: int = Query(default=100, le=200)
):
    """List all agents"""
    if alive_only:
        agents = universe.snapshot()[:limit]
    else:
        agents = universe.snapshot_all()[:limit]
    return {"agents": agents, "count": len(agents)}


@api_router.get("/agents/{agent_id}")
async def get_agent(agent_id: str):
    """Get single agent by ID or marker"""
    agent = universe.find_by_marker(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent.to_dict()


@api_router.post("/agents")
async def create_agent(agent_data: AgentCreate):
    """Manually create new agent"""
    traits = agent_data.traits.model_dump() if agent_data.traits else None
    position = agent_data.position.model_dump() if agent_data.position else None
    
    agent = universe.add_agent(traits=traits, position=position)
    if agent_data.energy:
        agent.energy = agent_data.energy
    
    await log_event(EventType.AGENT_BORN, {"agent_id": agent.id, "manual": True})
    return agent.to_dict()


@api_router.patch("/agents/{agent_id}")
async def update_agent(agent_id: str, updates: AgentUpdate):
    """Update agent properties"""
    agent = universe.find_by_marker(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    update_dict = {}
    if updates.energy is not None:
        update_dict["energy"] = updates.energy
    if updates.traits:
        traits = updates.traits.model_dump()
        update_dict.update(traits)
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
    """Kill an agent"""
    success = universe.remove_agent(agent_id)
    if not success:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    await log_event(EventType.AGENT_DIED, {"agent_id": agent_id, "manual": True})
    return {"status": "deleted", "agent_id": agent_id}


# ============= Mother AI Chat =============

@api_router.post("/chat", response_model=ChatResponse)
async def chat_with_mother(request: ChatRequest):
    """Chat with Mother AI"""
    # Save user message
    user_msg = ChatMessage(
        role=ChatRole.USER,
        content=request.message,
        session_id=request.session_id
    )
    await db.chat_messages.insert_one(user_msg.model_dump())
    
    # Get response
    response = await mother_ai.respond(request.message)
    
    # Save Mother response
    mother_msg = ChatMessage(
        role=ChatRole.MOTHER,
        content=response.get("reply", ""),
        session_id=request.session_id,
        metadata={"command_type": response.get("command_type")}
    )
    await db.chat_messages.insert_one(mother_msg.model_dump())
    
    return ChatResponse(
        reply=response.get("reply", ""),
        data=response.get("data"),
        command_type=response.get("command_type")
    )


@api_router.get("/chat/history")
async def get_chat_history(
    session_id: str = Query(default="default"),
    limit: int = Query(default=50, le=200)
):
    """Get chat history"""
    messages = await db.chat_messages.find(
        {"session_id": session_id},
        {"_id": 0}
    ).sort("timestamp", -1).limit(limit).to_list(limit)
    
    messages.reverse()
    return {"messages": messages, "session_id": session_id}


@api_router.delete("/chat/history")
async def clear_chat_history(session_id: str = Query(default="default")):
    """Clear chat history"""
    result = await db.chat_messages.delete_many({"session_id": session_id})
    return {"deleted": result.deleted_count, "session_id": session_id}


# ============= Projects =============

@api_router.get("/projects")
async def list_projects():
    """List all projects"""
    projects = await db.projects.find({}, {"_id": 0}).to_list(100)
    return {"projects": projects}


@api_router.post("/projects")
async def create_project(project: ProjectCreate):
    """Create new project"""
    proj = Project(
        name=project.name,
        description=project.description,
        owner=project.owner
    )
    await db.projects.insert_one(proj.model_dump())
    await log_event(EventType.PROJECT_CREATED, {"project_id": proj.id, "name": proj.name})
    return proj.model_dump()


@api_router.get("/projects/{project_id}")
async def get_project(project_id: str):
    """Get project by ID"""
    project = await db.projects.find_one({"id": project_id}, {"_id": 0})
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@api_router.delete("/projects/{project_id}")
async def delete_project(project_id: str):
    """Delete project"""
    result = await db.projects.delete_one({"id": project_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"status": "deleted", "project_id": project_id}


# ============= Societies =============

@api_router.get("/societies")
async def list_societies():
    """List all societies"""
    societies = await db.societies.find({}, {"_id": 0}).to_list(100)
    return {"societies": societies}


@api_router.post("/societies")
async def create_society(society: SocietyCreate):
    """Create new society"""
    soc = Society(
        name=society.name,
        ethics=society.ethics,
        description=society.description
    )
    await db.societies.insert_one(soc.model_dump())
    await log_event(EventType.SOCIETY_CREATED, {"society_id": soc.id, "name": soc.name})
    return soc.model_dump()


@api_router.get("/societies/{society_id}")
async def get_society(society_id: str):
    """Get society by ID"""
    society = await db.societies.find_one({"id": society_id}, {"_id": 0})
    if not society:
        raise HTTPException(status_code=404, detail="Society not found")
    return society


@api_router.post("/societies/{society_id}/members")
async def add_society_member(society_id: str, agent_id: str = Query(...)):
    """Add agent to society"""
    society = await db.societies.find_one({"id": society_id})
    if not society:
        raise HTTPException(status_code=404, detail="Society not found")
    
    agent = universe.find_by_id(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Update society
    await db.societies.update_one(
        {"id": society_id},
        {"$addToSet": {"member_ids": agent_id}}
    )
    
    # Update agent
    agent.society_id = society_id
    
    return {"status": "added", "society_id": society_id, "agent_id": agent_id}


# ============= Events / Logs =============

async def log_event(event_type: EventType, data: Dict[str, Any], agent_id: str = None):
    """Log an event to database"""
    event = Event(
        event_type=event_type,
        tick=universe.tick,
        data=data,
        agent_id=agent_id
    )
    await db.events.insert_one(event.model_dump())


@api_router.get("/events")
async def get_events(
    event_type: Optional[EventType] = None,
    limit: int = Query(default=100, le=500)
):
    """Get event logs"""
    query = {}
    if event_type:
        query["event_type"] = event_type
    
    events = await db.events.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit).to_list(limit)
    return {"events": events}


@api_router.delete("/events")
async def clear_events():
    """Clear all events"""
    result = await db.events.delete_many({})
    return {"deleted": result.deleted_count}


# ============= WebSocket =============

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        # Send initial state
        metrics = universe.get_metrics()
        agents = universe.snapshot()[:100]
        await websocket.send_json({
            "type": "initial",
            "data": {
                "metrics": metrics,
                "agents": agents,
                "is_running": universe.is_running()
            }
        })
        
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30)
                message = json.loads(data)
                
                # Handle client commands via WebSocket
                if message.get("type") == "command":
                    cmd = message.get("command", "")
                    response = await mother_ai.respond(cmd)
                    await websocket.send_json({
                        "type": "command_response",
                        "data": response
                    })
                
                elif message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
                    
            except asyncio.TimeoutError:
                # Send keepalive
                await websocket.send_json({"type": "keepalive"})
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


# Include router
app.include_router(api_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
