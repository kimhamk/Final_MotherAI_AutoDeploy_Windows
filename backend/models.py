"""
Mother AI - MongoDB Models
Pydantic models for agents, universe, events, projects, societies, chat
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from enum import Enum
import uuid


def generate_id() -> str:
    return str(uuid.uuid4())


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class AgentTraits(BaseModel):
    aggressiveness: float = Field(default=0.5, ge=0.0, le=1.0)
    cooperativeness: float = Field(default=0.5, ge=0.0, le=1.0)
    intelligence: float = Field(default=0.5, ge=0.0, le=1.0)


class AgentPosition(BaseModel):
    x: float = Field(default=0.5, ge=0.0, le=1.0)
    y: float = Field(default=0.5, ge=0.0, le=1.0)
    z: float = Field(default=0.5, ge=0.0, le=1.0)


class Agent(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    marker: str = ""
    generation: int = 0
    position: AgentPosition = Field(default_factory=AgentPosition)
    energy: float = Field(default=1.0, ge=0.0)
    traits: AgentTraits = Field(default_factory=AgentTraits)
    parent_id: Optional[str] = None
    created_at: datetime = Field(default_factory=utc_now)
    last_updated: datetime = Field(default_factory=utc_now)
    is_alive: bool = True
    society_id: Optional[str] = None


class AgentCreate(BaseModel):
    position: Optional[AgentPosition] = None
    traits: Optional[AgentTraits] = None
    energy: Optional[float] = 1.0


class AgentUpdate(BaseModel):
    energy: Optional[float] = None
    traits: Optional[AgentTraits] = None
    position: Optional[AgentPosition] = None
    society_id: Optional[str] = None


class UniverseState(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    name: str = "Kimham Universe"
    tick: int = 0
    is_running: bool = False
    step_interval_ms: int = 250
    max_agents: int = 200
    created_at: datetime = Field(default_factory=utc_now)
    last_tick_at: Optional[datetime] = None


class EventType(str, Enum):
    AGENT_BORN = "agent_born"
    AGENT_DIED = "agent_died"
    AGENT_REPRODUCED = "agent_reproduced"
    AGENT_MODIFIED = "agent_modified"
    UNIVERSE_STARTED = "universe_started"
    UNIVERSE_STOPPED = "universe_stopped"
    UNIVERSE_RESET = "universe_reset"
    PROJECT_CREATED = "project_created"
    SOCIETY_CREATED = "society_created"
    CHAT_MESSAGE = "chat_message"
    MOTHER_AI_RESPONSE = "mother_ai_response"


class Event(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    event_type: EventType
    tick: int = 0
    data: Dict[str, Any] = Field(default_factory=dict)
    agent_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=utc_now)


class ProjectStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Project(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    name: str
    description: str = ""
    owner: str = "system"
    status: ProjectStatus = ProjectStatus.ACTIVE
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ProjectCreate(BaseModel):
    name: str
    description: str = ""
    owner: str = "system"


class Society(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    name: str
    ethics: str = "neutral"
    description: str = ""
    member_ids: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    rules: Dict[str, Any] = Field(default_factory=dict)


class SocietyCreate(BaseModel):
    name: str
    ethics: str = "neutral"
    description: str = ""


class ChatRole(str, Enum):
    USER = "user"
    MOTHER = "mother"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    role: ChatRole
    content: str
    timestamp: datetime = Field(default_factory=utc_now)
    session_id: str = "default"
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    reply: str
    data: Optional[Dict[str, Any]] = None
    command_type: Optional[str] = None


class UniverseSnapshot(BaseModel):
    tick: int
    agent_count: int
    agents: List[Dict[str, Any]]
    timestamp: datetime = Field(default_factory=utc_now)


class UniverseMetrics(BaseModel):
    total_agents: int = 0
    alive_agents: int = 0
    dead_agents: int = 0
    avg_energy: float = 0.0
    avg_generation: float = 0.0
    total_births: int = 0
    total_deaths: int = 0
    max_generation: int = 0
    societies_count: int = 0
    projects_count: int = 0
