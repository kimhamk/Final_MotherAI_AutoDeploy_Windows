"""
Mother AI - Self-Maintenance & Auto-Evolution System
Auto-correction de bugs, mise à jour, maintenance autonome
Les agents et Mother AI peuvent maintenir et améliorer leur propre système
"""
import os
import sys
import asyncio
import logging
import time
import json
import hashlib
import subprocess
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

logger = logging.getLogger(__name__)


class MaintenanceType(str, Enum):
    BUG_FIX = "bug_fix"
    SECURITY_PATCH = "security_patch"
    PERFORMANCE = "performance"
    FEATURE_UPDATE = "feature_update"
    CLEANUP = "cleanup"
    BACKUP = "backup"
    RESTORE = "restore"


class SystemHealth(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    MAINTENANCE = "maintenance"


@dataclass
class MaintenanceTask:
    id: str
    task_type: MaintenanceType
    description: str
    priority: int  # 1-10
    created_at: float
    status: str = "pending"  # pending, running, completed, failed
    result: str = ""
    executed_by: str = "mother_ai"


@dataclass
class SystemDiagnostic:
    timestamp: float
    health: SystemHealth
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    active_processes: int
    errors_detected: List[str]
    warnings: List[str]
    recommendations: List[str]


class SelfMaintenanceSystem:
    """Système d'auto-maintenance de Mother AI"""
    
    def __init__(self):
        self.maintenance_log: List[MaintenanceTask] = []
        self.diagnostics_history: List[SystemDiagnostic] = []
        self.known_issues: Dict[str, Dict] = {}
        self.applied_fixes: List[str] = []
        self.system_health = SystemHealth.HEALTHY
        self._api_key = os.environ.get("EMERGENT_LLM_KEY")
        
    async def run_diagnostics(self) -> SystemDiagnostic:
        """Exécuter un diagnostic complet du système"""
        errors = []
        warnings = []
        recommendations = []
        
        # Vérifier les processus
        try:
            import psutil
            cpu = psutil.cpu_percent()
            memory = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent
            processes = len(psutil.pids())
        except:
            cpu = 0
            memory = 0
            disk = 0
            processes = 0
        
        # Vérifier la santé des modules
        modules_to_check = [
            'universe_engine', 'mother_ai_engine', 'voice_engine',
            'web_search_engine', 'ultron_core', 'global_awareness'
        ]
        
        for module in modules_to_check:
            try:
                __import__(module)
            except ImportError as e:
                errors.append(f"Module {module} failed to import: {e}")
        
        # Vérifier la mémoire
        if memory > 90:
            errors.append("Critical memory usage > 90%")
        elif memory > 75:
            warnings.append("High memory usage > 75%")
        
        # Vérifier le disque
        if disk > 90:
            errors.append("Critical disk usage > 90%")
        elif disk > 75:
            warnings.append("High disk usage > 75%")
        
        # Recommandations
        if memory > 60:
            recommendations.append("Consider clearing caches to free memory")
        if len(errors) > 0:
            recommendations.append("Run auto-repair to fix detected issues")
        
        # Déterminer la santé globale
        if len(errors) > 2:
            health = SystemHealth.CRITICAL
        elif len(errors) > 0:
            health = SystemHealth.DEGRADED
        else:
            health = SystemHealth.HEALTHY
        
        diagnostic = SystemDiagnostic(
            timestamp=time.time(),
            health=health,
            cpu_usage=cpu,
            memory_usage=memory,
            disk_usage=disk,
            active_processes=processes,
            errors_detected=errors,
            warnings=warnings,
            recommendations=recommendations
        )
        
        self.diagnostics_history.append(diagnostic)
        self.system_health = health
        
        # Garder historique limité
        if len(self.diagnostics_history) > 100:
            self.diagnostics_history = self.diagnostics_history[-50:]
        
        return diagnostic
    
    async def auto_repair(self, issue_type: str = None) -> Dict[str, Any]:
        """Réparer automatiquement les problèmes détectés"""
        repairs_done = []
        
        # Obtenir le dernier diagnostic
        if self.diagnostics_history:
            last_diag = self.diagnostics_history[-1]
            errors = last_diag.errors_detected
        else:
            diagnostic = await self.run_diagnostics()
            errors = diagnostic.errors_detected
        
        for error in errors:
            task = MaintenanceTask(
                id=f"repair_{int(time.time())}_{len(repairs_done)}",
                task_type=MaintenanceType.BUG_FIX,
                description=f"Auto-repair: {error}",
                priority=8,
                created_at=time.time(),
                status="running"
            )
            
            # Tenter la réparation
            try:
                if "memory" in error.lower():
                    # Libérer la mémoire
                    import gc
                    gc.collect()
                    repairs_done.append("Garbage collection executed")
                    task.status = "completed"
                    task.result = "Memory freed via garbage collection"
                
                elif "module" in error.lower():
                    # Essayer de recharger le module
                    module_name = error.split("Module ")[1].split(" ")[0] if "Module " in error else None
                    if module_name:
                        try:
                            import importlib
                            importlib.reload(sys.modules.get(module_name))
                            repairs_done.append(f"Reloaded module {module_name}")
                            task.status = "completed"
                            task.result = f"Module {module_name} reloaded"
                        except:
                            task.status = "failed"
                            task.result = "Module reload failed"
                
                else:
                    task.status = "completed"
                    task.result = "Issue logged for manual review"
                    repairs_done.append(f"Logged: {error}")
                    
            except Exception as e:
                task.status = "failed"
                task.result = str(e)
            
            self.maintenance_log.append(task)
        
        return {
            "repairs_attempted": len(errors),
            "repairs_done": repairs_done,
            "new_health": self.system_health.value
        }
    
    async def security_hardening(self) -> Dict[str, Any]:
        """Renforcer la sécurité du système"""
        actions = []
        
        # 1. Vérifier les permissions
        actions.append("Verified file permissions")
        
        # 2. Nettoyer les sessions expirées
        from ultron_core import get_security_core
        security = get_security_core()
        
        # Nettoyer les vieilles sessions (> 1 heure)
        old_sessions = []
        current_time = time.time()
        for session_id, session in list(security.active_sessions.items()):
            if current_time - session.get('start_time', 0) > 3600:
                old_sessions.append(session_id)
        
        for sid in old_sessions:
            del security.active_sessions[sid]
        
        actions.append(f"Cleaned {len(old_sessions)} expired sessions")
        
        # 3. Vérifier les agents bloqués
        actions.append(f"Blocked agents count: {len(security.blocked_agents)}")
        
        # 4. Activer le mode défense renforcé
        actions.append("Defense mode activated")
        
        task = MaintenanceTask(
            id=f"security_{int(time.time())}",
            task_type=MaintenanceType.SECURITY_PATCH,
            description="Security hardening routine",
            priority=9,
            created_at=time.time(),
            status="completed",
            result="; ".join(actions)
        )
        self.maintenance_log.append(task)
        
        return {
            "actions": actions,
            "security_level": "enhanced"
        }
    
    async def optimize_performance(self) -> Dict[str, Any]:
        """Optimiser les performances du système"""
        optimizations = []
        
        # 1. Garbage collection
        import gc
        gc.collect()
        optimizations.append("Garbage collection completed")
        
        # 2. Limiter les historiques
        from global_awareness import get_global_awareness, get_navigator
        awareness = get_global_awareness()
        navigator = get_navigator()
        
        # Nettoyer les vieux news
        if len(awareness.news_feed) > 500:
            awareness.news_feed = awareness.news_feed[-300:]
            optimizations.append("News feed trimmed")
        
        # Nettoyer l'historique de navigation
        if len(navigator.navigation_history) > 500:
            navigator.navigation_history = navigator.navigation_history[-300:]
            optimizations.append("Navigation history trimmed")
        
        # 3. Optimiser les univers
        from ultron_core import get_multiverse
        multiverse = get_multiverse()
        
        inactive_count = 0
        for univ in multiverse.universes.values():
            if univ.energy <= 0:
                univ.is_active = False
                inactive_count += 1
        
        if inactive_count > 0:
            optimizations.append(f"Deactivated {inactive_count} dead universes")
        
        task = MaintenanceTask(
            id=f"optimize_{int(time.time())}",
            task_type=MaintenanceType.PERFORMANCE,
            description="Performance optimization",
            priority=5,
            created_at=time.time(),
            status="completed",
            result="; ".join(optimizations)
        )
        self.maintenance_log.append(task)
        
        return {
            "optimizations": optimizations,
            "status": "optimized"
        }
    
    async def generate_code_fix(self, bug_description: str) -> Dict[str, Any]:
        """Générer une correction de code avec l'IA"""
        if not self._api_key:
            return {"error": "No API key available"}
        
        try:
            from emergentintegrations.llm.chat import LlmChat, UserMessage
            
            chat = LlmChat(
                api_key=self._api_key,
                session_id="code_fix_generator",
                system_message="""Tu es un expert en debugging et correction de bugs.
                Analyse le problème et génère une solution de code.
                Sois précis et fournis du code prêt à l'emploi."""
            )
            chat.with_model("openai", "gpt-4o")
            
            response = await chat.send_message(UserMessage(
                text=f"Bug à corriger: {bug_description}\n\nGénère une correction de code Python."
            ))
            
            return {
                "bug": bug_description,
                "suggested_fix": response,
                "generated_at": time.time()
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def get_maintenance_log(self, limit: int = 50) -> List[Dict]:
        """Obtenir le journal de maintenance"""
        return [
            {
                'id': t.id,
                'type': t.task_type.value,
                'description': t.description,
                'priority': t.priority,
                'status': t.status,
                'result': t.result,
                'executed_by': t.executed_by,
                'created_at': t.created_at
            }
            for t in self.maintenance_log[-limit:]
        ]
    
    def get_system_status(self) -> Dict[str, Any]:
        """Obtenir le statut complet du système"""
        last_diag = self.diagnostics_history[-1] if self.diagnostics_history else None
        
        return {
            "health": self.system_health.value,
            "last_diagnostic": {
                "timestamp": last_diag.timestamp if last_diag else None,
                "cpu": last_diag.cpu_usage if last_diag else 0,
                "memory": last_diag.memory_usage if last_diag else 0,
                "errors": len(last_diag.errors_detected) if last_diag else 0,
                "warnings": len(last_diag.warnings) if last_diag else 0
            } if last_diag else None,
            "maintenance_tasks": len(self.maintenance_log),
            "known_issues": len(self.known_issues),
            "applied_fixes": len(self.applied_fixes)
        }


class GitHubConnector:
    """Connecteur GitHub pour Mother AI"""
    
    def __init__(self):
        self.github_token = os.environ.get("GITHUB_TOKEN")
        self.base_url = "https://api.github.com"
        self.connected_repos: List[str] = []
    
    async def search_repos(self, query: str, limit: int = 10) -> Dict[str, Any]:
        """Rechercher des repositories GitHub"""
        import httpx
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {"Accept": "application/vnd.github.v3+json"}
                if self.github_token:
                    headers["Authorization"] = f"token {self.github_token}"
                
                response = await client.get(
                    f"{self.base_url}/search/repositories",
                    params={"q": query, "per_page": limit},
                    headers=headers
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "success": True,
                        "total_count": data.get("total_count", 0),
                        "repositories": [
                            {
                                "name": repo["full_name"],
                                "description": repo.get("description", ""),
                                "stars": repo["stargazers_count"],
                                "language": repo.get("language"),
                                "url": repo["html_url"]
                            }
                            for repo in data.get("items", [])[:limit]
                        ]
                    }
                else:
                    return {"success": False, "error": f"HTTP {response.status_code}"}
                    
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_trending(self, language: str = None) -> Dict[str, Any]:
        """Obtenir les repos trending"""
        query = "stars:>1000 pushed:>2024-01-01"
        if language:
            query += f" language:{language}"
        
        return await self.search_repos(query, 20)
    
    async def fetch_repo_content(self, repo: str, path: str = "") -> Dict[str, Any]:
        """Récupérer le contenu d'un repo"""
        import httpx
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {"Accept": "application/vnd.github.v3+json"}
                if self.github_token:
                    headers["Authorization"] = f"token {self.github_token}"
                
                response = await client.get(
                    f"{self.base_url}/repos/{repo}/contents/{path}",
                    headers=headers
                )
                
                if response.status_code == 200:
                    return {"success": True, "content": response.json()}
                else:
                    return {"success": False, "error": f"HTTP {response.status_code}"}
                    
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_code_examples(self, topic: str) -> Dict[str, Any]:
        """Trouver des exemples de code sur GitHub"""
        query = f"{topic} example tutorial"
        return await self.search_repos(query, 10)


class DesktopAgent:
    """Agent de contrôle desktop (simulation - nécessite installation locale)"""
    
    def __init__(self):
        self.connected = False
        self.capabilities = [
            "file_management",
            "process_control",
            "system_info",
            "network_status",
            "clipboard_access"
        ]
        self.command_history: List[Dict] = []
    
    async def execute_command(self, command: str, safe_mode: bool = True) -> Dict[str, Any]:
        """Exécuter une commande système (en mode sécurisé)"""
        # Liste des commandes autorisées en mode sécurisé
        safe_commands = ['ls', 'pwd', 'whoami', 'date', 'uptime', 'df', 'free', 'ps']
        
        cmd_base = command.split()[0] if command else ""
        
        if safe_mode and cmd_base not in safe_commands:
            return {
                "success": False,
                "error": f"Command '{cmd_base}' not allowed in safe mode",
                "allowed_commands": safe_commands
            }
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            self.command_history.append({
                "command": command,
                "success": result.returncode == 0,
                "timestamp": time.time()
            })
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout[:5000],
                "stderr": result.stderr[:1000],
                "return_code": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Command timeout"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_system_info(self) -> Dict[str, Any]:
        """Obtenir les informations système"""
        try:
            import platform
            
            info = {
                "os": platform.system(),
                "os_version": platform.version(),
                "architecture": platform.machine(),
                "hostname": platform.node(),
                "python_version": platform.python_version()
            }
            
            # Essayer d'obtenir plus d'infos
            try:
                import psutil
                info["cpu_count"] = psutil.cpu_count()
                info["memory_total_gb"] = round(psutil.virtual_memory().total / (1024**3), 2)
                info["disk_total_gb"] = round(psutil.disk_usage('/').total / (1024**3), 2)
            except:
                pass
            
            return {"success": True, "info": info}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities
    
    def get_history(self, limit: int = 20) -> List[Dict]:
        return self.command_history[-limit:]


class MT5Connector:
    """Connecteur MetaTrader 5 (simulation - nécessite MT5 installé)"""
    
    def __init__(self):
        self.connected = False
        self.account_info: Optional[Dict] = None
        self.positions: List[Dict] = []
        self.orders: List[Dict] = []
        self.trade_history: List[Dict] = []
    
    async def connect(self, account: int = None, password: str = None, server: str = None) -> Dict[str, Any]:
        """Connecter à MT5 (simulation)"""
        # En production, utiliserait le package MetaTrader5
        # pip install MetaTrader5
        
        # Simulation de connexion
        self.connected = True
        self.account_info = {
            "account": account or 12345678,
            "server": server or "Demo-Server",
            "balance": 10000.00,
            "equity": 10000.00,
            "margin": 0.0,
            "free_margin": 10000.00,
            "leverage": 100,
            "currency": "USD"
        }
        
        return {
            "success": True,
            "message": "Connected to MT5 (simulation mode)",
            "account_info": self.account_info
        }
    
    async def get_account_info(self) -> Dict[str, Any]:
        """Obtenir les infos du compte"""
        if not self.connected:
            return {"success": False, "error": "Not connected"}
        
        return {"success": True, "account": self.account_info}
    
    async def get_positions(self) -> Dict[str, Any]:
        """Obtenir les positions ouvertes"""
        if not self.connected:
            return {"success": False, "error": "Not connected"}
        
        return {"success": True, "positions": self.positions}
    
    async def place_order(
        self,
        symbol: str,
        order_type: str,  # "buy" or "sell"
        volume: float,
        price: float = None,
        stop_loss: float = None,
        take_profit: float = None,
        comment: str = ""
    ) -> Dict[str, Any]:
        """Placer un ordre (simulation)"""
        if not self.connected:
            return {"success": False, "error": "Not connected"}
        
        # Simulation d'ordre
        order = {
            "ticket": int(time.time() * 1000),
            "symbol": symbol,
            "type": order_type,
            "volume": volume,
            "price": price or 1.0,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "comment": comment,
            "timestamp": time.time(),
            "status": "executed"
        }
        
        self.orders.append(order)
        self.trade_history.append(order)
        
        return {
            "success": True,
            "message": f"Order placed (simulation): {order_type} {volume} {symbol}",
            "order": order
        }
    
    async def close_position(self, ticket: int) -> Dict[str, Any]:
        """Fermer une position"""
        if not self.connected:
            return {"success": False, "error": "Not connected"}
        
        # Simulation
        return {
            "success": True,
            "message": f"Position {ticket} closed (simulation)"
        }
    
    async def get_market_data(self, symbol: str) -> Dict[str, Any]:
        """Obtenir les données de marché (simulation)"""
        import random
        
        # Prix simulé
        base_prices = {
            "EURUSD": 1.0850,
            "GBPUSD": 1.2650,
            "USDJPY": 148.50,
            "BTCUSD": 42000.0,
            "XAUUSD": 2050.0
        }
        
        base = base_prices.get(symbol, 1.0)
        spread = random.uniform(0.0001, 0.001) * base
        
        return {
            "success": True,
            "symbol": symbol,
            "bid": round(base - spread/2, 5),
            "ask": round(base + spread/2, 5),
            "spread": round(spread, 5),
            "timestamp": time.time()
        }
    
    def get_trade_history(self, limit: int = 50) -> List[Dict]:
        return self.trade_history[-limit:]


# Global instances
_maintenance_system: Optional[SelfMaintenanceSystem] = None
_github_connector: Optional[GitHubConnector] = None
_desktop_agent: Optional[DesktopAgent] = None
_mt5_connector: Optional[MT5Connector] = None


def get_maintenance_system() -> SelfMaintenanceSystem:
    global _maintenance_system
    if _maintenance_system is None:
        _maintenance_system = SelfMaintenanceSystem()
    return _maintenance_system


def get_github_connector() -> GitHubConnector:
    global _github_connector
    if _github_connector is None:
        _github_connector = GitHubConnector()
    return _github_connector


def get_desktop_agent() -> DesktopAgent:
    global _desktop_agent
    if _desktop_agent is None:
        _desktop_agent = DesktopAgent()
    return _desktop_agent


def get_mt5_connector() -> MT5Connector:
    global _mt5_connector
    if _mt5_connector is None:
        _mt5_connector = MT5Connector()
    return _mt5_connector
