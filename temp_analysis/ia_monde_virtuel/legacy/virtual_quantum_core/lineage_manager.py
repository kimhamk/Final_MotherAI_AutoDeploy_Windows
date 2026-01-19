
import os
import json
from threading import Lock

LINEAGE_FILE = 'virtual_quantum_core/lineage.json'

class LineageManager:
    def __init__(self):
        self.file = LINEAGE_FILE
        self.lock = Lock()
        if not os.path.exists(self.file):
            self.data = {'agents':{}, 'improvements':[]}
            self._save()
        else:
            self._load()

    def _load(self):
        with open(self.file,'r') as f:
            self.data = json.load(f)

    def _save(self):
        with self.lock:
            with open(self.file,'w') as f:
                json.dump(self.data, f, indent=2)

    def register_agent(self, agent_name):
        if agent_name not in self.data['agents']:
            self.data['agents'][agent_name] = {'created_at': None, 'jobs': []}
            self._save()

    def add_job(self, agent_name, job_id):
        self.register_agent(agent_name)
        self.data['agents'][agent_name]['jobs'].append({'job_id': job_id, 'timestamp': __import__('time').time()})
        self._save()

    def add_improvement(self, from_agent, job_id, improvement_metric):
        entry = {
            'from_agent': from_agent,
            'job_id': job_id,
            'improvement_metric': improvement_metric,
            'timestamp': __import__('time').time()
        }
        self.data['improvements'].append(entry)
        self._save()

    def get_lineage(self):
        return self.data
