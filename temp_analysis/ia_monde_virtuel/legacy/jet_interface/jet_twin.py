
import time
import json
# Simple simulation of jet private autopilot twin
class JetTwin:
    def __init__(self):
        self.altitude=30000  # feet
        self.heading=0
        self.speed=450  # knots
        self.autopilot=True
        self.status='ready'

    def update_flight_plan(self, destination, waypoints):
        self.destination=destination
        self.waypoints=waypoints
        self.status='flight plan updated'

    def set_heading(self, hdg):
        self.heading=hdg
        print(f"Setting heading to {hdg}")

    def adjust_altitude(self, alt):
        self.altitude=alt
        print(f"Adjusting altitude to {alt}")

    def step(self):
        # simulate movement toward destination
        print(f"JetTwin status: heading={self.heading}, altitude={self.altitude}, speed={self.speed}")

if __name__=='__main__':
    jet=JetTwin()
    jet.update_flight_plan('YUL', ['WP1','WP2'])
    while True:
        jet.step()
        time.sleep(5)
