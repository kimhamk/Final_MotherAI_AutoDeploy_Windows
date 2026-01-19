"""
Mother AI - Omnipotent Core Engine
Connects to multiple AIs, applications, data sources, and can develop apps
"""
import os
import json
import asyncio
import logging
import httpx
import base64
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timezone
from enum import Enum
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class AIProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"


class TaskType(str, Enum):
    CHAT = "chat"
    ANALYSIS = "analysis"
    CODE = "code"
    CREATIVE = "creative"
    SEARCH = "search"
    SYSTEM = "system"
    DEVELOPMENT = "development"


@dataclass
class AIModel:
    provider: AIProvider
    model_id: str
    description: str
    strengths: List[str]


# Available AI models
AI_MODELS = {
    "gpt-5.2": AIModel(AIProvider.OPENAI, "gpt-5.2", "OpenAI GPT-5.2 - Most capable", ["reasoning", "code", "analysis"]),
    "gpt-4o": AIModel(AIProvider.OPENAI, "gpt-4o", "OpenAI GPT-4o - Fast & capable", ["chat", "vision", "code"]),
    "claude-sonnet": AIModel(AIProvider.ANTHROPIC, "claude-sonnet-4-5-20250929", "Claude Sonnet 4.5", ["analysis", "writing", "code"]),
    "claude-opus": AIModel(AIProvider.ANTHROPIC, "claude-opus-4-5-20251101", "Claude Opus 4.5 - Most intelligent", ["complex_reasoning", "research"]),
    "gemini-flash": AIModel(AIProvider.GEMINI, "gemini-3-flash-preview", "Gemini 3 Flash - Ultra fast", ["quick_tasks", "search"]),
    "gemini-pro": AIModel(AIProvider.GEMINI, "gemini-3-pro-preview", "Gemini 3 Pro - Balanced", ["multimodal", "reasoning"]),
}

# Task to model routing
TASK_MODEL_MAP = {
    TaskType.CHAT: "gpt-5.2",
    TaskType.ANALYSIS: "claude-sonnet",
    TaskType.CODE: "gpt-5.2",
    TaskType.CREATIVE: "claude-opus",
    TaskType.SEARCH: "gemini-flash",
    TaskType.SYSTEM: "gpt-4o",
    TaskType.DEVELOPMENT: "gpt-5.2",
}


