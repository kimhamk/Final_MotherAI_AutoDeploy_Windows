
import math
import random

class QuantumState:
    def __init__(self, amplitudes):
        # amplitudes: dict of basis -> complex amplitude
        self.amplitudes = amplitudes
        self.normalize()

    def normalize(self):
        norm = math.sqrt(sum(abs(a)**2 for a in self.amplitudes.values()))
        if norm == 0:
            return
        for k in self.amplitudes:
            self.amplitudes[k] /= norm

    def measure(self):
        # collapse according to probabilities
        probs = {k: abs(a)**2 for k,a in self.amplitudes.items()}
        r = random.random()
        cumulative = 0
        for k,p in probs.items():
            cumulative += p
            if r <= cumulative:
                # collapse
                self.amplitudes = {k: 1+0j}
                return k
        return list(probs.keys())[-1]

    def apply_decoherence(self, strength=0.1):
        # heuristic: mix amplitudes toward classical basis
        for k in list(self.amplitudes.keys()):
            decay = (1 - strength)
            self.amplitudes[k] *= decay + strength * (abs(self.amplitudes[k])**2)
        self.normalize()

def combine_states(state1, state2):
    # tensor product simplified: combine basis labels
    new_amp = {}
    for b1,a1 in state1.amplitudes.items():
        for b2,a2 in state2.amplitudes.items():
            new_amp[f"{b1}|{b2}"] = a1 * a2
    return QuantumState(new_amp)
