"""
Mother AI - Business Blueprints System
Système trinitaire: Sales (l'âme), Service (le cœur), Marketing (la voix)

Intégré à Mother AI pour une gestion d'entreprise complète
"""

from datetime import datetime, timezone
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class BlueprintType(Enum):
    SALES = "sales"
    SERVICE = "service"
    MARKETING = "marketing"


@dataclass
class SalesBlueprint:
    """
    SALES BLUEPRINT - L'ÂME DE L'ENTREPRISE
    "Transformer les problèmes clients (clous) en solutions complètes (tartes)"
    """
    
    # THE NARRATIVE
    narrative: Dict[str, Any] = field(default_factory=lambda: {
        "elements": {
            "origin": "Pourquoi j'ai créé ceci",
            "pivot": "Le moment où j'ai compris",
            "proof": "Témoignage clé",
            "vision": "Où nous allons"
        },
        "specifications": {},
        "core_offer": {
            "before": "État du client (douleur)",
            "after": "État désiré (résultat)",
            "bridge": "Notre offre comme seul chemin"
        },
        "value_proposition": "Pour [client], nous fournissons [solution] qui [bénéfice] contrairement à [alternative], grâce à [mécanisme]",
        "brand_values": {
            "response_time": "27 minutes max",
            "satisfaction": "97% ou remboursé",
            "transparency": "Accès total au backlog",
            "evolution": "Roadmap publique"
        }
    })
    
    # THE TECH STACK
    tech_stack: Dict[str, Any] = field(default_factory=lambda: {
        "communication": {
            "primary": "Notion",
            "secondary": "Slack",
            "tertiary": "Email",
            "quaternary": "Appels"
        },
        "global_guarantees": [
            "Réponse en <24h",
            "Bug patché en <72h",
            "Feedback génère un ticket",
            "Succès client = cas d'étude"
        ]
    })
    
    # MERCH PLAN
    merch_plan: Dict[str, str] = field(default_factory=lambda: {
        "gratuit": "Lead magnet",
        "entree": "Premier achat",
        "premium": "Clients VIP",
        "legacy": "Ambassadeurs"
    })
    
    # METRICS
    metrics: Dict[str, float] = field(default_factory=lambda: {
        "conversion_rate": 0.0,
        "target_conversion": 35.0,
        "customer_lifetime_value": 0.0,
        "sales_cycle_days": 30
    })
    
    def to_dict(self) -> Dict:
        return {
            "type": "sales",
            "title": "SALES BLUEPRINT - L'ÂME",
            "narrative": self.narrative,
            "tech_stack": self.tech_stack,
            "merch_plan": self.merch_plan,
            "metrics": self.metrics
        }


@dataclass
class ServiceBlueprint:
    """
    SERVICE BLUEPRINT - LE CŒUR DE L'ENTREPRISE
    "Operational excellence and client delight"
    """
    
    # THE NARRATIVE
    narrative: Dict[str, Any] = field(default_factory=lambda: {
        "problem": "Livrer outcome, win won, clarity, zero friction",
        "success_video": {
            "promotion": True,
            "patient": True,
            "solution_oriented": True,
            "format": "< 2 minutes, sous-titré"
        },
        "key_phrase": "Clean data is a preferable business",
        "goal": "Turn every customer into a Case Study within 90 days"
    })
    
    # THE FRAMEWORK
    framework: Dict[str, Any] = field(default_factory=lambda: {
        "welcome": {
            "timing": "< 1h après achat",
            "content": "Liste claire des options de paiement",
            "contact": "Équipe assignée",
            "calendar": "Livraison précise"
        },
        "first_win": {
            "timing": "Semaine 1",
            "focus": "80% des ressources",
            "document": True,
            "celebrate": True
        },
        "checkpoints": {
            "day_30": "Ça marche ? (feedback technique)",
            "day_60": "Ça rapporte ? (ROI initial)",
            "day_90": "Ça scale ? (expansion)"
        },
        "protocol": "L.A.T. - Listen, Apologize, Solve, Thank",
        "renewal": {
            "day_minus_45": "Évaluation satisfaction",
            "day_minus_30": "Proposition renouvellement",
            "day_minus_15": "Négociation",
            "day_minus_7": "Signature",
            "day_0": "Transition"
        }
    })
    
    # ASSET LIBRARY
    assets: Dict[str, Any] = field(default_factory=lambda: {
        "email_sequences": {
            "welcome": "Chaleureux + professionnel",
            "payment": "Détails techniques",
            "shipping": "Suivi temps réel"
        },
        "data_privacy": "Never share outside encrypted",
        "security": {
            "2fa": True,
            "session_limit": True,
            "ip_whitelist": True,
            "connection_alerts": True
        }
    })
    
    # METRICS
    metrics: Dict[str, float] = field(default_factory=lambda: {
        "customer_satisfaction": 0.0,
        "target_satisfaction": 95.0,
        "case_studies_rate": 0.0,
        "renewal_rate": 0.0,
        "target_renewal": 90.0
    })
    
    def to_dict(self) -> Dict:
        return {
            "type": "service",
            "title": "SERVICE BLUEPRINT - LE CŒUR",
            "narrative": self.narrative,
            "framework": self.framework,
            "assets": self.assets,
            "metrics": self.metrics
        }