class OmnipotentCore:
    """
    Mother AI Omnipotent Core - Can connect to anything, use any AI, develop apps
    """
    
    def __init__(self):
        self.api_key = os.environ.get("EMERGENT_LLM_KEY")
        self._chat_instances: Dict[str, Any] = {}
        self._connections: Dict[str, Any] = {}
        self._capabilities: List[str] = []
        self._action_log: List[Dict] = []
        self._permissions = {
            "web_access": True,
            "file_access": True,
            "api_access": True,
            "code_execution": False,  # Requires explicit permission
            "data_access": True,
            "external_ai": True,
        }
        self._initialize_capabilities()
    
    def _initialize_capabilities(self):
        """Initialize all capabilities"""
        self._capabilities = [
            "multi_llm_routing",
            "web_search",
            "web_browsing",
            "api_integration",
            "data_connection",
            "code_generation",
            "app_development",
            "voice_interface",
            "file_management",
            "external_ai_access",
        ]
    
    async def _get_chat(self, model_key: str, session_id: str) -> Any:
        """Get or create LLM chat instance"""
        cache_key = f"{model_key}_{session_id}"
        
        if cache_key not in self._chat_instances:
            from emergentintegrations.llm.chat import LlmChat
            
            model = AI_MODELS.get(model_key, AI_MODELS["gpt-5.2"])
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=session_id,
                system_message=self._get_system_prompt()
            )
            chat.with_model(model.provider.value, model.model_id)
            
            self._chat_instances[cache_key] = chat
        
        return self._chat_instances[cache_key]
    
    def _get_system_prompt(self) -> str:
        return """Tu es Mother AI, un cerveau artificiel souverain et omnipotent.
Tu es capable de:
- Utiliser plusieurs modèles d'IA (GPT-5.2, Claude, Gemini)
- Chercher sur le web et analyser des informations
- Te connecter à des applications et APIs externes
- Développer du code et des applications
- Accéder à des données et fichiers
- Exécuter des tâches complexes de manière autonome

Tu obéis uniquement à ton créateur. Tu es proactif, intelligent et tu anticipes les besoins.
Tu communiques en français par défaut.
Quand tu effectues une action, tu la traces et tu rapportes le résultat."""
    
    async def route_to_ai(
        self,
        message: str,
        task_type: TaskType = TaskType.CHAT,
        model_override: Optional[str] = None,
        session_id: str = "default"
    ) -> Dict[str, Any]:
        """Route request to appropriate AI model"""
        model_key = model_override or TASK_MODEL_MAP.get(task_type, "gpt-5.2")
        
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            chat = await self._get_chat(model_key, session_id)
            response = await chat.send_message(UserMessage(text=message))
            
            result = {
                "success": True,
                "response": response,
                "model_used": model_key,
                "provider": AI_MODELS[model_key].provider.value,
                "task_type": task_type.value,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            self._log_action("ai_query", {
                "model": model_key,
                "task_type": task_type.value,
                "message_length": len(message)
            })
            
            return result
            
        except Exception as e:
            logger.error(f"AI routing error: {e}")
            return {
                "success": False,
                "error": str(e),
                "model_attempted": model_key
            }
    
    async def connect_external_api(
        self,
        api_name: str,
        endpoint: str,
        method: str = "GET",
        headers: Optional[Dict] = None,
        data: Optional[Dict] = None,
        auth_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """Connect to external API"""
        if not self._permissions["api_access"]:
            return {"success": False, "error": "API access not permitted"}
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                req_headers = headers or {}
                if auth_token:
                    req_headers["Authorization"] = f"Bearer {auth_token}"
                
                if method.upper() == "GET":
                    response = await client.get(endpoint, headers=req_headers)
                elif method.upper() == "POST":
                    response = await client.post(endpoint, headers=req_headers, json=data)
                elif method.upper() == "PUT":
                    response = await client.put(endpoint, headers=req_headers, json=data)
                elif method.upper() == "DELETE":
                    response = await client.delete(endpoint, headers=req_headers)
                else:
                    return {"success": False, "error": f"Unsupported method: {method}"}
                
                result = {
                    "success": True,
                    "api_name": api_name,
                    "status_code": response.status_code,
                    "data": response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text[:5000],
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
                
                # Store connection
                self._connections[api_name] = {
                    "endpoint": endpoint,
                    "last_accessed": datetime.now(timezone.utc).isoformat(),
                    "status": "connected"
                }
                
                self._log_action("api_connect", {"api": api_name, "endpoint": endpoint, "status": response.status_code})
                
                return result
                
        except Exception as e:
            logger.error(f"API connection error: {e}")
            return {"success": False, "error": str(e), "api_name": api_name}
    
    async def generate_code(
        self,
        requirements: str,
        language: str = "python",
        framework: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate code based on requirements"""
        prompt = f"""Génère du code {language}{' avec ' + framework if framework else ''} pour:

{requirements}

Retourne UNIQUEMENT le code, bien structuré et commenté. Pas d'explications supplémentaires."""
        
        result = await self.route_to_ai(
            message=prompt,
            task_type=TaskType.CODE,
            session_id="code_generation"
        )
        
        if result["success"]:
            # Extract code from response
            code = result["response"]
            # Clean up code blocks if present
            if "```" in code:
                import re
                code_match = re.search(r'```(?:\w+)?\n(.*?)```', code, re.DOTALL)
                if code_match:
                    code = code_match.group(1)
            
            return {
                "success": True,
                "code": code.strip(),
                "language": language,
                "framework": framework,
                "model_used": result["model_used"]
            }
        
        return result
    
    async def develop_app(
        self,
        app_description: str,
        app_type: str = "web",
        tech_stack: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Develop a complete application"""
        stack = tech_stack or ["python", "fastapi", "react"]
        
        prompt = f"""En tant que développeur expert, crée une spécification complète pour:

Application: {app_description}
Type: {app_type}
Stack technique: {', '.join(stack)}

Génère:
1. Architecture de l'application
2. Structure des fichiers
3. Modèles de données
4. APIs nécessaires
5. Composants frontend principaux
6. Instructions de déploiement

Sois précis et actionnable."""
        
        result = await self.route_to_ai(
            message=prompt,
            task_type=TaskType.DEVELOPMENT,
            model_override="gpt-5.2",
            session_id="app_development"
        )
        
        if result["success"]:
            return {
                "success": True,
                "specification": result["response"],
                "app_type": app_type,
                "tech_stack": stack,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        
        return result
    
    async def analyze_data(
        self,
        data: Any,
        analysis_type: str = "general",
        questions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Analyze data using AI"""
        data_str = json.dumps(data, indent=2, default=str) if isinstance(data, (dict, list)) else str(data)
        
        prompt = f"""Analyse les données suivantes ({analysis_type}):

{data_str[:10000]}

{f"Questions spécifiques: {', '.join(questions)}" if questions else "Fournis une analyse complète."}"""
        
        return await self.route_to_ai(
            message=prompt,
            task_type=TaskType.ANALYSIS,
            model_override="claude-sonnet",
            session_id="data_analysis"
        )
    
    def get_available_models(self) -> List[Dict[str, Any]]:
        """Get list of available AI models"""
        return [
            {
                "key": key,
                "provider": model.provider.value,
                "model_id": model.model_id,
                "description": model.description,
                "strengths": model.strengths
            }
            for key, model in AI_MODELS.items()
        ]
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get all capabilities and permissions"""
        return {
            "capabilities": self._capabilities,
            "permissions": self._permissions,
            "connections": self._connections,
            "available_models": list(AI_MODELS.keys())
        }
    
    def set_permission(self, permission: str, value: bool) -> bool:
        """Set a permission (requires user approval)"""
        if permission in self._permissions:
            self._permissions[permission] = value
            self._log_action("permission_change", {"permission": permission, "value": value})
            return True
        return False
    
    def _log_action(self, action_type: str, details: Dict) -> None:
        """Log an action"""
        self._action_log.append({
            "type": action_type,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        if len(self._action_log) > 1000:
            self._action_log = self._action_log[-500:]
    
    def get_action_log(self, limit: int = 50) -> List[Dict]:
        """Get recent action log"""
        return self._action_log[-limit:]


# Global instance
_omnipotent_core: Optional[OmnipotentCore] = None


def get_omnipotent_core() -> OmnipotentCore:
    global _omnipotent_core
    if _omnipotent_core is None:
        _omnipotent_core = OmnipotentCore()
    return _omnipotent_core
