
import pyttsx3
from adaptive_core.memory_manager import ConversationMemory
from adaptive_core.prompt_suggester import PromptSuggester
from adaptive_core.deal_discovery import DealFinder
from llm_integration.llm_agent import get_response

def welcome_routine(memory: ConversationMemory, deal_finder: DealFinder, persona: str):
    engine=pyttsx3.init()
    engine.setProperty('rate',150)
    recent=memory.get_recent(5)
    summary='Résumé rapide: '
    for e in recent:
        summary += f"{e['type']}: {e['content']}. "
    top_deals=deal_finder.top_n(3)
    deals_text='Trois opportunités : '
    for d in top_deals:
        deals_text += f"{d['title']} sur {d['source']} économie {d['savings']:.2f}, "
    suggester=PromptSuggester(memory, persona)
    prompts=suggester.suggest_prompts(goal='maximiser les revenus légitimes', n=3)
    welcome=summary + deals_text + ' Prompts suggérés: ' + prompts
    print('[Welcome Assistant] '+welcome)
    engine.say(welcome)
    engine.runAndWait()

if __name__=='__main__':
    # stub example usage
    memory=ConversationMemory()
    # add example decision
    memory.add_decision('Lancer un produit digital sur la santé','context','marketing')
    # stub deal finder
    def dummy_extract(x): return []
    finder=DealFinder([{'name':'stub','url':'','extract': lambda d: []}])
    welcome_routine(memory, finder, 'Persona MotherAI')
