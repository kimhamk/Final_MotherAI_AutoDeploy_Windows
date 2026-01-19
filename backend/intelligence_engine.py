"""
Mother AI - Intelligence Engine
Advanced analysis, pattern detection, predictions using GPT-5.2
"""
import os
import re
import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class IntelligenceEngine:
    """Advanced AI analysis and prediction capabilities"""
    
    def __init__(self, universe, memory_engine):
        self.universe = universe
        self.memory = memory_engine
        self.api_key = os.environ.get("EMERGENT_LLM_KEY")
        self._chat_instance = None
        self._initialized = False
        
        # Analysis configuration
        self.analysis_prompts = {
            "population": """Analyse cette population d'agents IA:
- Population: {alive_agents} vivants, {dead_agents} morts
- Énergie moyenne: {avg_energy:.2f}
- Génération max: {max_generation}
- Traits moyens: Agressivité {avg_aggressiveness:.1%}, Coopération {avg_cooperativeness:.1%}, Intelligence {avg_intelligence:.1%}

Fournis:
1. Évaluation de la santé de la population
2. Tendances évolutives observées
3. Risques identifiés
4. Prédictions pour les 100 prochains ticks""",

            "agent": """Analyse cet agent:
- Marker: {marker}
- Génération: {generation}
- Énergie: {energy:.2f}
- Traits: Agressivité {aggressiveness:.1%}, Coopération {cooperativeness:.1%}, Intelligence {intelligence:.1%}
- Position: ({x:.2f}, {y:.2f}, {z:.2f})

Fournis:
1. Profil comportemental
2. Chances de survie
3. Potentiel reproductif
4. Recommandations d'optimisation""",

            "pattern": """Analyse ces patterns dans l'univers:
- Tick actuel: {tick}
- Historique population: {population_history}
- Événements récents: {recent_events}

Identifie:
1. Patterns comportementaux
2. Cycles évolutifs
3. Anomalies
4. Points d'inflexion""",

            "epoch_summary": """Résume cette époque de l'univers:
- Nom: {epoch_name}
- Durée: {duration} ticks ({start_tick} → {end_tick})
- Naissances: {births}, Morts: {deaths}
- Traits dominants: {dominant_traits}

Génère:
1. Résumé narratif de l'époque
2. Événements marquants
3. Leçons apprises
4. Comparaison avec époques précédentes"""
        }
    
    async def _ensure_initialized(self) -> bool:
        """Lazy initialization of LLM"""
        if self._initialized:
            return True
        
        if not self.api_key:
            logger.warning("EMERGENT_LLM_KEY not found")
            return False
        
        try:
            from emergentintegrations.llm.chat import LlmChat
            self._chat_instance = LlmChat(
                api_key=self.api_key,
                session_id="mother-ai-intelligence",
                system_message="""Tu es le module d'Intelligence de Mother AI, un organisme cognitif central.

Tu analyses des données d'un univers virtuel peuplé d'agents autonomes.
Chaque agent a:
- Position 3D (x, y, z)
- Énergie (survie)
- Traits: agressivité, coopérativité, intelligence
- Génération (lignée)

Tu dois:
- Analyser les patterns
- Prédire les évolutions
- Détecter les anomalies
- Recommander des actions

Réponds de manière structurée, concise et actionnable."""
            )
            self._chat_instance.with_model("openai", "gpt-5.2")
            self._initialized = True
            logger.info("Intelligence Engine initialized")
            return True
        except Exception as e:
            logger.error(f"Intelligence Engine init failed: {e}")
            return False
    
    async def analyze_population(self) -> Dict[str, Any]:
        """Analyze current population state"""
        if not await self._ensure_initialized():
            return {"error": "LLM not available"}
        
        metrics = self.universe.get_metrics()
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            prompt = self.analysis_prompts["population"].format(**metrics)
            response = await self._chat_instance.send_message(UserMessage(text=prompt))
            
            # Store in memory
            if self.memory:
                await self.memory.store_memory(
                    memory_type="observation",
                    title=f"Population Analysis (Tick {self.universe.tick})",
                    content=response,
                    importance=0.7,
                    tags=["analysis", "population"]
                )
            
            return {
                "analysis": response,
                "metrics": metrics,
                "tick": self.universe.tick,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"Population analysis error: {e}")
            return {"error": str(e)}
    
    async def analyze_agent(self, agent_id: str) -> Dict[str, Any]:
        """Analyze a specific agent"""
        if not await self._ensure_initialized():
            return {"error": "LLM not available"}
        
        agent = self.universe.find_by_marker(agent_id)
        if not agent:
            return {"error": "Agent not found"}
        
        agent_data = agent.to_dict()
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            prompt = self.analysis_prompts["agent"].format(**agent_data)
            response = await self._chat_instance.send_message(UserMessage(text=prompt))
            
            return {
                "analysis": response,
                "agent": agent_data,
                "tick": self.universe.tick
            }
        except Exception as e:
            logger.error(f"Agent analysis error: {e}")
            return {"error": str(e)}
    
    async def detect_patterns(self) -> Dict[str, Any]:
        """Detect behavioral patterns in the universe"""
        if not await self._ensure_initialized():
            return {"error": "LLM not available"}
        
        # Get recent timeline events
        recent_events = []
        if self.memory:
            recent_events = await self.memory.get_timeline(
                start_tick=max(0, self.universe.tick - 100),
                limit=50
            )
        
        # Get population history from snapshots
        population_history = []
        if self.memory:
            snapshots = await self.memory.list_snapshots(limit=20)
            population_history = [
                {"tick": s["tick"], "alive": s["metrics"].get("alive_agents", 0)}
                for s in snapshots
            ]
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            prompt = self.analysis_prompts["pattern"].format(
                tick=self.universe.tick,
                population_history=population_history[:10],
                recent_events=[{"type": e.get("event_type"), "tick": e.get("tick")} for e in recent_events[:15]]
            )
            response = await self._chat_instance.send_message(UserMessage(text=prompt))
            
            # Store pattern in memory
            if self.memory:
                await self.memory.store_memory(
                    memory_type="pattern",
                    title=f"Pattern Detection (Tick {self.universe.tick})",
                    content=response,
                    importance=0.8,
                    tags=["pattern", "analysis"]
                )
            
            return {
                "patterns": response,
                "tick": self.universe.tick,
                "events_analyzed": len(recent_events),
                "snapshots_analyzed": len(population_history)
            }
        except Exception as e:
            logger.error(f"Pattern detection error: {e}")
            return {"error": str(e)}
    
    async def predict_future(self, ticks_ahead: int = 100) -> Dict[str, Any]:
        """Predict future state of the universe"""
        if not await self._ensure_initialized():
            return {"error": "LLM not available"}
        
        metrics = self.universe.get_metrics()
        agents = self.universe.snapshot()[:30]
        
        # Calculate trend indicators
        avg_energy = metrics.get("avg_energy", 0)
        avg_coop = metrics.get("avg_cooperativeness", 0.5)
        alive = metrics.get("alive_agents", 0)
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            prompt = f"""Prédis l'état de l'univers dans {ticks_ahead} ticks.

État actuel (Tick {self.universe.tick}):
- Population: {alive} agents
- Énergie moyenne: {avg_energy:.2f}
- Coopération moyenne: {avg_coop:.1%}
- Naissances totales: {metrics.get('total_births', 0)}
- Morts totales: {metrics.get('total_deaths', 0)}

Génère:
1. Prédiction de population
2. Prédiction des traits dominants
3. Risques anticipés
4. Scénarios possibles (optimiste, neutre, pessimiste)
5. Recommandations d'intervention"""

            response = await self._chat_instance.send_message(UserMessage(text=prompt))
            
            # Store prediction
            if self.memory:
                await self.memory.store_memory(
                    memory_type="prediction",
                    title=f"Prediction +{ticks_ahead} ticks (from Tick {self.universe.tick})",
                    content=response,
                    importance=0.6,
                    tags=["prediction", "future"]
                )
            
            return {
                "prediction": response,
                "current_tick": self.universe.tick,
                "target_tick": self.universe.tick + ticks_ahead,
                "current_metrics": metrics
            }
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return {"error": str(e)}
    
    async def summarize_epoch(self, epoch_data: Dict[str, Any]) -> str:
        """Generate AI summary of an epoch"""
        if not await self._ensure_initialized():
            return "LLM not available"
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            prompt = self.analysis_prompts["epoch_summary"].format(
                epoch_name=epoch_data.get("name", "Unknown"),
                duration=(epoch_data.get("end_tick", 0) - epoch_data.get("start_tick", 0)),
                start_tick=epoch_data.get("start_tick", 0),
                end_tick=epoch_data.get("end_tick", 0),
                births=epoch_data.get("total_births", 0),
                deaths=epoch_data.get("total_deaths", 0),
                dominant_traits=epoch_data.get("dominant_traits", {})
            )
            
            response = await self._chat_instance.send_message(UserMessage(text=prompt))
            return response
        except Exception as e:
            logger.error(f"Epoch summary error: {e}")
            return f"Error: {str(e)}"
    
    async def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive status report"""
        if not await self._ensure_initialized():
            return {"error": "LLM not available"}
        
        metrics = self.universe.get_metrics()
        
        # Get alerts
        alerts = []
        if self.memory:
            alerts = await self.memory.get_alerts(unresolved_only=True, limit=5)
        
        # Get recent decisions
        decisions = []
        if self.memory:
            decisions = await self.memory.get_decisions(limit=5)
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            prompt = f"""Génère un rapport de situation complet.

