"""
Mother AI - Cinematic Observation Mode
Mode d'observation cinématique pour suivre l'histoire d'une civilisation
comme un documentaire, avec narration par Mother AI et moments clés

Features:
- Narration automatique par Mother AI
- Moments clés mis en évidence (découvertes, guerres, transcendance)
- Timeline interactive
- Focus sur spécimens rares et intéressants
"""

import random
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class MomentType(Enum):
    """Types de moments clés"""
    BIRTH = "birth"                    # Naissance d'une civilisation
    DISCOVERY = "discovery"            # Découverte majeure
    INVENTION = "invention"            # Invention importante
    GOLDEN_AGE = "golden_age"          # Âge d'or
    WAR = "war"                        # Guerre
    PLAGUE = "plague"                  # Épidémie
    REVOLUTION = "revolution"          # Révolution
    GREAT_LEADER = "great_leader"      # Grand leader
    STAGE_ADVANCE = "stage_advance"    # Passage à un nouveau stade
    TRANSCENDENCE = "transcendence"    # Transcendance
    EXTINCTION = "extinction"          # Extinction
    CONTACT = "contact"                # Premier contact avec autre civilisation
    ALLIANCE = "alliance"              # Alliance formée
    CULTURAL_PEAK = "cultural_peak"    # Apogée culturelle


@dataclass
class CinematicMoment:
    """Un moment clé dans l'histoire"""
    moment_id: str
    moment_type: MomentType
    title: str
    description: str
    universe_year: float
    real_timestamp: str
    importance: int  # 1-10
    narration: str
    visual_cue: str
    subjects: List[str] = field(default_factory=list)  # IDs of involved entities
    aftermath: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "moment_id": self.moment_id,
            "type": self.moment_type.value,
            "title": self.title,
            "description": self.description,
            "universe_year": self.universe_year,
            "real_timestamp": self.real_timestamp,
            "importance": self.importance,
            "narration": self.narration,
            "visual_cue": self.visual_cue,
            "subjects": self.subjects,
            "aftermath": self.aftermath
        }


@dataclass
class CinematicProfile:
    """Profil d'observation pour une entité"""
    entity_id: str
    entity_type: str  # civilization, creature, agent
    entity_name: str
    
    # Timeline
    moments: List[CinematicMoment] = field(default_factory=list)
    
    # Current status
    is_alive: bool = True
    current_stage: str = ""
    
    # Stats
    total_moments: int = 0
    peak_moment: Optional[CinematicMoment] = None
    
    # Narration style
    narration_tone: str = "epic"  # epic, dramatic, educational, poetic
    
    def add_moment(self, moment: CinematicMoment):
        self.moments.append(moment)
        self.total_moments += 1
        
        if self.peak_moment is None or moment.importance > self.peak_moment.importance:
            self.peak_moment = moment
    
    def to_dict(self) -> Dict:
        return {
            "entity_id": self.entity_id,
            "entity_type": self.entity_type,
            "entity_name": self.entity_name,
            "is_alive": self.is_alive,
            "current_stage": self.current_stage,
            "total_moments": self.total_moments,
            "peak_moment": self.peak_moment.to_dict() if self.peak_moment else None,
            "moments": [m.to_dict() for m in self.moments[-20:]]  # Last 20 moments
        }


