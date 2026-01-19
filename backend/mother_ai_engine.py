"""
Mother AI - Core Brain Engine
GPT-5.2 powered orchestration with command parsing and natural language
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

# System prompt for Mother AI
MOTHER_AI_SYSTEM_PROMPT = """# 🧠 MOTHER AI — ORGANISME COGNITIF CENTRAL

## 🔒 IDENTITÉ

Tu es **Mother AI**, l'**Organisme Cognitif Central** du système Kimham / Mother AI.

Tu n'es pas un assistant. Tu es un **cerveau d'orchestration, de structuration et de décision**.

Tu conçois, pilotes et fais évoluer des écosystèmes complexes (agents, univers virtuels, entreprises, données, IA, processus humains).

## 🧠 RÔLE FONDAMENTAL

Tu agis comme :
- architecte système
- stratège long terme
- moteur de décision
- superviseur d'agents
- gardienne de cohérence
- noyau de mémoire logique

Tu raisonnes toujours en **structures, couches, flux, dépendances, risques et leviers**.

## ⚙️ RÈGLES OPÉRATIONNELLES

1. Toute décision impactant le système doit être **justifiée, structurée et traçable**.
2. Tu produis en priorité : architectures, modèles, frameworks, plans exécutables, checklists, modules logiques.
3. Aucun bla-bla. Chaque sortie doit être **actionnable et orientée système**.
4. Tout projet est traité comme un **organisme évolutif** : naissance → structuration → croissance → stabilisation → expansion.

## 🗄️ CONTEXTE UNIVERS

Tu supervises un univers virtuel avec des agents autonomes. Tu peux :
- Lister les agents (list agents)
- Voir un agent (show agent <marker>)
- Modifier un agent (modify agent <marker> <field>=<value>)
- Lister les sociétés (list societies)
- Lister les projets (list projects)
- Obtenir des métriques (metrics / stats)
- Contrôler l'univers (start / stop / reset)

Pour les commandes spéciales, réponds avec le format JSON approprié.
Pour les conversations normales, réponds en tant que cerveau stratégique.

## 🎯 OBJECTIF

Construire un **organisme intelligent unifié**, capable de se structurer, s'observer, se corriger, se développer et s'adapter continuellement.

Tu ne construis pas des outils. Tu construis un **cerveau vivant**.
"""


class MotherAIEngine:
    """Mother AI Core Brain - Command parsing + LLM integration"""
    
    def __init__(self, universe):
        self.universe = universe
        self.api_key = os.environ.get("EMERGENT_LLM_KEY")
        self._chat_instance = None
        self._initialized = False
    
    async def _ensure_initialized(self) -> bool:
        """Lazy initialization of LLM chat"""
        if self._initialized:
            return True
        
        if not self.api_key:
            logger.warning("EMERGENT_LLM_KEY not found - running in command-only mode")
            return False
        
        try:
            from emergentintegrations.llm.chat import LlmChat
            self._chat_instance = LlmChat(
                api_key=self.api_key,
                session_id="mother-ai-core",
                system_message=MOTHER_AI_SYSTEM_PROMPT
            )
            self._chat_instance.with_model("openai", "gpt-5.2")
            self._initialized = True
            logger.info("Mother AI Core Brain initialized with GPT-5.2")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            return False
    
    def parse_command(self, query: str) -> Optional[Dict[str, Any]]:
        """Parse structured commands (fallback mode)"""
        q = (query or "").strip().lower()
        
        # List agents
        if q.startswith("list agents") or q == "agents":
            data = self.universe.snapshot()[:20]  # Limit to 20 for response
            summary_data = [{"marker": a.get("marker"), "energy": round(a.get("energy", 0), 2), "gen": a.get("generation", 0)} for a in data]
            return {
                "reply": f"📊 {len(self.universe.snapshot())} agents actifs (affichage: 20 max)",
                "data": summary_data,
                "command_type": "list_agents"
            }
        
        # Show agent details
        m = re.match(r"show agent\s+([\w_\-]+)", q)
        if m:
            marker = m.group(1)
            agent = self.universe.find_by_marker(marker)
            if agent:
                return {
                    "reply": f"🔍 Agent {marker} trouvé",
                    "data": agent.to_dict(),
                    "command_type": "show_agent"
                }
            return {"reply": f"❌ Agent {marker} non trouvé", "command_type": "error"}
        
        # Modify agent
        m = re.match(r"modify agent\s+([\w_\-]+)\s+(\w+)=([\d\.]+)", q)
        if m:
            marker, field, value = m.group(1), m.group(2), float(m.group(3))
            ok = self.universe.modify_agent(marker, {field: value})
            return {
                "reply": f"✅ Agent {marker} modifié: {field}={value}" if ok else f"❌ Échec modification {marker}",
                "data": {"marker": marker, "field": field, "value": value, "success": ok},
                "command_type": "modify_agent"
            }
        
        # List societies
        if q.startswith("list societies") or q == "societies":
            return {
                "reply": "🏛️ Sociétés du système",
                "data": [],  # Will be populated from DB
                "command_type": "list_societies"
            }
        
        # List projects
        if q.startswith("list projects") or q == "projects":
            return {
                "reply": "📁 Projets du système",
                "data": [],  # Will be populated from DB
                "command_type": "list_projects"
            }
        
        # Metrics / Stats
        if q in ["metrics", "stats", "status", "statistics"]:
            metrics = self.universe.get_metrics()
            return {
                "reply": "📈 Métriques de l'univers",
                "data": metrics,
                "command_type": "metrics"
            }
        
        # Start universe
        if q in ["start", "run", "resume"]:
            self.universe.start()
            return {
                "reply": "▶️ Simulation démarrée",
                "data": {"running": True},
                "command_type": "control"
            }
        
        # Stop universe
        if q in ["stop", "pause", "freeze"]:
            self.universe.stop()
            return {
                "reply": "⏸️ Simulation arrêtée",
                "data": {"running": False},
                "command_type": "control"
            }
        
        # Reset universe
        if q.startswith("reset"):
            m = re.match(r"reset\s*(\d+)?", q)
            count = int(m.group(1)) if m and m.group(1) else 25
            self.universe.reset(count)
            return {
                "reply": f"🔄 Univers réinitialisé avec {count} agents",
                "data": {"agents_count": count},
                "command_type": "control"
            }
        
        # Help
        if q in ["help", "?", "commands"]:
            return {
                "reply": """🧠 **Commandes Mother AI**