@dataclass
class MarketingBlueprint:
    """
    MARKETING BLUEPRINT - LA VOIX DE L'ENTREPRISE
    "Build trust + reach using repeatable creator-led content"
    """
    
    # NORTH STAR
    north_star: Dict[str, str] = field(default_factory=lambda: {
        "objective": "Build trust + reach",
        "method": "Repeatable creator-led content",
        "audience": "Local / niche communities",
        "signal": "Consistent output → engagement → iteration"
    })
    
    # IDEA GENERATION
    pillars: List[Dict[str, str]] = field(default_factory=lambda: [
        {"name": "Education", "description": "Voici comment faire X", "value": "immediate"},
        {"name": "Proof", "description": "Regardez ce que nous avons accompli", "value": "credibility"},
        {"name": "Lifestyle", "description": "Derrière le rideau", "value": "authenticity"},
        {"name": "Utility", "description": "Télécharge ce template", "value": "actionable"}
    ])
    
    formats: List[Dict[str, str]] = field(default_factory=lambda: [
        {"name": "Talking Head", "use_for": "Education", "style": "Authentic"},
        {"name": "POV Overlay", "use_for": "Tutorials", "style": "Dynamic"},
        {"name": "Before/After", "use_for": "Proof", "style": "Impact"},
        {"name": "Text-First Visual", "use_for": "Engagement", "style": "Readable"}
    ])
    
    hooks: List[str] = field(default_factory=lambda: [
        "Most people think...",
        "If you live in...",
        "This is why...",
        "I didn't expect..."
    ])
    
    # VISUAL RULES
    visual_rules: Dict[str, str] = field(default_factory=lambda: {
        "contrast": "Texte lisible, couleurs pop",
        "text": "Large center text, 48px min",
        "colors": "3-4 couleurs max",
        "editing": "Subtle zoom, simple fade, no heavy effects"
    })
    
    # DISTRIBUTION
    channels: Dict[str, List[str]] = field(default_factory=lambda: {
        "video": ["TikTok", "Instagram Reels", "YouTube Shorts"],
        "photo": ["Instagram Feed", "Pinterest", "LinkedIn"],
        "engagement": ["Twitter/X", "LinkedIn", "Newsletter"]
    })
    
    # METRICS
    metrics: Dict[str, float] = field(default_factory=lambda: {
        "content_per_week": 0,
        "target_content": 5,
        "engagement_rate": 0.0,
        "target_engagement": 8.0,
        "leads_per_month": 0,
        "target_leads": 50,
        "hold_rate": 0.0
    })
    
    def to_dict(self) -> Dict:
        return {
            "type": "marketing",
            "title": "MARKETING BLUEPRINT - LA VOIX",
            "north_star": self.north_star,
            "pillars": self.pillars,
            "formats": self.formats,
            "hooks": self.hooks,
            "visual_rules": self.visual_rules,
            "channels": self.channels,
            "metrics": self.metrics
        }


@dataclass
class ContentCalendarItem:
    """Un item du calendrier de contenu"""
    id: str
    title: str
    pillar: str
    format: str
    hook: str
    channel: str
    scheduled_date: str
    status: str = "planned"  # planned, created, published, analyzed
    performance: Dict[str, float] = field(default_factory=dict)


