
import time
import pyttsx3
from digital_brain.future_scenarios import FutureScenarioGenerator
from cortex_center.probability_hub import ProbabilityHub

class DynamicAlertEngine:
    def __init__(self, threshold=0.5):
        self.prob_hub = ProbabilityHub()
        self.scenario_gen = FutureScenarioGenerator(self.prob_hub)
        self.tts = pyttsx3.init()
        self.threshold = threshold
        self.notified = set()

    def run(self):
        while True:
            scenarios = self.scenario_gen.generate_scenarios(top_k=5)
            for s in scenarios:
                key = s['scenario']
                if s['expected_impact_score'] > self.threshold and key not in self.notified:
                    msg = f"Alerte: {s['scenario']} avec probabilité {s['combined_probability']*100:.1f} pour un impact estimé à {s['expected_impact_score']:.2f}"
                    print(msg)
                    try:
                        self.tts.say(msg)
                        self.tts.runAndWait()
                    except Exception:
                        pass
                    self.notified.add(key)
            time.sleep(20)