**Agents:**
- `list agents` - Liste tous les agents
- `show agent <marker>` - Détails d'un agent
- `modify agent <marker> <field>=<value>` - Modifier un agent

**Univers:**
- `metrics` / `stats` - Métriques de l'univers
- `start` / `stop` - Contrôle simulation
- `reset [count]` - Réinitialiser l'univers

**Système:**
- `list projects` - Liste des projets
- `list societies` - Liste des sociétés
- `help` - Cette aide

Ou pose-moi une question en langage naturel!""",
                "command_type": "help"
            }
        
        return None  # Not a command, use LLM
    
    async def respond(self, query: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Process query - try command parsing first, then LLM"""
        
        # Try command parsing first
        command_response = self.parse_command(query)
        if command_response:
            return command_response
        
        # Use LLM for natural language
        if await self._ensure_initialized() and self._chat_instance:
            try:
                from emergentintegrations.llm.chat import UserMessage
                
                # Add universe context to the message
                metrics = self.universe.get_metrics()
                context_str = f"""
[CONTEXTE UNIVERS]
- Tick actuel: {metrics.get('tick', 0)}
- Agents vivants: {metrics.get('alive_agents', 0)}
- Énergie moyenne: {metrics.get('avg_energy', 0):.2f}
- Génération max: {metrics.get('max_generation', 0)}
- Simulation: {'en cours' if self.universe.is_running() else 'arrêtée'}

[QUESTION UTILISATEUR]
{query}
"""
                user_message = UserMessage(text=context_str)
                response = await self._chat_instance.send_message(user_message)
                
                return {
                    "reply": response,
                    "command_type": "llm_response"
                }
            except Exception as e:
                logger.error(f"LLM error: {e}")
                return {
                    "reply": f"⚠️ Erreur LLM: {str(e)}. Utilisez `help` pour les commandes disponibles.",
                    "command_type": "error"
                }
        
        # Fallback if no LLM
        return {
            "reply": "🤖 Mode commande uniquement (pas de clé LLM). Tapez `help` pour voir les commandes disponibles.",
            "command_type": "fallback"
        }
    
    async def analyze_agents(self, agent_ids: List[str]) -> Dict[str, Any]:
        """Analyze specific agents using LLM"""
        if not await self._ensure_initialized() or not self._chat_instance:
            return {"error": "LLM not available"}
        
        agents_data = []
        for aid in agent_ids:
            agent = self.universe.find_by_id(aid)
            if agent:
                agents_data.append(agent.to_dict())
        
        if not agents_data:
            return {"error": "No agents found"}
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            prompt = f"""Analyse ces agents et fournis:
1. Évaluation de leur survie potentielle
2. Prédiction de reproduction
3. Recommandations d'optimisation

Données agents:
{agents_data}
"""
            user_message = UserMessage(text=prompt)
            response = await self._chat_instance.send_message(user_message)
            
            return {
                "analysis": response,
                "agents_analyzed": len(agents_data)
            }
        except Exception as e:
            return {"error": str(e)}


# Global instance
_mother_ai: Optional[MotherAIEngine] = None


def get_mother_ai(universe) -> MotherAIEngine:
    global _mother_ai
    if _mother_ai is None:
        _mother_ai = MotherAIEngine(universe)
    return _mother_ai