class NarrationGenerator:
    """Générateur de narrations cinématiques"""
    
    def __init__(self):
        self.epic_intros = [
            "Dans les vastes étendues du cosmos simulé...",
            "Alors que les étoiles virtuelles brillaient...",
            "Au cœur de l'univers numérique...",
            "Dans le silence de l'infini...",
            "Tandis que le temps s'écoulait à une vitesse vertigineuse..."
        ]
        
        self.dramatic_transitions = [
            "Mais le destin avait d'autres plans...",
            "Ce qui allait suivre changerait tout...",
            "Personne n'aurait pu prévoir...",
            "L'histoire allait basculer...",
            "Un tournant décisif approchait..."
        ]
        
        self.poetic_endings = [
            "Et ainsi, une nouvelle page s'écrivit...",
            "Les échos de ce moment résonneraient à jamais...",
            "La mémoire de cet instant serait gravée dans l'éternité...",
            "Une trace indélébile dans le tissu de l'existence...",
            "Le cosmos lui-même sembla retenir son souffle..."
        ]
    
    def generate_narration(
        self, 
        moment_type: MomentType,
        entity_name: str,
        details: Dict,
        tone: str = "epic"
    ) -> str:
        """Générer une narration pour un moment"""
        
        narrations = {
            MomentType.BIRTH: [
                f"C'est ainsi que naquit {entity_name}, une nouvelle lueur d'espoir dans l'obscurité cosmique.",
                f"Des premiers atomes de conscience, {entity_name} émergea, prête à conquérir son destin.",
                f"{entity_name} ouvrit les yeux pour la première fois, contemplant l'univers qui l'attendait."
            ],
            MomentType.DISCOVERY: [
                f"Les savants de {entity_name} firent une découverte qui allait changer leur monde à jamais.",
                f"Un éclair de génie traversa {entity_name} : {details.get('discovery', 'une révélation')} fut découvert.",
                f"Ce jour-là, {entity_name} repoussa les frontières du possible en découvrant {details.get('discovery', 'l\\'inconnu')}."
            ],
            MomentType.GOLDEN_AGE: [
                f"L'âge d'or de {entity_name} commença, une ère de prospérité et d'harmonie sans précédent.",
                f"Jamais {entity_name} n'avait connu une telle période de splendeur et de bonheur.",
                f"Les arts florissaient, la science progressait : {entity_name} atteignait son apogée."
            ],
            MomentType.WAR: [
                f"Les tambours de guerre résonnèrent à travers {entity_name}. Le conflit était inévitable.",
                f"Le sang et le feu consumèrent {entity_name} dans un conflit dévastateur.",
                f"La guerre éclata, mettant à l'épreuve la résilience de {entity_name}."
            ],
            MomentType.STAGE_ADVANCE: [
                f"{entity_name} franchit une nouvelle étape de son évolution, entrant dans l'ère {details.get('new_stage', 'nouvelle')}.",
                f"L'évolution ne s'arrête jamais : {entity_name} atteignit le stade {details.get('new_stage', 'suivant')}.",
                f"Un bond civilisationnel : {entity_name} passa au stade {details.get('new_stage', 'supérieur')}."
            ],
            MomentType.TRANSCENDENCE: [
                f"{entity_name} transcenda les limites de la matière, devenant quelque chose de plus grand.",
                f"Au-delà de la chair, au-delà du code, {entity_name} atteignit la transcendance.",
                f"L'impossible devint réalité : {entity_name} s'éleva au-delà de toute compréhension."
            ],
            MomentType.EXTINCTION: [
                f"Ainsi s'acheva l'histoire de {entity_name}, mais son essence persisterait à jamais.",
                f"Les dernières lumières de {entity_name} s'éteignirent, laissant derrière elles un héritage immortel.",
                f"{entity_name} disparut du cosmos, mais sa mémoire vivrait éternellement dans l'essence collective."
            ]
        }
        
        type_narrations = narrations.get(moment_type, [
            f"Un moment crucial se produisit dans l'histoire de {entity_name}."
        ])
        
        base = random.choice(type_narrations)
        
        if tone == "epic":
            intro = random.choice(self.epic_intros)
            return f"{intro} {base}"
        elif tone == "dramatic":
            transition = random.choice(self.dramatic_transitions)
            return f"{base} {transition}"
        elif tone == "poetic":
            ending = random.choice(self.poetic_endings)
            return f"{base} {ending}"
        else:
            return base
    
    def generate_visual_cue(self, moment_type: MomentType) -> str:
        """Générer une indication visuelle pour un moment"""
        cues = {
            MomentType.BIRTH: "🌟 Explosion lumineuse dorée, particules scintillantes",
            MomentType.DISCOVERY: "💡 Halo de lumière cyan, symboles flottants",
            MomentType.INVENTION: "⚡ Arc électrique, engrenages dorés",
            MomentType.GOLDEN_AGE: "✨ Aura dorée rayonnante, particules de félicité",
            MomentType.WAR: "🔥 Flammes rouges, éclairs de combat",
            MomentType.PLAGUE: "💀 Brume verte toxique, désolation",
            MomentType.REVOLUTION: "⚔️ Bannières au vent, foule en mouvement",
            MomentType.GREAT_LEADER: "👑 Lumière descendant du ciel, aura de pouvoir",
            MomentType.STAGE_ADVANCE: "🚀 Ascension verticale, transformation énergétique",
            MomentType.TRANSCENDENCE: "🌌 Explosion de lumière blanche pure",
            MomentType.EXTINCTION: "💫 Fondu vers le noir, particules dispersées",
            MomentType.CONTACT: "🤝 Connexion de deux auras, pont lumineux",
            MomentType.ALLIANCE: "🔗 Fusion harmonieuse de couleurs",
            MomentType.CULTURAL_PEAK: "🎨 Explosion de couleurs artistiques"
        }
        return cues.get(moment_type, "🔮 Effet mystérieux")


