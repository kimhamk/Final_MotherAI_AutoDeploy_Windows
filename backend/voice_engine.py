"""
Mother AI - Voice Engine (Jarvis Interface)
Text-to-Speech and Speech-to-Text using OpenAI via Emergent LLM Key
"""
import os
import base64
import logging
import asyncio
from typing import Optional, Dict, Any
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Voice configuration
DEFAULT_VOICE = "nova"  # Energetic, upbeat - good for Jarvis
DEFAULT_MODEL_TTS = "tts-1"  # Fast model for real-time
DEFAULT_MODEL_STT = "whisper-1"

AVAILABLE_VOICES = {
    "alloy": "Neutral, balanced",
    "ash": "Clear, articulate", 
    "coral": "Warm, friendly",
    "echo": "Smooth, calm",
    "fable": "Expressive, storytelling",
    "nova": "Energetic, upbeat",
    "onyx": "Deep, authoritative",
    "sage": "Wise, measured",
    "shimmer": "Bright, cheerful"
}


class VoiceEngine:
    """Voice Engine for Mother AI - Jarvis-style interface"""
    
    def __init__(self):
        self.api_key = os.environ.get("EMERGENT_LLM_KEY")
        self._tts_instance = None
        self._stt_instance = None
        self._initialized = False
        self.current_voice = DEFAULT_VOICE
        self.speed = 1.0
        
    async def _ensure_initialized(self) -> bool:
        """Lazy initialization of TTS and STT"""
        if self._initialized:
            return True
            
        if not self.api_key:
            logger.warning("EMERGENT_LLM_KEY not found - voice features disabled")
            return False
        
        try:
            from emergentintegrations.llm.openai import OpenAITextToSpeech, OpenAISpeechToText
            
            self._tts_instance = OpenAITextToSpeech(api_key=self.api_key)
            self._stt_instance = OpenAISpeechToText(api_key=self.api_key)
            self._initialized = True
            logger.info("Voice Engine initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Voice Engine: {e}")
            return False
    
    async def text_to_speech(
        self, 
        text: str, 
        voice: Optional[str] = None,
        speed: Optional[float] = None,
        format: str = "mp3"
    ) -> Dict[str, Any]:
        """Convert text to speech audio"""
        if not await self._ensure_initialized() or not self._tts_instance:
            return {"success": False, "error": "Voice engine not available"}
        
        if len(text) > 4096:
            return {"success": False, "error": "Text exceeds 4096 character limit"}
        
        use_voice = voice if voice in AVAILABLE_VOICES else self.current_voice
        use_speed = speed if speed and 0.25 <= speed <= 4.0 else self.speed
        
        try:
            # Generate speech as base64 for easy frontend handling
            audio_base64 = await self._tts_instance.generate_speech_base64(
                text=text,
                model=DEFAULT_MODEL_TTS,
                voice=use_voice,
                speed=use_speed,
                response_format=format
            )
            
            return {
                "success": True,
                "audio_base64": audio_base64,
                "format": format,
                "voice": use_voice,
                "text_length": len(text),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"TTS error: {e}")
            return {"success": False, "error": str(e)}
    
    async def speech_to_text(
        self,
        audio_data: bytes,
        language: Optional[str] = None,
        prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Convert speech audio to text"""
        if not await self._ensure_initialized() or not self._stt_instance:
            return {"success": False, "error": "Voice engine not available"}
        
        try:
            # Create a temporary file-like object from bytes
            import io
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.webm"  # Name helps with format detection
            
            transcribe_params = {
                "file": audio_file,
                "model": DEFAULT_MODEL_STT,
                "response_format": "json"
            }
            
            if language:
                transcribe_params["language"] = language
            if prompt:
                transcribe_params["prompt"] = prompt
            
            response = await self._stt_instance.transcribe(**transcribe_params)
            
            return {
                "success": True,
                "text": response.text,
                "language": language,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"STT error: {e}")
            return {"success": False, "error": str(e)}
    
    async def speech_to_text_base64(
        self,
        audio_base64: str,
        language: Optional[str] = None,
        prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Convert base64 audio to text (convenient for frontend)"""
        try:
            audio_data = base64.b64decode(audio_base64)
            return await self.speech_to_text(audio_data, language, prompt)
        except Exception as e:
            logger.error(f"Base64 decode error: {e}")
            return {"success": False, "error": f"Invalid base64 audio: {e}"}
    
    def set_voice(self, voice: str) -> bool:
        """Change the current voice"""
        if voice in AVAILABLE_VOICES:
            self.current_voice = voice
            return True
        return False
    
    def set_speed(self, speed: float) -> bool:
        """Change the speech speed"""
        if 0.25 <= speed <= 4.0:
            self.speed = speed
            return True
        return False
    
    def get_config(self) -> Dict[str, Any]:
        """Get current voice configuration"""
        return {
            "current_voice": self.current_voice,
            "speed": self.speed,
            "available_voices": AVAILABLE_VOICES,
            "is_initialized": self._initialized,
            "tts_model": DEFAULT_MODEL_TTS,
            "stt_model": DEFAULT_MODEL_STT
        }


# Global instance
_voice_engine: Optional[VoiceEngine] = None


def get_voice_engine() -> VoiceEngine:
    global _voice_engine
    if _voice_engine is None:
        _voice_engine = VoiceEngine()
    return _voice_engine
