
import time, math
class EventReconstructor:
    def __init__(self):
        self.timeline = []  # store captured environmental snapshots

    def capture_environment(self, simulation):
        # capture top-level agent states and synthetic environmental data (light, atmosphere)
        snapshot = {
            'timestamp': time.time(),
            'agents': [a.snapshot() for a in simulation.agents],
            'environment': {
                'light_level': self.estimate_light(simulation),
                'atmospheric_quality': self.estimate_atmosphere(simulation)
            }
        }
        self.timeline.append(snapshot)
        # keep last 500 entries
        if len(self.timeline) > 500:
            self.timeline.pop(0)

    def estimate_light(self, simulation):
        # synthetic function: average energy used as proxy for light interaction
        avg_energy = sum(a.energy for a in simulation.agents)/len(simulation.agents) if simulation.agents else 0
        return min(max(avg_energy,0),1)

    def estimate_atmosphere(self, simulation):
        # synthetic proxy: ratio of cooperative agents
        coop = sum(1 for a in simulation.agents if a.cooperativeness>0.5)
        total = len(simulation.agents)
        return coop/total if total>0 else 0

    def reconstruct(self, simulation, window=50):
        # return last window of timeline with inferred events (e.g., reproduction bursts)
        events = []
        for snap in self.timeline[-window:]:
            # detect reproduction surge (increase in agent count)
            events.append({
                'timestamp': snap['timestamp'],
                'agent_count': len(snap['agents']),
                'light_level': snap['environment']['light_level'],
                'atmospheric_quality': snap['environment']['atmospheric_quality']
            })
        return events
