
import json, time

# Simplistic event correlation and scoring
RISK_WEIGHTS = {
    'failed_login': 3,
    'suspicious_command': 5,
    'new_service_spawn': 2,
    'unexpected_network': 4
}

class Correlator:
    def __init__(self):
        self.events = []
    def ingest(self, event):
        self.events.append(event)
    def score(self):
        score=0
        for e in self.events[-10:]:
            score += RISK_WEIGHTS.get(e.get('type',''),0)
        return score
    def summary(self):
        return {'recent_score': self.score(), 'event_count': len(self.events)}

if __name__=='__main__':
    c=Correlator()
    c.ingest({'type':'failed_login'})
    c.ingest({'type':'unexpected_network'})
    print(c.summary())
