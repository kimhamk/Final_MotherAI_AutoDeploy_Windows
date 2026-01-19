from mini_universe.agent4d import Agent4D
import threading, time
class Universe:
    def __init__(self, count=20):
        self.agents=[Agent4D() for _ in range(count)]
        self.history=[]
        self.lock=threading.Lock()
        self.frozen=False
    def step(self):
        if self.frozen: return
        with self.lock:
            new=[]
            for a in self.agents:
                a.step()
                if a.can_reproduce():
                    new.append(a.reproduce())
            self.agents += new
            self.agents=[a for a in self.agents if a.energy>0 and a.generation<20]
            self.history.append([a.snapshot() for a in self.agents])
    def snapshot(self, limit=50):
        with self.lock:
            return self.history[-limit:]