class BusinessBlueprintsSystem:
    """
    Système de gestion des Blueprints Business
    
    Intègre:
    - Sales Blueprint (l'âme)
    - Service Blueprint (le cœur)
    - Marketing Blueprint (la voix)
    
    Avec suivi des métriques et automatisations
    """
    
    def __init__(self):
        self.sales = SalesBlueprint()
        self.service = ServiceBlueprint()
        self.marketing = MarketingBlueprint()
        self.content_calendar: List[ContentCalendarItem] = []
        self.clients: List[Dict] = []
        self.alerts: List[Dict] = []
        
        logger.info("BusinessBlueprintsSystem initialized")
    
    def get_full_system(self) -> Dict[str, Any]:
        """Obtenir le système complet des blueprints"""
        return {
            "metadata": {
                "version": "2.0",
                "type": "Système Nerveux d'Entreprise",
                "philosophy": "Tout voir en même temps"
            },
            "blueprints": {
                "sales": self.sales.to_dict(),
                "service": self.service.to_dict(),
                "marketing": self.marketing.to_dict()
            },
            "content_calendar": [item.__dict__ for item in self.content_calendar],
            "active_clients": len(self.clients),
            "pending_alerts": len([a for a in self.alerts if a.get("status") == "pending"])
        }
    
    def update_metrics(self, blueprint_type: str, metrics: Dict[str, float]) -> Dict:
        """Mettre à jour les métriques d'un blueprint"""
        if blueprint_type == "sales":
            self.sales.metrics.update(metrics)
            return {"success": True, "updated": "sales", "metrics": self.sales.metrics}
        elif blueprint_type == "service":
            self.service.metrics.update(metrics)
            return {"success": True, "updated": "service", "metrics": self.service.metrics}
        elif blueprint_type == "marketing":
            self.marketing.metrics.update(metrics)
            return {"success": True, "updated": "marketing", "metrics": self.marketing.metrics}
        else:
            return {"success": False, "error": "Invalid blueprint type"}
    
    def add_client(self, client_data: Dict) -> Dict:
        """Ajouter un nouveau client"""
        client = {
            "id": f"client_{len(self.clients)}",
            "data": client_data,
            "onboarded_at": datetime.now(timezone.utc).isoformat(),
            "stage": "welcome",
            "checkpoints": {
                "day_30": None,
                "day_60": None,
                "day_90": None
            },
            "satisfaction_scores": [],
            "case_study_status": "pending"
        }
        self.clients.append(client)
        
        # Créer une alerte pour le premier check-in
        self.create_alert(
            "client_checkpoint",
            f"30-day check-in for {client_data.get('name', 'New client')}",
            30
        )
        
        return {"success": True, "client": client}
    
    def create_alert(self, alert_type: str, message: str, days_from_now: int) -> Dict:
        """Créer une alerte"""
        alert = {
            "id": f"alert_{len(self.alerts)}",
            "type": alert_type,
            "message": message,
            "trigger_date": datetime.now(timezone.utc).isoformat(),  # Simplified
            "status": "pending"
        }
        self.alerts.append(alert)
        return alert
    
    def generate_content_ideas(self, count: int = 5) -> List[Dict]:
        """Générer des idées de contenu basées sur les blueprints"""
        import random
        
        ideas = []
        for i in range(count):
            pillar = random.choice(self.marketing.pillars)
            format_ = random.choice(self.marketing.formats)
            hook = random.choice(self.marketing.hooks)
            channel = random.choice(
                self.marketing.channels["video"] + 
                self.marketing.channels["photo"]
            )
            
            idea = {
                "id": f"idea_{i}",
                "pillar": pillar["name"],
                "format": format_["name"],
                "hook": hook,
                "channel": channel,
                "suggested_title": f"{hook} [{pillar['name']}]",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            ideas.append(idea)
        
        return ideas
    
    def add_to_calendar(
        self, 
        title: str, 
        pillar: str, 
        format_: str,
        hook: str,
        channel: str,
        scheduled_date: str
    ) -> ContentCalendarItem:
        """Ajouter un item au calendrier de contenu"""
        item = ContentCalendarItem(
            id=f"content_{len(self.content_calendar)}",
            title=title,
            pillar=pillar,
            format=format_,
            hook=hook,
            channel=channel,
            scheduled_date=scheduled_date
        )
        self.content_calendar.append(item)
        return item
    
    def get_jarvis_commands(self) -> List[Dict[str, str]]:
        """Commandes vocales disponibles pour ce système"""
        return [
            {"command": "Montre-moi le Sales Blueprint", "action": "display_sales"},
            {"command": "Quel est notre taux de conversion ?", "action": "get_conversion_rate"},
            {"command": "Génère un rapport de satisfaction", "action": "generate_satisfaction_report"},
            {"command": "Crée du contenu pour cette semaine", "action": "generate_content_ideas"},
            {"command": "Qui approche des 90 jours ?", "action": "check_90_day_clients"},
            {"command": "Optimise la séquence d'onboarding", "action": "optimize_onboarding"},
            {"command": "Analyse les performances marketing", "action": "analyze_marketing"},
            {"command": "Trouve des incohérences", "action": "find_inconsistencies"}
        ]
    
    def execute_jarvis_command(self, command: str) -> Dict[str, Any]:
        """Exécuter une commande Jarvis"""
        command_lower = command.lower()
        
        if "sales" in command_lower or "vente" in command_lower:
            return {"action": "display_sales", "data": self.sales.to_dict()}
        
        if "conversion" in command_lower:
            return {
                "action": "get_conversion_rate",
                "current": self.sales.metrics["conversion_rate"],
                "target": self.sales.metrics["target_conversion"]
            }
        
        if "satisfaction" in command_lower:
            return {
                "action": "satisfaction_report",
                "current": self.service.metrics["customer_satisfaction"],
                "target": self.service.metrics["target_satisfaction"],
                "clients_count": len(self.clients)
            }
        
        if "contenu" in command_lower or "content" in command_lower:
            return {
                "action": "content_ideas",
                "ideas": self.generate_content_ideas(5)
            }
        
        if "90" in command_lower:
            # Find clients approaching 90 days
            approaching = []  # Simplified
            return {
                "action": "90_day_clients",
                "clients": approaching
            }
        
        if "marketing" in command_lower:
            return {
                "action": "marketing_analysis",
                "metrics": self.marketing.metrics,
                "calendar_items": len(self.content_calendar)
            }
        
        return {"action": "unknown", "message": "Commande non reconnue"}


# Singleton
_business_blueprints: Optional[BusinessBlueprintsSystem] = None

def get_business_blueprints() -> BusinessBlueprintsSystem:
    global _business_blueprints
    if _business_blueprints is None:
        _business_blueprints = BusinessBlueprintsSystem()
    return _business_blueprints
