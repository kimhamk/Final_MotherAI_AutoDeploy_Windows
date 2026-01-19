
import json
import os
import threading
import time

class UniverseSync:
    def __init__(self, paths: dict):
        # paths dict could contain keys: 'quantum_core', 'mini_universe', 'virtual_phone', 'virtual_computer'
        self.paths = paths

    def propagate_event(self, event: dict):
        # Share event with quantum core simulation
        if 'quantum_core' in self.paths:
            try:
                qc_file = self.paths['quantum_core']
                with open(qc_file, 'a') as f:
                    f.write(json.dumps({'from': 'motherai', 'event': event, 'ts': time.time()}) + "\n")
            except Exception:
                pass
        # Update mini-universe state
        if 'mini_universe' in self.paths:
            try:
                mu_file = self.paths['mini_universe']
                with open(mu_file, 'a') as f:
                    f.write(json.dumps({'shared_event': event, 'ts': time.time()}) + "\n")
            except Exception:
                pass
        # Virtual devices (phone/computer)
        for key in ['virtual_phone','virtual_computer']:
            if key in self.paths:
                try:
                    device_file = self.paths[key]
                    with open(device_file, 'a') as f:
                        f.write(json.dumps({'event': event, 'device': key, 'ts': time.time()}) + "\n")
                except Exception:
                    pass

    def collect_feedback(self):
        # read back from mini-universe or quantum core and unify
        feedback = {}
        for key, path in self.paths.items():
            try:
                with open(path, 'r') as f:
                    feedback[key] = f.read().splitlines()[-5:]
            except Exception:
                feedback[key] = []
        return feedback

# Mini-universe knowledge filter
class KnowledgeFilter:
    def __init__(self, hidden_labels=None):
        self.hidden_labels = set(hidden_labels or [])

    def filter_for_agent(self, data: dict):
        # remove keys marked as hidden
        out = {}
        for k,v in data.items():
            if k in self.hidden_labels:
                continue
            out[k]=v
        return out
