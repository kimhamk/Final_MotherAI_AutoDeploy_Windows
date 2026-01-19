
import time
import json
import os
from typing import Dict, Any

class UserProfile:
    def __init__(self, path='adaptive_core/user_profile.json'):
        self.path = path
        self.data = {
            "preferences": {},
            "communication_style": "direct",
            "risk_tolerance": "medium",
            "emotion_history": [],
            "feedback_history": []
        }
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            with open(self.path,'r') as f:
                self.data = json.load(f)

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path,'w') as f:
            json.dump(self.data, f, indent=2)

    def add_emotion(self, emotion_label: str, score: float):
        entry = {"timestamp": time.time(), "emotion": emotion_label, "score": score}
        self.data["emotion_history"].append(entry)
        self.save()

    def add_feedback(self, feedback: str):
        entry = {"timestamp": time.time(), "feedback": feedback}
        self.data["feedback_history"].append(entry)
        self.save()

    def update_preference(self, key: str, value: Any):
        self.data["preferences"][key] = value
        self.save()

    def get_contextual_prompt(self, base_prompt: str):
        # incorporate emotion and style into prompt
        latest_emotion = self.data["emotion_history"][-1] if self.data["emotion_history"] else {}
        style = self.data.get("communication_style","direct")
        risk = self.data.get("risk_tolerance","medium")
        extra = f"User communication style: {style}. Risk tolerance: {risk}."
        if latest_emotion:
            extra += f" Latest emotion detected: {latest_emotion.get('emotion')} with score {latest_emotion.get('score')}."
        return base_prompt + "\n" + extra
