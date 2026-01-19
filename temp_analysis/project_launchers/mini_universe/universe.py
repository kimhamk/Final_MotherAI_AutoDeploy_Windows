
import threading, time
from mini_universe.agent4d import Agent4D

class Universe:
    def __init__(self, count=30):
        self.agents = [Agent4D() for _ in range(count)]
        self.history = []
        self.lock = threading.Lock()
        self.frozen = False
        self.projects = {}  # project_name: {status, owner, description}
        self.societies = {}  # society_name: metadata

    def step(self):
        if self.frozen:
            return
        with self.lock:
            new_agents=[]
            for a in self.agents:
                a.step()
                if a.can_reproduce():
                    new_agents.append(a.reproduce())
            self.agents += new_agents
            self.agents=[a for a in self.agents if a.energy>0 and a.generation<25]
            self.history.append([a.snapshot() for a in self.agents])

    def snapshot(self, limit=50):
        with self.lock:
            return self.history[-limit:] if len(self.history)>=limit else self.history

    def find_by_marker(self, marker):
        with self.lock:
            for a in self.agents:
                if a.marker == marker:
                    return a
        return None

    def modify_agent(self, marker, **kwargs):
        a = self.find_by_marker(marker)
        if not a: return False
        for k,v in kwargs.items():
            if hasattr(a, k):
                setattr(a, k, v)
        return True

    def create_project(self, name, owner, description):
        with self.lock:
            self.projects[name] = {'status':'active','owner':owner,'description':description,'created': time.time()}

    def project_status(self):
        return self.projects

    def create_society(self, name, ethics):
        with self.lock:
            self.societies[name] = {'ethics': ethics, 'members':[], 'created':time.time()}

    def add_member(self, society, agent_marker):
        with self.lock:
            if society in self.societies:
                self.societies[society]['members'].append(agent_marker)
    def society_info(self):
        return self.societies
