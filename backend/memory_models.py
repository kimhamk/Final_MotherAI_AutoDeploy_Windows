"""
Mother AI - Memory System
Long-term memory with snapshots, timeline, replay capabilities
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


class SnapshotType(str, Enum):
    AUTO = "auto"  # Automatic periodic snapshot
    MANUAL = "manual"  # User-triggered snapshot
    EVENT = "event"  # Triggered by significant event
    CHECKPOINT = "checkpoint"  # Major milestone


class UniverseSnapshot(BaseModel):
    """Complete snapshot of universe state at a point in time"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    tick: int
    timestamp: datetime = Field(default_factory=utc_now)
    snapshot_type: SnapshotType = SnapshotType.AUTO
    
    # Universe metrics at this moment
    metrics: Dict[str, Any] = Field(default_factory=dict)
    
    # All agents state (full data)
    agents: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Societies state
    societies: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Projects state
    projects: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Events since last snapshot
    events_count: int = 0
    births_this_period: int = 0
    deaths_this_period: int = 0
    
    # Optional metadata
    label: Optional[str] = None
    notes: Optional[str] = None


class TimelineEvent(BaseModel):
    """Event in the timeline for replay"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    tick: int
    timestamp: datetime = Field(default_factory=utc_now)
    event_type: str
    category: str = "system"  # system, agent, society, project, mother_ai
    
    # Event data
    data: Dict[str, Any] = Field(default_factory=dict)
    
    # Affected entities
    agent_ids: List[str] = Field(default_factory=list)
    society_id: Optional[str] = None
    project_id: Optional[str] = None
    
    # Importance level (1-10)
    importance: int = 5
    
    # For pattern detection
    tags: List[str] = Field(default_factory=list)


class Epoch(BaseModel):
    """An epoch is a significant period in universe history"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    name: str
    start_tick: int
    end_tick: Optional[int] = None
    start_time: datetime = Field(default_factory=utc_now)
    end_time: Optional[datetime] = None
    
    # Epoch characteristics
    description: str = ""
    dominant_traits: Dict[str, float] = Field(default_factory=dict)
    
    # Statistics
    peak_population: int = 0
    min_population: int = 0
    total_births: int = 0
    total_deaths: int = 0
    
    # Pattern tags
    patterns_detected: List[str] = Field(default_factory=list)
    
    # Mother AI analysis
    ai_summary: Optional[str] = None
    ai_predictions: Optional[Dict[str, Any]] = None


class MemoryEntry(BaseModel):
    """Semantic memory entry for Mother AI"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    
    # Memory type
    memory_type: str  # concept, rule, pattern, observation, decision, prediction
    
    # Content
    title: str
    content: str
    
    # Context
    related_ticks: List[int] = Field(default_factory=list)
    related_epochs: List[str] = Field(default_factory=list)
    related_agents: List[str] = Field(default_factory=list)
    
    # Importance and confidence
    importance: float = 0.5  # 0-1
    confidence: float = 0.5  # 0-1
    
    # For retrieval
    tags: List[str] = Field(default_factory=list)
    embeddings: Optional[List[float]] = None


class DecisionLog(BaseModel):
    """Log of Mother AI decisions for traceability"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    timestamp: datetime = Field(default_factory=utc_now)
    tick: int
    
    # Decision context
    trigger: str  # user_query, auto_analysis, alert, scheduled
    input_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Decision process
    analysis: str = ""
    options_considered: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Final decision
    decision: str
    reasoning: str
    confidence: float = 0.5
    
    # Outcome tracking
    outcome: Optional[str] = None
    outcome_evaluation: Optional[float] = None  # -1 to 1


class AlertType(str, Enum):
    POPULATION_CRASH = "population_crash"
    POPULATION_EXPLOSION = "population_explosion"
    GENETIC_DRIFT = "genetic_drift"
    STAGNATION = "stagnation"
    EXTINCTION_RISK = "extinction_risk"
    ANOMALY = "anomaly"
    MILESTONE = "milestone"
    PATTERN_DETECTED = "pattern_detected"


class Alert(BaseModel):
    """Intelligent alert from Mother AI"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    timestamp: datetime = Field(default_factory=utc_now)
    tick: int
    
    alert_type: AlertType
    severity: str = "medium"  # low, medium, high, critical
    
    title: str
    description: str
    
    # Related data
    metrics_snapshot: Dict[str, Any] = Field(default_factory=dict)
    affected_agents: List[str] = Field(default_factory=list)
    
    # AI analysis
    ai_analysis: Optional[str] = None
    recommendations: List[str] = Field(default_factory=list)
    
    # Status
    acknowledged: bool = False
    resolved: bool = False
    resolution_notes: Optional[str] = None


class ReplaySession(BaseModel):
    """Replay session state"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=generate_id)
    created_at: datetime = Field(default_factory=utc_now)
    
    # Replay range
    start_tick: int
    end_tick: int
    current_tick: int
    
    # Playback state
    is_playing: bool = False
    playback_speed: float = 1.0  # 0.5x, 1x, 2x, 4x, etc.
    
    # Filters
    focus_agents: List[str] = Field(default_factory=list)
    event_filters: List[str] = Field(default_factory=list)
