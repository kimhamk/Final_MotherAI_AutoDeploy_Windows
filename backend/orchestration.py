"""
Mother AI - Multi-AI Orchestration System
Manages GPT-5.2 (Core), Gemini 3 Flash (Worker), Claude Sonnet 4.5 (Auditor)
"""
import os
import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
from enum import Enum
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class AIRole(str, Enum):
    CORE = "core"  # GPT-5.2 - Main reasoning
    WORKER = "worker"  # Gemini 3 Flash - Fast tasks
    AUDITOR = "auditor"  # Claude Sonnet 4.5 - Verification


class TaskType(str, Enum):
    ANALYSIS = "analysis"  # Deep analysis - CORE
    SUMMARY = "summary"  # Quick summaries - WORKER
    CLASSIFICATION = "classification"  # Categorization - WORKER
    PREDICTION = "prediction"  # Future prediction - CORE
    EXTRACTION = "extraction"  # Data extraction - WORKER
    VERIFICATION = "verification"  # Audit/verify - AUDITOR
    DECISION = "decision"  # Strategic decision - CORE
    REPORT = "report"  # Full report - CORE
    QUICK_ANSWER = "quick_answer"  # Fast response - WORKER


# Task routing rules
TASK_ROUTING = {
    TaskType.ANALYSIS: AIRole.CORE,
    TaskType.SUMMARY: AIRole.WORKER,
    TaskType.CLASSIFICATION: AIRole.WORKER,
    TaskType.PREDICTION: AIRole.CORE,
    TaskType.EXTRACTION: AIRole.WORKER,
    TaskType.VERIFICATION: AIRole.AUDITOR,
    TaskType.DECISION: AIRole.CORE,
    TaskType.REPORT: AIRole.CORE,
    TaskType.QUICK_ANSWER: AIRole.WORKER,
}


class AIAgent:
    """Individual AI agent with specific role"""
    
    def __init__(self, role: AIRole, provider: str, model: str, system_prompt: str):
        self.role = role
        self.provider = provider
        self.model = model
        self.system_prompt = system_prompt
        self.api_key = os.environ.get("EMERGENT_LLM_KEY")
        self._chat = None
        self._initialized = False
        self._request_count = 0
        self._total_tokens = 0
    
    async def initialize(self) -> bool:
        if self._initialized:
            return True
        
        if not self.api_key:
            logger.warning(f"{self.role} agent: No API key")
            return False
        
        try:
            from emergentintegrations.llm.chat import LlmChat
            self._chat = LlmChat(
                api_key=self.api_key,
                session_id=f"mother-ai-{self.role}",
                system_message=self.system_prompt
            )
            self._chat.with_model(self.provider, self.model)
            self._initialized = True
            logger.info(f"{self.role} agent initialized ({self.provider}/{self.model})")
            return True
        except Exception as e:
            logger.error(f"{self.role} agent init failed: {e}")
            return False
    
    async def process(self, prompt: str) -> Dict[str, Any]:
        if not await self.initialize():
            return {"error": f"{self.role} agent not available", "role": self.role}
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            start = datetime.now(timezone.utc)
            response = await self._chat.send_message(UserMessage(text=prompt))
            duration = (datetime.now(timezone.utc) - start).total_seconds()
            
            self._request_count += 1
            
            return {
                "response": response,
                "role": self.role,
                "model": f"{self.provider}/{self.model}",
                "duration_seconds": duration,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"{self.role} agent error: {e}")
            return {"error": str(e), "role": self.role}
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            "role": self.role,
            "provider": self.provider,
            "model": self.model,
            "initialized": self._initialized,
            "request_count": self._request_count
        }


