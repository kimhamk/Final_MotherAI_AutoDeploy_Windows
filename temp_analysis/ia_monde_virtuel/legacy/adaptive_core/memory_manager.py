
import time
import uuid
from typing import List, Dict

class MemoryEntry:
    def __init__(self, role: str, content: str, type_: str = "utterance", metadata: Dict = None):
        self.id = str(uuid.uuid4())
        self.role = role  # 'user' or 'assistant'
        self.content = content
        self.type = type_
        self.timestamp = time.time()
        self.metadata = metadata or {}

    def to_dict(self):
        return {
            'id': self.id,
            'role': self.role,
            'content': self.content,
            'type': self.type,
            'timestamp': self.timestamp,
            'metadata': self.metadata,
        }

class ConversationMemory:
    def __init__(self):
        self.entries: List[MemoryEntry] = []

    def add_utterance(self, role: str, text: str):
        self.entries.append(MemoryEntry(role, text, type_='utterance'))

    def add_decision(self, description: str, context: str = "", tags: List[str] = None):
        metadata = {'context': context, 'tags': tags or []}
        self.entries.append(MemoryEntry('user', description, type_='decision', metadata=metadata))

    def get_recent(self, n=20):
        return [e.to_dict() for e in self.entries[-n:]]

    def search(self, keyword: str):
        return [e.to_dict() for e in self.entries if keyword.lower() in e.content.lower()]

    def summary_prompt(self, persona_prompt: str):
        recent = self.get_recent(20)
        prompt = persona_prompt + "\nHistorique récent:\n"
        for e in recent:
            prompt += f"[{e['type']}] {e['role']}: {e['content']}\n"
        prompt += "À partir de cela, propose les prochaines actions ou questions.\n"
        return prompt
