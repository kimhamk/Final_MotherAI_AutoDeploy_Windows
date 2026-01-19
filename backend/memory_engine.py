"""
Mother AI - Memory Engine
Handles snapshots, timeline, replay, and long-term memory
"""
import asyncio
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Any, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

from memory_models import (
    UniverseSnapshot, SnapshotType, TimelineEvent, Epoch,
    MemoryEntry, DecisionLog, Alert, AlertType, ReplaySession
)

logger = logging.getLogger(__name__)


class MemoryEngine:
    """Central memory system for Mother AI"""
    
    def __init__(self, db: AsyncIOMotorDatabase, universe):
        self.db = db
        self.universe = universe
        self._snapshot_interval = 50  # Snapshot every 50 ticks
        self._last_snapshot_tick = 0
        self._current_epoch: Optional[Epoch] = None
        self._running = False
        self._task = None
        
        # In-memory cache for fast access
        self._recent_events: List[TimelineEvent] = []
        self._alerts: List[Alert] = []
    
    async def initialize(self):
        """Initialize memory system and indexes"""
        # Create indexes
        await self.db.snapshots.create_index("tick")
        await self.db.snapshots.create_index("timestamp")
        await self.db.snapshots.create_index("snapshot_type")
        await self.db.timeline_events.create_index([("tick", 1), ("timestamp", 1)])
        await self.db.timeline_events.create_index("event_type")
        await self.db.timeline_events.create_index("category")
        await self.db.epochs.create_index([("start_tick", 1), ("end_tick", 1)])
        await self.db.memory.create_index("memory_type")
        await self.db.memory.create_index("tags")
        await self.db.decisions.create_index("timestamp")
        await self.db.alerts.create_index([("timestamp", -1)])
        await self.db.alerts.create_index("alert_type")
        
        # Start first epoch if none exists
        await self._ensure_current_epoch()
        
        logger.info("Memory Engine initialized")
    
    async def _ensure_current_epoch(self):
        """Ensure there's an active epoch"""
        if self._current_epoch is None:
            # Check for existing open epoch
            epoch_doc = await self.db.epochs.find_one(
                {"end_tick": None},
                sort=[("start_tick", -1)]
            )
            if epoch_doc:
                self._current_epoch = Epoch(**{k: v for k, v in epoch_doc.items() if k != '_id'})
            else:
                # Create new epoch
                self._current_epoch = Epoch(
                    name=f"Epoch_{datetime.now().strftime('%Y%m%d_%H%M')}",
                    start_tick=self.universe.tick,
                    description="Initial epoch"
                )
                await self.db.epochs.insert_one(self._current_epoch.model_dump())
    
    async def start(self):
        """Start memory engine background tasks"""
        self._running = True
        self._task = asyncio.create_task(self._memory_loop())
        logger.info("Memory Engine started")
    
    async def stop(self):
        """Stop memory engine"""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("Memory Engine stopped")
    
    async def _memory_loop(self):
        """Background loop for automatic snapshots and analysis"""
        while self._running:
            try:
                current_tick = self.universe.tick
                
                # Auto snapshot at intervals
                if current_tick - self._last_snapshot_tick >= self._snapshot_interval:
                    await self.create_snapshot(SnapshotType.AUTO)
                    self._last_snapshot_tick = current_tick
                
                # Check for alerts
                await self._check_alerts()
                
            except Exception as e:
                logger.error(f"Memory loop error: {e}")
            
            await asyncio.sleep(5)  # Check every 5 seconds
    
    # ==================== SNAPSHOTS ====================
    
    async def create_snapshot(
        self, 
        snapshot_type: SnapshotType = SnapshotType.MANUAL,
        label: str = None,
        notes: str = None
    ) -> UniverseSnapshot:
        """Create a complete snapshot of current universe state"""
        metrics = self.universe.get_metrics()
        agents = self.universe.snapshot_all()
        
        # Get societies and projects from DB
        societies = await self.db.societies.find({}, {"_id": 0}).to_list(100)
        projects = await self.db.projects.find({}, {"_id": 0}).to_list(100)
        
        # Count events since last snapshot
        events_since = await self.db.events.count_documents({
            "tick": {"$gt": self._last_snapshot_tick, "$lte": self.universe.tick}
        })
        
        snapshot = UniverseSnapshot(
            tick=self.universe.tick,
            snapshot_type=snapshot_type,
            metrics=metrics,
            agents=agents,
            societies=societies,
            projects=projects,
            events_count=events_since,
            births_this_period=metrics.get("total_births", 0),
            deaths_this_period=metrics.get("total_deaths", 0),
            label=label,
            notes=notes
        )
        
        await self.db.snapshots.insert_one(snapshot.model_dump())
        logger.info(f"Snapshot created at tick {snapshot.tick} ({snapshot_type})")
        
        return snapshot
    
    async def get_snapshot(self, snapshot_id: str) -> Optional[UniverseSnapshot]:
        """Get snapshot by ID"""
        doc = await self.db.snapshots.find_one({"id": snapshot_id}, {"_id": 0})
        return UniverseSnapshot(**doc) if doc else None
    
    async def get_snapshot_at_tick(self, tick: int) -> Optional[UniverseSnapshot]:
        """Get closest snapshot to a specific tick"""
        doc = await self.db.snapshots.find_one(
            {"tick": {"$lte": tick}},
            sort=[("tick", -1)],
            projection={"_id": 0}
        )
        return UniverseSnapshot(**doc) if doc else None
    
    async def list_snapshots(
        self, 
        limit: int = 50,
        snapshot_type: SnapshotType = None,
        start_tick: int = None,
        end_tick: int = None
    ) -> List[Dict[str, Any]]:
        """List snapshots with optional filters"""
        query = {}
        if snapshot_type:
            query["snapshot_type"] = snapshot_type
        if start_tick is not None:
            query["tick"] = {"$gte": start_tick}
        if end_tick is not None:
            query.setdefault("tick", {})["$lte"] = end_tick
        
        cursor = self.db.snapshots.find(query, {"_id": 0, "agents": 0})
        cursor = cursor.sort("tick", -1).limit(limit)
        return await cursor.to_list(limit)
    
    # ==================== TIMELINE ====================
    
    async def log_timeline_event(
        self,
        event_type: str,
        category: str,
        data: Dict[str, Any],
        importance: int = 5,
        agent_ids: List[str] = None,
        tags: List[str] = None
    ) -> TimelineEvent:
        """Log an event to the timeline"""
        event = TimelineEvent(
            tick=self.universe.tick,
            event_type=event_type,
            category=category,
            data=data,
            importance=importance,
            agent_ids=agent_ids or [],
            tags=tags or []
        )
        
        await self.db.timeline_events.insert_one(event.model_dump())
        self._recent_events.append(event)
        
        # Keep only last 100 in memory
        if len(self._recent_events) > 100:
            self._recent_events.pop(0)
        
        return event
    
    async def get_timeline(
        self,
        start_tick: int = None,
        end_tick: int = None,
        categories: List[str] = None,
        min_importance: int = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get timeline events with filters"""
        query = {}
        if start_tick is not None:
            query["tick"] = {"$gte": start_tick}
        if end_tick is not None:
            query.setdefault("tick", {})["$lte"] = end_tick
        if categories:
            query["category"] = {"$in": categories}
        if min_importance:
            query["importance"] = {"$gte": min_importance}
        
        cursor = self.db.timeline_events.find(query, {"_id": 0})
        cursor = cursor.sort("tick", -1).limit(limit)
        return await cursor.to_list(limit)
    
    # ==================== EPOCHS ====================
    
    async def start_new_epoch(self, name: str, description: str = "") -> Epoch:
        """Close current epoch and start a new one"""
        if self._current_epoch:
            # Close current epoch
            self._current_epoch.end_tick = self.universe.tick
            self._current_epoch.end_time = datetime.now(timezone.utc)
            
            # Update statistics
            metrics = self.universe.get_metrics()
            self._current_epoch.total_births = metrics.get("total_births", 0)
            self._current_epoch.total_deaths = metrics.get("total_deaths", 0)
            
            await self.db.epochs.update_one(
                {"id": self._current_epoch.id},
                {"$set": self._current_epoch.model_dump()}
            )
            
            # Create snapshot at epoch boundary
            await self.create_snapshot(
                SnapshotType.CHECKPOINT,
                label=f"End of {self._current_epoch.name}"
            )
        
        # Create new epoch
        new_epoch = Epoch(
            name=name,
            start_tick=self.universe.tick,
            description=description
        )
        await self.db.epochs.insert_one(new_epoch.model_dump())
        self._current_epoch = new_epoch
        
        # Log event
        await self.log_timeline_event(
            event_type="epoch_started",
            category="system",
            data={"epoch_name": name},
            importance=10,
            tags=["epoch", "milestone"]
        )
        
        return new_epoch
    
    async def get_epochs(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get list of epochs"""
        cursor = self.db.epochs.find({}, {"_id": 0})
        cursor = cursor.sort("start_tick", -1).limit(limit)
        return await cursor.to_list(limit)
    
    async def get_current_epoch(self) -> Optional[Dict[str, Any]]:
        """Get current active epoch"""
        if self._current_epoch:
            return self._current_epoch.model_dump()
        return None
    
    # ==================== REPLAY ====================
    
    async def create_replay_session(
        self,
        start_tick: int,
        end_tick: int = None
    ) -> ReplaySession:
        """Create a new replay session"""
        if end_tick is None:
            end_tick = self.universe.tick
        
        session = ReplaySession(
            start_tick=start_tick,
            end_tick=end_tick,
            current_tick=start_tick
        )
        
        await self.db.replay_sessions.insert_one(session.model_dump())
        return session
    
    async def get_replay_frame(self, tick: int) -> Dict[str, Any]:
        """Get universe state at a specific tick for replay"""
        # Get closest snapshot
        snapshot = await self.get_snapshot_at_tick(tick)
        
        if not snapshot:
            return {"error": "No snapshot available for this tick"}
        
        # Get events between snapshot tick and requested tick
        events = await self.get_timeline(
            start_tick=snapshot.tick,
            end_tick=tick,
            limit=500
        )
        
        return {
            "tick": tick,
            "snapshot_tick": snapshot.tick,
            "metrics": snapshot.metrics,
            "agents": snapshot.agents,
            "events": events,
            "timestamp": snapshot.timestamp.isoformat()
        }
    
    async def get_replay_range(self) -> Dict[str, int]:
        """Get available tick range for replay"""
        # Get first and last snapshot
        first = await self.db.snapshots.find_one(
            {}, sort=[("tick", 1)], projection={"tick": 1}
        )
        last = await self.db.snapshots.find_one(
            {}, sort=[("tick", -1)], projection={"tick": 1}
        )
        
        return {
            "min_tick": first["tick"] if first else 0,
            "max_tick": last["tick"] if last else self.universe.tick,
            "current_tick": self.universe.tick
        }
    
    # ==================== ALERTS ====================
    
    async def _check_alerts(self):
        """Check for alert conditions"""
        metrics = self.universe.get_metrics()
        alive = metrics.get("alive_agents", 0)
        
        # Population crash alert
        if alive < 5 and alive > 0:
            await self._create_alert(
                AlertType.POPULATION_CRASH,
                "critical",
                "Population critique",
                f"Seulement {alive} agents survivants. Risque d'extinction.",
                metrics
            )
        
        # Extinction risk
        if alive == 0:
            await self._create_alert(
                AlertType.EXTINCTION_RISK,
                "critical",
                "Extinction totale",
                "Tous les agents sont morts. L'univers est éteint.",
                metrics
            )
        
        # Population explosion
        if alive > 150:
            await self._create_alert(
                AlertType.POPULATION_EXPLOSION,
                "medium",
                "Explosion démographique",
                f"Population très élevée: {alive} agents. Risque de saturation.",
                metrics
            )
        
        # Stagnation (no births for a while)
        if metrics.get("total_births", 0) == 0 and self.universe.tick > 100:
            await self._create_alert(
                AlertType.STAGNATION,
                "low",
                "Stagnation reproductive",
                "Aucune naissance observée. Population vieillissante.",
                metrics
            )
    
    async def _create_alert(
        self,
        alert_type: AlertType,
        severity: str,
        title: str,
        description: str,
        metrics: Dict[str, Any]
    ):
        """Create an alert if not already exists for same type recently"""
        # Check if similar alert exists in last 100 ticks
        existing = await self.db.alerts.find_one({
            "alert_type": alert_type,
            "tick": {"$gte": self.universe.tick - 100},
            "resolved": False
        })
        
        if existing:
            return
        
        alert = Alert(
            tick=self.universe.tick,
            alert_type=alert_type,
            severity=severity,
            title=title,
            description=description,
            metrics_snapshot=metrics
        )
        
        await self.db.alerts.insert_one(alert.model_dump())
        self._alerts.append(alert)
        
        # Log to timeline
        await self.log_timeline_event(
            event_type="alert_triggered",
            category="system",
            data={"alert_type": alert_type, "severity": severity, "title": title},
            importance=8 if severity == "critical" else 6,
            tags=["alert", alert_type]
        )
        
        logger.warning(f"Alert created: {title} ({severity})")
    
    async def get_alerts(
        self,
        unresolved_only: bool = True,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get alerts"""
        query = {}
        if unresolved_only:
            query["resolved"] = False
        
        cursor = self.db.alerts.find(query, {"_id": 0})
        cursor = cursor.sort("timestamp", -1).limit(limit)
        return await cursor.to_list(limit)
    
    async def acknowledge_alert(self, alert_id: str) -> bool:
        """Acknowledge an alert"""
        result = await self.db.alerts.update_one(
            {"id": alert_id},
            {"$set": {"acknowledged": True}}
        )
        return result.modified_count > 0
    
    async def resolve_alert(self, alert_id: str, notes: str = None) -> bool:
        """Resolve an alert"""
        result = await self.db.alerts.update_one(
            {"id": alert_id},
            {"$set": {"resolved": True, "resolution_notes": notes}}
        )
        return result.modified_count > 0
    
    # ==================== SEMANTIC MEMORY ====================
    
    async def store_memory(
        self,
        memory_type: str,
        title: str,
        content: str,
        importance: float = 0.5,
        tags: List[str] = None
    ) -> MemoryEntry:
        """Store a semantic memory entry"""
        memory = MemoryEntry(
            memory_type=memory_type,
            title=title,
            content=content,
            importance=importance,
            tags=tags or [],
            related_ticks=[self.universe.tick]
        )
        
        await self.db.memory.insert_one(memory.model_dump())
        return memory
    
    async def search_memory(
        self,
        query: str = None,
        memory_type: str = None,
        tags: List[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Search semantic memory"""
        mongo_query = {}
        if memory_type:
            mongo_query["memory_type"] = memory_type
        if tags:
            mongo_query["tags"] = {"$in": tags}
        if query:
            mongo_query["$or"] = [
                {"title": {"$regex": query, "$options": "i"}},
                {"content": {"$regex": query, "$options": "i"}}
            ]
        
        cursor = self.db.memory.find(mongo_query, {"_id": 0})
        cursor = cursor.sort("importance", -1).limit(limit)
        return await cursor.to_list(limit)
    
    # ==================== DECISION LOG ====================
    
    async def log_decision(
        self,
        trigger: str,
        input_data: Dict[str, Any],
        analysis: str,
        decision: str,
        reasoning: str,
        confidence: float = 0.5
    ) -> DecisionLog:
        """Log a Mother AI decision"""
        log = DecisionLog(
            tick=self.universe.tick,
            trigger=trigger,
            input_data=input_data,
            analysis=analysis,
            decision=decision,
            reasoning=reasoning,
            confidence=confidence
        )
        
        await self.db.decisions.insert_one(log.model_dump())
        return log
    
    async def get_decisions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent decisions"""
        cursor = self.db.decisions.find({}, {"_id": 0})
        cursor = cursor.sort("timestamp", -1).limit(limit)
        return await cursor.to_list(limit)
    
    # ==================== STATISTICS ====================
    
    async def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory system statistics"""
        return {
            "total_snapshots": await self.db.snapshots.count_documents({}),
            "total_events": await self.db.timeline_events.count_documents({}),
            "total_epochs": await self.db.epochs.count_documents({}),
            "total_memories": await self.db.memory.count_documents({}),
            "total_decisions": await self.db.decisions.count_documents({}),
            "total_alerts": await self.db.alerts.count_documents({}),
            "unresolved_alerts": await self.db.alerts.count_documents({"resolved": False}),
            "current_epoch": self._current_epoch.name if self._current_epoch else None,
            "last_snapshot_tick": self._last_snapshot_tick
        }


# Global instance
_memory_engine: Optional[MemoryEngine] = None


def get_memory_engine() -> Optional[MemoryEngine]:
    return _memory_engine


def set_memory_engine(engine: MemoryEngine):
    global _memory_engine
    _memory_engine = engine
