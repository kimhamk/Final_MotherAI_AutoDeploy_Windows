
import threading
import time
from adaptive_core.memory_manager import ConversationMemory
from adaptive_core.prompt_suggester import PromptSuggester
from adaptive_core.deal_discovery import DealFinder
from llm_integration.llm_agent import get_response

# Simple persona
PERSONA = "Assistant stratégique, protecteur, orienté revenus légitimes et opportunités."

# Example sources stub for deals - real APIs should be plugged
def example_extractor(json_data):
    items = []
    for p in json_data.get("products", []):
        items.append({
            "title": p.get("name","unknown"),
            "price": p.get("sale_price",0),
            "normal_price": p.get("regular_price",0),
            "url": p.get("link",""),
        })
    return items

SOURCES = [
    {"name":"ExampleStore", "url":"https://api.marketplacex.com/deals", "extract": example_extractor}
]

class AdaptiveLoop:
    def __init__(self):
        self.memory = ConversationMemory()
        self.prompt_suggester = PromptSuggester(self.memory, PERSONA)
        self.deal_finder = DealFinder(SOURCES)
        self.running = False

    def start(self):
        self.running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while self.running:
            try:
                # Suggest prompts for current implicit goals (stub: use last decision as goal)
                recent = self.memory.get_recent(5)
                goal = None
                for entry in reversed(recent):
                    if entry['type']=="decision":
                        goal = entry['content']; break
                if goal:
                    prompts = self.prompt_suggester.suggest_prompts(goal, n=3)
                    print("[AdaptiveLoop] Prompts suggérés:", prompts)
                # Fetch deals
                deals = self.deal_finder.top_n(3)
                print("[AdaptiveLoop] Meilleures affaires:", deals)
                # Optionally add suggestion to memory
                if prompts:
                    self.memory.add_utterance("assistant","; ".join(prompts))
                time.sleep(60)
            except Exception as e:
                print("AdaptiveLoop exception:", e)
                time.sleep(30)

if __name__ == '__main__':
    loop = AdaptiveLoop()
    loop.start()
    # keep alive
    while True:
        time.sleep(5)
