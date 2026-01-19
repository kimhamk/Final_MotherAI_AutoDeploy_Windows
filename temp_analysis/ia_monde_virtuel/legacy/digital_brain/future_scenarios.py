
import itertools
import math
from cortex_center.probability_hub import ProbabilityHub

class FutureScenarioGenerator:
    def __init__(self, probability_hub: ProbabilityHub):
        self.hub = probability_hub

    def generate_scenarios(self, hypotheses=None, top_k=5):
        # If no specific hypotheses, take all
        if hypotheses is None:
            hypotheses = self.hub.list_hypotheses()
        beliefs = {h: self.hub.get_belief(h) for h in hypotheses}
        # Generate pairwise combinations and single
        scenarios = []
        # single hypothesis scenarios
        for h, p in beliefs.items():
            impact = p  # simplistic placeholder
            scenarios.append({
                "scenario": f"Si {h} se réalise",
                "combined_probability": p,
                "expected_impact_score": impact,
                "components": [h]
            })
        # pairwise combinations
        for h1, h2 in itertools.combinations(beliefs.keys(), 2):
            p1 = beliefs.get(h1, 0.5)
            p2 = beliefs.get(h2, 0.5)
            # assume independence for placeholder
            combined_prob = p1 * p2
            impact = combined_prob * (p1 + p2)/2
            scenarios.append({
                "scenario": f"Si {h1} et {h2} se réalisent",
                "combined_probability": combined_prob,
                "expected_impact_score": impact,
                "components": [h1, h2]
            })
        # sort by score
        scenarios.sort(key=lambda x: x["expected_impact_score"], reverse=True)
        return scenarios[:top_k]