ÉTAT ACTUEL (Tick {self.universe.tick}):
- Population: {metrics.get('alive_agents', 0)} vivants / {metrics.get('dead_agents', 0)} morts
- Énergie moyenne: {metrics.get('avg_energy', 0):.2f}
- Génération max: {metrics.get('max_generation', 0)}
- Simulation: {'Active' if metrics.get('is_running') else 'Arrêtée'}

ALERTES ACTIVES: {len(alerts)}
{[a.get('title') for a in alerts]}

DERNIÈRES DÉCISIONS: {len(decisions)}

Génère un rapport structuré avec:
1. RÉSUMÉ EXÉCUTIF (3 lignes max)
2. ÉTAT DE SANTÉ (note /10)
3. POINTS D'ATTENTION
4. RECOMMANDATIONS PRIORITAIRES
5. PROCHAINES ACTIONS SUGGÉRÉES"""

            response = await self._chat_instance.send_message(UserMessage(text=prompt))
            
            return {
                "report": response,
                "tick": self.universe.tick,
                "metrics": metrics,
                "alerts_count": len(alerts),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"Report generation error: {e}")
            return {"error": str(e)}
    
    async def answer_question(self, question: str, context: Dict[str, Any] = None) -> str:
        """Answer a question about the universe using intelligence"""
        if not await self._ensure_initialized():
            return "Intelligence system not available"
        
        metrics = self.universe.get_metrics()
        
        # Get relevant memories
        memories = []
        if self.memory:
            memories = await self.memory.search_memory(query=question, limit=5)
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            context_str = f"""
CONTEXTE UNIVERS (Tick {self.universe.tick}):
- Population: {metrics.get('alive_agents', 0)} agents
- Énergie moyenne: {metrics.get('avg_energy', 0):.2f}
- Génération max: {metrics.get('max_generation', 0)}
- Coopération moyenne: {metrics.get('avg_cooperativeness', 0.5):.1%}

MÉMOIRES PERTINENTES:
{[m.get('title') for m in memories[:3]]}

QUESTION: {question}

Réponds en utilisant ton intelligence et les données disponibles."""

            response = await self._chat_instance.send_message(UserMessage(text=context_str))
            return response
        except Exception as e:
            logger.error(f"Question answering error: {e}")
            return f"Error: {str(e)}"


# Global instance
_intelligence_engine: Optional[IntelligenceEngine] = None


def get_intelligence_engine() -> Optional[IntelligenceEngine]:
    return _intelligence_engine


def set_intelligence_engine(engine: IntelligenceEngine):
    global _intelligence_engine
    _intelligence_engine = engine
