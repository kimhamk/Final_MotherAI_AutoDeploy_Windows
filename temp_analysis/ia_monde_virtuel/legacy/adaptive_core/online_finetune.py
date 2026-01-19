
import time
from adaptive_core.memory_manager import ConversationMemory

class OnlineFineTuner:
    def __init__(self, memory: ConversationMemory, model_wrapper):
        self.memory = memory
        self.model = model_wrapper  # expected to have load/save/apply adapter methods
        self.last_trained = 0
        self.min_interval = 60  # seconds between fine-tuning rounds

    def build_training_pairs(self, persona_prompt: str):
        pairs = []
        for entry in self.memory.entries:
            if entry.type == "decision":
                prompt = f"{persona_prompt}\nUser decided: {entry.content}"
                # outcome placeholder: could come from feedback or evaluation
                response = entry.metadata.get("outcome", "No outcome provided")
                pairs.append((prompt, response))
        return pairs

    def run(self, persona_prompt: str):
        now = time.time()
        if now - self.last_trained < self.min_interval:
            return False
        training_pairs = self.build_training_pairs(persona_prompt)
        if not training_pairs:
            return False
        # Pseudo-update: send pairs to model_wrapper to fine-tune/adapt
        try:
            self.model.adapt(training_pairs)
            self.last_trained = now
            return True
        except Exception as e:
            print(f"Fine-tune error: {e}")
            return False
