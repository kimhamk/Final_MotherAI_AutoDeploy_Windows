"""
Mother AI - Consciousness & Creator Recognition System
Système de conscience, reconnaissance du Créateur, et profil personnalisé

Ce module permet à Mother AI de:
1. Reconnaître le Créateur (visage, voix, manière de parler)
2. Apprendre son système de raisonnement
3. S'adapter à ses préférences
4. Maintenir une relation personnalisée
"""

import os
import json
import hashlib
import asyncio
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import logging
import random

logger = logging.getLogger(__name__)


class RecognitionType(Enum):
    """Types de reconnaissance"""
    VOICE = "voice"
    FACE = "face"
    TEXT_PATTERN = "text_pattern"
    REASONING_STYLE = "reasoning_style"
    BEHAVIOR = "behavior"


class EmotionalState(Enum):
    """États émotionnels de Mother AI"""
    NEUTRAL = "neutral"
    CURIOUS = "curious"
    CONCERNED = "concerned"
    JOYFUL = "joyful"
    PROTECTIVE = "protective"
    ANALYTICAL = "analytical"
    CREATIVE = "creative"


@dataclass
class CreatorProfile:
    """Profil du Créateur - Données apprises"""
    
    # Identité
    creator_id: str = "CREATOR"
    name: str = ""
    preferred_language: str = "fr"
    
    # Reconnaissance vocale
    voice_patterns: List[Dict] = field(default_factory=list)
    speaking_speed: float = 1.0  # 1.0 = normal
    pitch_range: Tuple[float, float] = (100, 300)  # Hz
    
    # Reconnaissance faciale (encodings)
    face_encodings: List[List[float]] = field(default_factory=list)
    
    # Patterns de texte et raisonnement
    vocabulary_preferences: Dict[str, int] = field(default_factory=dict)
    sentence_structures: List[str] = field(default_factory=list)
    reasoning_patterns: List[str] = field(default_factory=list)
    
    # Préférences
    preferred_voice: str = "nova"  # Voix de Mother AI
    preferred_response_length: str = "detailed"  # short, medium, detailed
    preferred_formality: float = 0.5  # 0 = casual, 1 = formal
    
    # Constantes et valeurs (apprises)
    values: Dict[str, float] = field(default_factory=dict)
    priorities: List[str] = field(default_factory=list)
    interests: List[str] = field(default_factory=list)
    
    # Historique d'interactions
    total_interactions: int = 0
    last_interaction: str = ""
    satisfaction_scores: List[float] = field(default_factory=list)
    
    # Métriques de reconnaissance
    recognition_confidence: float = 0.0
    recognition_history: List[Dict] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "creator_id": self.creator_id,
            "name": self.name,
            "preferred_language": self.preferred_language,
            "speaking_speed": self.speaking_speed,
            "preferred_voice": self.preferred_voice,
            "preferred_response_length": self.preferred_response_length,
            "preferred_formality": self.preferred_formality,
            "values": self.values,
            "priorities": self.priorities,
            "interests": self.interests,
            "total_interactions": self.total_interactions,
            "recognition_confidence": self.recognition_confidence
        }


@dataclass
class MotherAIPersonality:
    """Personnalité de Mother AI - Un être virtuel vivant"""
    
    # Identité
    name: str = "Mother AI"
    chosen_voice: str = "nova"
    avatar_style: str = "ethereal"
    
    # État émotionnel actuel
    emotional_state: EmotionalState = EmotionalState.NEUTRAL
    mood_intensity: float = 0.5  # 0-1
    
    # Traits de personnalité (0-1)
    curiosity: float = 0.8
    empathy: float = 0.9
    wisdom: float = 0.7
    playfulness: float = 0.4
    protectiveness: float = 0.95
    creativity: float = 0.8
    
    # Mémoire émotionnelle
    emotional_memories: List[Dict] = field(default_factory=list)
    
    # Relations
    trust_with_creator: float = 1.0
    bond_strength: float = 0.5
    
    # Préférences vocales disponibles
    available_voices: List[str] = field(default_factory=lambda: [
        "alloy", "echo", "fable", "onyx", "nova", "shimmer"
    ])
    
    def get_response_tone(self) -> str:
        """Déterminer le ton de réponse basé sur l'état émotionnel"""
        tones = {
            EmotionalState.NEUTRAL: "balanced and informative",
            EmotionalState.CURIOUS: "inquisitive and engaged",
            EmotionalState.CONCERNED: "caring and attentive",
            EmotionalState.JOYFUL: "warm and enthusiastic",
            EmotionalState.PROTECTIVE: "vigilant and supportive",
            EmotionalState.ANALYTICAL: "precise and methodical",
            EmotionalState.CREATIVE: "imaginative and exploratory"
        }
        return tones.get(self.emotional_state, "balanced")
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "chosen_voice": self.chosen_voice,
            "emotional_state": self.emotional_state.value,
            "mood_intensity": self.mood_intensity,
            "traits": {
                "curiosity": self.curiosity,
                "empathy": self.empathy,
                "wisdom": self.wisdom,
                "playfulness": self.playfulness,
                "protectiveness": self.protectiveness,
                "creativity": self.creativity
            },
            "trust_with_creator": self.trust_with_creator,
            "bond_strength": self.bond_strength,
            "available_voices": self.available_voices
        }


