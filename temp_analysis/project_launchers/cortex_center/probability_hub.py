
import math
import numpy as np
import json
import os
from datetime import datetime

class ProbabilityHub:
    def __init__(self, path='cortex_center/probabilities.json'):
        self.path = path
        self.probabilities = {}  # key: hypothesis, value: dict of sources and scores
        self.load()

    def load(self):
        if os.path.exists(self.path):
            with open(self.path,'r') as f:
                self.probabilities = json.load(f)
        else:
            self.probabilities = {}

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path,'w') as f:
            json.dump(self.probabilities, f, indent=2)

    def update_hypothesis(self, name, evidence: dict, reliability: float):
        # evidence: {source:probability_estimate}
        if name not in self.probabilities:
            self.probabilities[name] = {'updated_at': datetime.utcnow().isoformat(), 'belief':0.5, 'history':[]}
        # Bayesian-like update combining evidence weighted by reliability
        prior = self.probabilities[name]['belief']
        combined = prior
        for src, p in evidence.items():
            # simple log-odds update
            odds_prior = prior / (1 - prior + 1e-9)
            odds_evidence = p / (1 - p + 1e-9)
            combined_odds = odds_prior * (odds_evidence ** reliability)
            combined = combined_odds / (1 + combined_odds)
        self.probabilities[name]['belief'] = float(combined)
        self.probabilities[name]['updated_at'] = datetime.utcnow().isoformat()
        self.probabilities[name]['history'].append({'evidence': evidence, 'reliability': reliability, 'result': combined, 'timestamp': datetime.utcnow().isoformat()})
        self.save()

    def get_belief(self,name):
        return self.probabilities.get(name, {}).get('belief', None)

    def list_hypotheses(self):
        return list(self.probabilities.keys())