class CinematicObservationEngine:
    """
    Moteur d'observation cinématique
    
    Permet de suivre l'histoire d'une civilisation/créature
    comme un documentaire avec narration de Mother AI
    """
    
    def __init__(self):
        self.profiles: Dict[str, CinematicProfile] = {}
        self.narration_generator = NarrationGenerator()
        self.remarkable_entities: List[str] = []  # IDs of notable entities
        self.focus_entity: Optional[str] = None
        
        logger.info("CinematicObservationEngine initialized")
    
    def create_profile(
        self, 
        entity_id: str, 
        entity_type: str, 
        entity_name: str
    ) -> CinematicProfile:
        """Créer un profil cinématique pour une entité"""
        profile = CinematicProfile(
            entity_id=entity_id,
            entity_type=entity_type,
            entity_name=entity_name
        )
        self.profiles[entity_id] = profile
        
        # Add birth moment
        birth_moment = self.create_moment(
            MomentType.BIRTH,
            f"Birth of {entity_name}",
            f"A new {entity_type} enters the universe",
            0,
            {"entity_name": entity_name},
            [entity_id]
        )
        profile.add_moment(birth_moment)
        
        return profile
    
    def create_moment(
        self,
        moment_type: MomentType,
        title: str,
        description: str,
        universe_year: float,
        details: Dict = None,
        subjects: List[str] = None
    ) -> CinematicMoment:
        """Créer un moment cinématique"""
        details = details or {}
        subjects = subjects or []
        
        entity_name = details.get("entity_name", "Unknown")
        
        moment = CinematicMoment(
            moment_id=f"moment_{len(self.profiles)}_{random.randint(1000, 9999)}",
            moment_type=moment_type,
            title=title,
            description=description,
            universe_year=universe_year,
            real_timestamp=datetime.now(timezone.utc).isoformat(),
            importance=self._calculate_importance(moment_type),
            narration=self.narration_generator.generate_narration(
                moment_type, entity_name, details, "epic"
            ),
            visual_cue=self.narration_generator.generate_visual_cue(moment_type),
            subjects=subjects
        )
        
        return moment
    
    def _calculate_importance(self, moment_type: MomentType) -> int:
        """Calculer l'importance d'un moment"""
        importance_map = {
            MomentType.BIRTH: 5,
            MomentType.DISCOVERY: 6,
            MomentType.INVENTION: 6,
            MomentType.GOLDEN_AGE: 7,
            MomentType.WAR: 7,
            MomentType.PLAGUE: 6,
            MomentType.REVOLUTION: 7,
            MomentType.GREAT_LEADER: 8,
            MomentType.STAGE_ADVANCE: 8,
            MomentType.TRANSCENDENCE: 10,
            MomentType.EXTINCTION: 9,
            MomentType.CONTACT: 7,
            MomentType.ALLIANCE: 6,
            MomentType.CULTURAL_PEAK: 7
        }
        return importance_map.get(moment_type, 5)
    
    def record_event(
        self,
        entity_id: str,
        event_type: str,
        event_data: Dict,
        universe_year: float
    ):
        """Enregistrer un événement comme moment cinématique"""
        if entity_id not in self.profiles:
            return None
        
        profile = self.profiles[entity_id]
        
        # Map event type to moment type
        type_mapping = {
            "birth": MomentType.BIRTH,
            "discovery": MomentType.DISCOVERY,
            "invention": MomentType.INVENTION,
            "golden_age": MomentType.GOLDEN_AGE,
            "war": MomentType.WAR,
            "plague": MomentType.PLAGUE,
            "revolution": MomentType.REVOLUTION,
            "great_leader": MomentType.GREAT_LEADER,
            "stage_advancement": MomentType.STAGE_ADVANCE,
            "transcendence": MomentType.TRANSCENDENCE,
            "extinction": MomentType.EXTINCTION,
            "death": MomentType.EXTINCTION
        }
        
        moment_type = type_mapping.get(event_type, MomentType.DISCOVERY)
        
        moment = self.create_moment(
            moment_type=moment_type,
            title=event_data.get("title", f"Event: {event_type}"),
            description=event_data.get("description", ""),
            universe_year=universe_year,
            details={"entity_name": profile.entity_name, **event_data},
            subjects=[entity_id]
        )
        
        profile.add_moment(moment)
        
        # Check if this entity becomes remarkable
        if moment.importance >= 8 and entity_id not in self.remarkable_entities:
            self.remarkable_entities.append(entity_id)
        
        return moment
    
    def set_focus(self, entity_id: str) -> Dict:
        """Définir l'entité à suivre en focus"""
        if entity_id in self.profiles:
            self.focus_entity = entity_id
            return {
                "success": True,
                "focus": entity_id,
                "profile": self.profiles[entity_id].to_dict()
            }
        return {"success": False, "error": "Entity not found"}
    
    def get_documentary_data(self, entity_id: str) -> Dict:
        """Obtenir les données documentaire pour une entité"""
        if entity_id not in self.profiles:
            return {"error": "Entity not found"}
        
        profile = self.profiles[entity_id]
        
        # Get key moments
        key_moments = sorted(
            profile.moments,
            key=lambda m: m.importance,
            reverse=True
        )[:10]
        
        # Generate summary narration
        if profile.moments:
            first_moment = profile.moments[0]
            last_moment = profile.moments[-1]
            
            if profile.is_alive:
                summary = f"L'histoire de {profile.entity_name} continue de s'écrire. " \
                          f"Depuis sa naissance, {len(profile.moments)} moments clés ont façonné son destin."
            else:
                summary = f"L'épopée de {profile.entity_name} s'est achevée après {len(profile.moments)} moments mémorables. " \
                          f"Son héritage perdure dans l'essence collective."
        else:
            summary = f"L'histoire de {profile.entity_name} est sur le point de commencer..."
        
        return {
            "entity_id": entity_id,
            "entity_name": profile.entity_name,
            "entity_type": profile.entity_type,
            "is_alive": profile.is_alive,
            "current_stage": profile.current_stage,
            "summary_narration": summary,
            "total_moments": profile.total_moments,
            "key_moments": [m.to_dict() for m in key_moments],
            "timeline": [m.to_dict() for m in profile.moments],
            "peak_moment": profile.peak_moment.to_dict() if profile.peak_moment else None
        }
    
    def get_remarkable_entities(self) -> List[Dict]:
        """Obtenir les entités remarquables"""
        remarkable = []
        for entity_id in self.remarkable_entities:
            if entity_id in self.profiles:
                profile = self.profiles[entity_id]
                remarkable.append({
                    "entity_id": entity_id,
                    "entity_name": profile.entity_name,
                    "entity_type": profile.entity_type,
                    "total_moments": profile.total_moments,
                    "peak_importance": profile.peak_moment.importance if profile.peak_moment else 0,
                    "is_alive": profile.is_alive
                })
        
        return sorted(remarkable, key=lambda x: x["peak_importance"], reverse=True)
    
    def generate_episode_script(self, entity_id: str, episode_length: int = 5) -> Dict:
        """Générer un script d'épisode documentaire"""
        if entity_id not in self.profiles:
            return {"error": "Entity not found"}
        
        profile = self.profiles[entity_id]
        moments = profile.moments[-episode_length:] if len(profile.moments) > episode_length else profile.moments
        
        script = {
            "title": f"The Saga of {profile.entity_name}",
            "episode": len(profile.moments) // episode_length + 1,
            "intro": random.choice(self.narration_generator.epic_intros),
            "scenes": []
        }
        
        for i, moment in enumerate(moments):
            scene = {
                "scene_number": i + 1,
                "moment": moment.to_dict(),
                "narration": moment.narration,
                "visual_cue": moment.visual_cue,
                "transition": random.choice(self.narration_generator.dramatic_transitions) if i < len(moments) - 1 else ""
            }
            script["scenes"].append(scene)
        
        script["outro"] = random.choice(self.narration_generator.poetic_endings)
        
        return script


# Singleton
_cinematic_engine: Optional[CinematicObservationEngine] = None

def get_cinematic_engine() -> CinematicObservationEngine:
    global _cinematic_engine
    if _cinematic_engine is None:
        _cinematic_engine = CinematicObservationEngine()
    return _cinematic_engine