class LLMRouter:
    """Routes tasks to appropriate AI agents"""
    
    def __init__(self):
        self.agents: Dict[AIRole, AIAgent] = {}
        self._task_history: List[Dict] = []
        self._setup_agents()
    
    def _setup_agents(self):
        # Core Brain - GPT-5.2
        self.agents[AIRole.CORE] = AIAgent(
            role=AIRole.CORE,
            provider="openai",
            model="gpt-5.2",
            system_prompt="""Tu es le CORE BRAIN de Mother AI, l'organisme cognitif central.

Tu es responsable de:
- Analyse stratégique approfondie
- Prise de décisions complexes
- Prédictions et planification
- Rapports complets
- Raisonnement sur les systèmes

Tu supervises un univers virtuel d'agents autonomes avec des traits génétiques.
Réponds de manière structurée, concise et actionnable."""
        )
        
        # Worker - Gemini 3 Flash
        self.agents[AIRole.WORKER] = AIAgent(
            role=AIRole.WORKER,
            provider="gemini",
            model="gemini-3-flash-preview",
            system_prompt="""Tu es le WORKER AI de Mother AI.

Tu es optimisé pour:
- Résumés rapides
- Classification de données
- Extraction d'informations
- Réponses courtes et précises
- Traitement de logs

Sois concis, efficace, va droit au but."""
        )
        
        # Auditor - Claude Sonnet 4.5 (optional)
        self.agents[AIRole.AUDITOR] = AIAgent(
            role=AIRole.AUDITOR,
            provider="anthropic",
            model="claude-sonnet-4-5-20250929",
            system_prompt="""Tu es l'AUDITOR AI de Mother AI.

Tu es responsable de:
- Vérification des analyses
- Détection d'incohérences
- Audit des décisions
- Validation des prédictions

Sois critique, rigoureux, identifie les failles."""
        )
    
    def get_agent_for_task(self, task_type: TaskType) -> AIRole:
        """Determine which agent should handle a task"""
        return TASK_ROUTING.get(task_type, AIRole.CORE)
    
    async def route_task(
        self, 
        task_type: TaskType, 
        prompt: str,
        force_agent: AIRole = None
    ) -> Dict[str, Any]:
        """Route a task to the appropriate agent"""
        target_role = force_agent or self.get_agent_for_task(task_type)
        agent = self.agents.get(target_role)
        
        if not agent:
            # Fallback to Core
            agent = self.agents[AIRole.CORE]
            target_role = AIRole.CORE
        
        result = await agent.process(prompt)
        
        # Log task
        task_log = {
            "task_type": task_type,
            "target_role": target_role,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "success": "error" not in result
        }
        self._task_history.append(task_log)
        if len(self._task_history) > 100:
            self._task_history.pop(0)
        
        return result
    
    async def parallel_process(
        self, 
        tasks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Process multiple tasks in parallel"""
        coroutines = []
        for task in tasks:
            coro = self.route_task(
                task.get("type", TaskType.QUICK_ANSWER),
                task.get("prompt", ""),
                task.get("force_agent")
            )
            coroutines.append(coro)
        
        return await asyncio.gather(*coroutines)
    
    async def get_consensus(
        self, 
        prompt: str, 
        require_auditor: bool = False
    ) -> Dict[str, Any]:
        """Get responses from multiple agents and synthesize"""
        agents_to_query = [AIRole.CORE, AIRole.WORKER]
        if require_auditor:
            agents_to_query.append(AIRole.AUDITOR)
        
        results = await asyncio.gather(*[
            self.agents[role].process(prompt) 
            for role in agents_to_query
            if role in self.agents
        ])
        
        return {
            "responses": results,
            "agents_queried": len(results),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            "agents": {
                role.value: agent.get_stats() 
                for role, agent in self.agents.items()
            },
            "task_history_count": len(self._task_history),
            "recent_tasks": self._task_history[-10:]
        }


class AutoPilot:
    """Automatic monitoring and reporting system"""
    
    def __init__(self, router: LLMRouter, universe, memory_engine):
        self.router = router
        self.universe = universe
        self.memory = memory_engine
        self._running = False
        self._task = None
        self._report_interval = 300  # 5 minutes
        self._last_report_tick = 0
        self._auto_reports: List[Dict] = []
    
    async def start(self):
        self._running = True
        self._task = asyncio.create_task(self._autopilot_loop())
        logger.info("AutoPilot started")
    
    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("AutoPilot stopped")
    
    async def _autopilot_loop(self):
        """Background loop for automatic monitoring"""
        while self._running:
            try:
                # Generate periodic report every 500 ticks
                current_tick = self.universe.tick
                if current_tick - self._last_report_tick >= 500:
                    await self._generate_auto_report()
                    self._last_report_tick = current_tick
                
                # Quick health check every loop
                await self._quick_health_check()
                
            except Exception as e:
                logger.error(f"AutoPilot error: {e}")
            
            await asyncio.sleep(60)  # Check every minute
    
    async def _generate_auto_report(self):
        """Generate automatic epoch report"""
        metrics = self.universe.get_metrics()
        
        prompt = f"""Génère un rapport automatique bref pour l'état actuel:
- Tick: {metrics.get('tick', 0)}
- Agents: {metrics.get('alive_agents', 0)}
- Énergie moy: {metrics.get('avg_energy', 0):.2f}
- Gen max: {metrics.get('max_generation', 0)}

Format: 3 lignes max, points clés uniquement."""

        result = await self.router.route_task(TaskType.SUMMARY, prompt)
        
        report = {
            "tick": self.universe.tick,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "summary": result.get("response", ""),
            "metrics": metrics,
            "generated_by": result.get("role", "unknown")
        }
        
        self._auto_reports.append(report)
        if len(self._auto_reports) > 50:
            self._auto_reports.pop(0)
        
        # Store in memory
        if self.memory:
            await self.memory.store_memory(
                memory_type="observation",
                title=f"Auto-Report T{self.universe.tick}",
                content=result.get("response", ""),
                importance=0.5,
                tags=["auto-report", "periodic"]
            )
        
        logger.info(f"Auto-report generated at tick {self.universe.tick}")
        return report
    
    async def _quick_health_check(self):
        """Quick health assessment using Worker AI"""
        metrics = self.universe.get_metrics()
        alive = metrics.get("alive_agents", 0)
        
        # Simple checks that don't need AI
        if alive == 0:
            return {"status": "critical", "message": "Extinction"}
        if alive < 5:
            return {"status": "warning", "message": "Population critique"}
        
        return {"status": "ok", "alive": alive}
    
    async def compare_epochs(self, epoch1_id: str, epoch2_id: str) -> Dict[str, Any]:
        """Compare two epochs using Core AI"""
        if not self.memory:
            return {"error": "Memory not available"}
        
        epochs = await self.memory.get_epochs(50)
        e1 = next((e for e in epochs if e.get("id") == epoch1_id), None)
        e2 = next((e for e in epochs if e.get("id") == epoch2_id), None)
        
        if not e1 or not e2:
            return {"error": "Epoch not found"}
        
        prompt = f"""Compare ces deux époques:

ÉPOQUE 1: {e1.get('name')}
- Durée: {e1.get('end_tick', 0) - e1.get('start_tick', 0)} ticks
- Naissances: {e1.get('total_births', 0)}
- Morts: {e1.get('total_deaths', 0)}

ÉPOQUE 2: {e2.get('name')}
- Durée: {e2.get('end_tick', 0) - e2.get('start_tick', 0)} ticks
- Naissances: {e2.get('total_births', 0)}
- Morts: {e2.get('total_deaths', 0)}

Fournis:
1. Différences clés
2. Évolution observée
3. Leçons pour le futur"""

        result = await self.router.route_task(TaskType.ANALYSIS, prompt)
        return {
            "comparison": result.get("response", ""),
            "epoch1": e1.get("name"),
            "epoch2": e2.get("name")
        }
    
    def get_auto_reports(self, limit: int = 20) -> List[Dict]:
        return self._auto_reports[-limit:]


class GovernancePanel:
    """Advanced governance and experimentation system"""
    
    def __init__(self, universe, router: LLMRouter, memory_engine):
        self.universe = universe
        self.router = router
        self.memory = memory_engine
        self._scenarios: List[Dict] = []
        self._interventions: List[Dict] = []
    
    async def inject_event(
        self, 
        event_type: str, 
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Inject a global event into the universe"""
        result = {"event_type": event_type, "tick": self.universe.tick, "success": False}
        
        if event_type == "energy_boost":
            # Boost all agents energy
            boost = params.get("amount", 0.5)
            for agent in self.universe.agents:
                if agent.is_alive:
                    agent.energy = min(5.0, agent.energy + boost)
            result["success"] = True
            result["message"] = f"Energy boosted by {boost} for all agents"
        
        elif event_type == "energy_drain":
            # Drain energy
            drain = params.get("amount", 0.3)
            for agent in self.universe.agents:
                if agent.is_alive:
                    agent.energy = max(0.1, agent.energy - drain)
            result["success"] = True
            result["message"] = f"Energy drained by {drain}"
        
        elif event_type == "mutation_wave":
            # Random mutation of traits
            import random
            for agent in self.universe.agents:
                if agent.is_alive and random.random() < 0.3:
                    agent.aggressiveness = max(0, min(1, agent.aggressiveness + random.uniform(-0.2, 0.2)))
                    agent.cooperativeness = max(0, min(1, agent.cooperativeness + random.uniform(-0.2, 0.2)))
            result["success"] = True
            result["message"] = "Mutation wave applied"
        
        elif event_type == "spawn_agents":
            # Spawn new agents
            count = params.get("count", 5)
            for _ in range(count):
                self.universe.add_agent()
            result["success"] = True
            result["message"] = f"Spawned {count} new agents"
        
        elif event_type == "cull_weak":
            # Remove agents with low energy
            threshold = params.get("threshold", 0.5)
            culled = 0
            for agent in self.universe.agents:
                if agent.is_alive and agent.energy < threshold:
                    agent.is_alive = False
                    culled += 1
            result["success"] = True
            result["message"] = f"Culled {culled} weak agents"
        
        # Log intervention
        intervention = {
            **result,
            "params": params,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        self._interventions.append(intervention)
        
        # Log to memory
        if self.memory and result["success"]:
            await self.memory.log_timeline_event(
                event_type=f"intervention_{event_type}",
                category="governance",
                data=params,
                importance=8,
                tags=["intervention", event_type]
            )
        
        return result
    
    async def create_scenario(
        self, 
        name: str, 
        description: str,
        events: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Create an experimentation scenario"""
        scenario = {
            "id": f"scenario_{len(self._scenarios) + 1}",
            "name": name,
            "description": description,
            "events": events,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "executed": False,
            "results": None
        }
        self._scenarios.append(scenario)
        return scenario
    
    async def execute_scenario(self, scenario_id: str) -> Dict[str, Any]:
        """Execute a predefined scenario"""
        scenario = next((s for s in self._scenarios if s["id"] == scenario_id), None)
        if not scenario:
            return {"error": "Scenario not found"}
        
        # Take initial snapshot
        initial_metrics = self.universe.get_metrics()
        
        # Execute events
        results = []
        for event in scenario.get("events", []):
            result = await self.inject_event(
                event.get("type", ""),
                event.get("params", {})
            )
            results.append(result)
            await asyncio.sleep(0.1)
        
        # Take final snapshot
        final_metrics = self.universe.get_metrics()
        
        scenario["executed"] = True
        scenario["results"] = {
            "initial_metrics": initial_metrics,
            "final_metrics": final_metrics,
            "event_results": results,
            "executed_at": datetime.now(timezone.utc).isoformat()
        }
        
        return scenario
    
    def get_scenarios(self) -> List[Dict]:
        return self._scenarios
    
    def get_interventions(self, limit: int = 50) -> List[Dict]:
        return self._interventions[-limit:]
    
    async def get_ai_recommendation(self, context: str) -> Dict[str, Any]:
        """Get AI recommendation for governance action"""
        metrics = self.universe.get_metrics()
        
        prompt = f"""En tant que conseiller de gouvernance, analyse cette situation:

ÉTAT ACTUEL:
- Agents: {metrics.get('alive_agents', 0)}
- Énergie moy: {metrics.get('avg_energy', 0):.2f}
- Gen max: {metrics.get('max_generation', 0)}
- Coop moy: {metrics.get('avg_cooperativeness', 0.5):.1%}

CONTEXTE: {context}

INTERVENTIONS DISPONIBLES:
1. energy_boost - Augmenter l'énergie
2. energy_drain - Réduire l'énergie
3. mutation_wave - Déclencher des mutations
4. spawn_agents - Créer des agents
5. cull_weak - Éliminer les faibles

Recommande UNE action avec justification."""

        result = await self.router.route_task(TaskType.DECISION, prompt)
        return {
            "recommendation": result.get("response", ""),
            "model": result.get("model", ""),
            "context": context
        }


# Global instances
_router: Optional[LLMRouter] = None
_autopilot: Optional[AutoPilot] = None
_governance: Optional[GovernancePanel] = None


def get_router() -> LLMRouter:
    global _router
    if _router is None:
        _router = LLMRouter()
    return _router


def get_autopilot() -> Optional[AutoPilot]:
    return _autopilot


def get_governance() -> Optional[GovernancePanel]:
    return _governance


def setup_orchestration(universe, memory_engine) -> tuple:
    global _router, _autopilot, _governance
    _router = LLMRouter()
    _autopilot = AutoPilot(_router, universe, memory_engine)
    _governance = GovernancePanel(universe, _router, memory_engine)
    return _router, _autopilot, _governance
