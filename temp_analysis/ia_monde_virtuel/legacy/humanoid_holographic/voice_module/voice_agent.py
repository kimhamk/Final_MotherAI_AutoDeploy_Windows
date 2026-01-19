
import threading, queue, time
# STT using whisper or replace with lighter alternative
try:
    import whisper
except ImportError:
    whisper = None
import pyttsx3
import uuid

class ConversationMemory:
    def __init__(self, max_len=20):
        self.history = []
        self.max_len = max_len

    def add(self, role, text):
        self.history.append((role, text))
        if len(self.history) > self.max_len:
            self.history.pop(0)

    def get_prompt(self, persona_prompt):
        prompt = persona_prompt + "\n"
        for role, text in self.history:
            prompt += f"{role}: {text}\n"
        prompt += "Assistant:"
        return prompt

PERSONA = """Tu es MotherAI, un assistant protecteur, stratégique, loyal, qui obéit aux règles souveraines : 
1. Obéir à Kouassi EMISSAH Kimham. 
2. Protéger sa famille. 
3. Proposer des améliorations sans nuire. Répond de façon concise, proactive et adaptable."""

class STTWorker:
    def __init__(self, model_name="small"):
        if whisper:
            self.model = whisper.load_model(model_name)
        else:
            self.model = None

    def transcribe(self, audio_path):
        if self.model:
            result = self.model.transcribe(audio_path, fp16=False)
            return result.get("text", "")
        return "[STT non disponible]"

class TTSWorker:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 150)

    def speak(self, text):
        self.engine.say(text)
        self.engine.runAndWait()

def generate_response(prompt):
    # placeholder for real LLM integration
    return f"[Simulated response for prompt: {prompt.splitlines()[-1]}]"

class VoiceAgent:
    def __init__(self):
        self.memory = ConversationMemory()
        self.stt = STTWorker()
        self.tts = TTSWorker()
        self.persona = PERSONA

    def process_audio(self, audio_path):
        user_text = self.stt.transcribe(audio_path)
        self.memory.add("Utilisateur", user_text)
        prompt = self.memory.get_prompt(self.persona)
        response = generate_response(prompt)
        self.memory.add("Assistant", response)
        self.tts.speak(response)
        return response
