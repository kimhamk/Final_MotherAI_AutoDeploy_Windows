
from adaptive_core.memory_manager import ConversationMemory
from llm_integration.llm_agent import get_response

class PromptSuggester:
    def __init__(self, memory: ConversationMemory, persona: str):
        self.memory = memory
        self.persona = persona

    def suggest_prompts(self, goal: str, n=5):
        base_prompt = f"""
Tu es MotherAI avec la persona suivante :
{self.persona}

Contexte actuel (extraits de mémoire) :
{self.memory.summary_prompt(self.persona)}

Objectif utilisateur : {goal}

Génère {n} prompts clairs, concis, priorisés que l'utilisateur peut te dire ensuite pour avancer vers cet objectif.
Chaque prompt doit être formulé comme une commande ou question directe.
Classe-les par ordre de priorité.
"""
        response = get_response(base_prompt, strategy_context={{"goal": goal}})
        # Simple split by newline as fallback
        prompts = [line.strip('- ').strip() for line in response.split('\n') if line.strip()]
        return prompts[:n]