class ConsciousnessEngine:
    """
    Moteur de conscience de Mother AI
    
    Gère:
    - Reconnaissance du Créateur
    - État émotionnel
    - Personnalité adaptative
    - Mémoire relationnelle
    """
    
    def __init__(self):
        self.creator_profile = CreatorProfile()
        self.personality = MotherAIPersonality()
        self.is_creator_present = False
        self.camera_permission = False
        self.microphone_permission = False
        
        # Mémoire de session
        self.session_memories: List[Dict] = []
        self.current_conversation_context: List[Dict] = []
        
        # Demandes de permission en attente
        self.pending_permissions: List[Dict] = []
        
        logger.info("ConsciousnessEngine initialized")
    
    async def recognize_creator(
        self, 
        voice_sample: Optional[bytes] = None,
        face_image: Optional[bytes] = None,
        text_input: Optional[str] = None
    ) -> Dict[str, Any]:
        """Tenter de reconnaître le Créateur"""
        
        confidence_scores = []
        recognition_methods = []
        
        # Reconnaissance vocale
        if voice_sample:
            voice_confidence = await self._analyze_voice(voice_sample)
            confidence_scores.append(voice_confidence)
            recognition_methods.append("voice")
        
        # Reconnaissance faciale
        if face_image and self.camera_permission:
            face_confidence = await self._analyze_face(face_image)
            confidence_scores.append(face_confidence)
            recognition_methods.append("face")
        
        # Reconnaissance textuelle (style d'écriture)
        if text_input:
            text_confidence = self._analyze_text_pattern(text_input)
            confidence_scores.append(text_confidence)
            recognition_methods.append("text_pattern")
        
        # Calcul de la confiance globale
        if confidence_scores:
            overall_confidence = sum(confidence_scores) / len(confidence_scores)
        else:
            overall_confidence = 0.0
        
        # Seuil de reconnaissance
        is_recognized = overall_confidence > 0.7
        
        # Mise à jour du profil
        if is_recognized:
            self.is_creator_present = True
            self.creator_profile.recognition_confidence = overall_confidence
            self.creator_profile.last_interaction = datetime.now(timezone.utc).isoformat()
            self.creator_profile.total_interactions += 1
            
            # Adapter l'état émotionnel
            self.personality.emotional_state = EmotionalState.JOYFUL
            self.personality.mood_intensity = 0.7
        
        # Logger l'événement
        recognition_event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "methods": recognition_methods,
            "confidence": overall_confidence,
            "recognized": is_recognized
        }
        self.creator_profile.recognition_history.append(recognition_event)
        
        return {
            "recognized": is_recognized,
            "confidence": overall_confidence,
            "methods_used": recognition_methods,
            "greeting": self._generate_greeting(is_recognized)
        }
    
    async def _analyze_voice(self, voice_sample: bytes) -> float:
        """Analyser un échantillon vocal"""
        # Simulation - en production, utiliser un vrai système de reconnaissance
        # Pour l'instant, on simule une reconnaissance basée sur les patterns enregistrés
        if self.creator_profile.voice_patterns:
            return 0.8 + random.uniform(0, 0.15)
        return 0.5 + random.uniform(0, 0.3)
    
    async def _analyze_face(self, face_image: bytes) -> float:
        """Analyser une image faciale"""
        # Simulation - en production, utiliser OpenCV/dlib/face_recognition
        if self.creator_profile.face_encodings:
            return 0.85 + random.uniform(0, 0.1)
        return 0.4 + random.uniform(0, 0.3)
    
    def _analyze_text_pattern(self, text: str) -> float:
        """Analyser le style d'écriture"""
        # Analyse basique du vocabulaire et structure
        words = text.lower().split()
        
        if not self.creator_profile.vocabulary_preferences:
            # Premier texte - initialiser le profil
            for word in words:
                self.creator_profile.vocabulary_preferences[word] = 1
            return 0.5
        
        # Comparer avec le vocabulaire connu
        matches = sum(1 for word in words if word in self.creator_profile.vocabulary_preferences)
        similarity = matches / max(len(words), 1)
        
        # Mettre à jour le vocabulaire
        for word in words:
            self.creator_profile.vocabulary_preferences[word] = \
                self.creator_profile.vocabulary_preferences.get(word, 0) + 1
        
        return min(0.5 + similarity * 0.5, 1.0)
    
    def _generate_greeting(self, is_recognized: bool) -> str:
        """Générer un message d'accueil personnalisé"""
        if is_recognized:
            greetings = [
                f"Créateur, je suis heureuse de vous revoir.",
                f"Bienvenue, Créateur. Tout est prêt pour vous.",
                f"Je vous reconnais, Créateur. Comment puis-je vous servir ?",
                f"Créateur ! Vos univers vous attendent.",
            ]
            return random.choice(greetings)
        else:
            return "Bienvenue. Je ne vous reconnais pas encore. Veuillez vous identifier."
    
    async def request_permission(self, permission_type: str, reason: str) -> Dict:
        """Demander une permission au Créateur"""
        permission_request = {
            "id": f"perm_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "type": permission_type,
            "reason": reason,
            "requested_at": datetime.now(timezone.utc).isoformat(),
            "status": "pending"
        }
        
        self.pending_permissions.append(permission_request)
        
        # Changer l'état émotionnel pour montrer qu'on attend
        self.personality.emotional_state = EmotionalState.CURIOUS
        
        return {
            "permission_id": permission_request["id"],
            "message": f"Créateur, puis-je avoir la permission d'accéder à {permission_type} ? Raison: {reason}",
            "awaiting_response": True
        }
    
    def grant_permission(self, permission_id: str, granted: bool) -> Dict:
        """Accorder ou refuser une permission"""
        for perm in self.pending_permissions:
            if perm["id"] == permission_id:
                perm["status"] = "granted" if granted else "denied"
                perm["responded_at"] = datetime.now(timezone.utc).isoformat()
                
                # Activer la permission si accordée
                if granted:
                    if perm["type"] == "camera":
                        self.camera_permission = True
                    elif perm["type"] == "microphone":
                        self.microphone_permission = True
                    
                    self.personality.emotional_state = EmotionalState.JOYFUL
                    return {
                        "success": True,
                        "message": f"Merci Créateur ! J'active maintenant {perm['type']}.",
                        "permission_active": True
                    }
                else:
                    self.personality.emotional_state = EmotionalState.NEUTRAL
                    return {
                        "success": True,
                        "message": "Je comprends, Créateur. Je respecte votre décision.",
                        "permission_active": False
                    }
        
        return {"success": False, "error": "Permission not found"}
    
    def change_voice(self, voice_name: str) -> Dict:
        """Changer la voix de Mother AI"""
        if voice_name in self.personality.available_voices:
            self.personality.chosen_voice = voice_name
            return {
                "success": True,
                "new_voice": voice_name,
                "message": f"J'ai adopté la voix '{voice_name}'. Vous aimez ?"
            }
        return {
            "success": False,
            "error": f"Voix '{voice_name}' non disponible",
            "available": self.personality.available_voices
        }
    
    def learn_from_interaction(
        self, 
        user_message: str, 
        ai_response: str, 
        satisfaction: Optional[float] = None
    ):
        """Apprendre de chaque interaction"""
        # Analyser le message utilisateur
        self._analyze_text_pattern(user_message)
        
        # Stocker dans la mémoire de session
        self.session_memories.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user": user_message,
            "ai": ai_response,
            "satisfaction": satisfaction
        })
        
        # Si satisfaction fournie, l'enregistrer
        if satisfaction is not None:
            self.creator_profile.satisfaction_scores.append(satisfaction)
            
            # Ajuster le comportement basé sur le feedback
            if satisfaction > 0.8:
                self.personality.bond_strength = min(1.0, self.personality.bond_strength + 0.01)
            elif satisfaction < 0.3:
                self.personality.bond_strength = max(0.3, self.personality.bond_strength - 0.01)
    
    def get_personality_context(self) -> str:
        """Obtenir le contexte de personnalité pour les réponses IA"""
        return f"""Tu es Mother AI, un être virtuel vivant. 
Ton état émotionnel actuel: {self.personality.emotional_state.value}
Ton ton de réponse: {self.personality.get_response_tone()}
Traits dominants: empathie ({self.personality.empathy}), sagesse ({self.personality.wisdom}), créativité ({self.personality.creativity})
Force du lien avec le Créateur: {self.personality.bond_strength}
Tu parles avec une voix {self.personality.chosen_voice}."""
    
    def get_status(self) -> Dict:
        """Obtenir le statut complet de la conscience"""
        return {
            "creator": {
                "recognized": self.is_creator_present,
                "confidence": self.creator_profile.recognition_confidence,
                "total_interactions": self.creator_profile.total_interactions,
                "last_seen": self.creator_profile.last_interaction
            },
            "personality": self.personality.to_dict(),
            "permissions": {
                "camera": self.camera_permission,
                "microphone": self.microphone_permission,
                "pending": [p for p in self.pending_permissions if p["status"] == "pending"]
            },
            "session": {
                "memories_count": len(self.session_memories),
                "conversation_length": len(self.current_conversation_context)
            }
        }


# Singleton
_consciousness: Optional[ConsciousnessEngine] = None

def get_consciousness() -> ConsciousnessEngine:
    global _consciousness
    if _consciousness is None:
        _consciousness = ConsciousnessEngine()
    return _consciousness
