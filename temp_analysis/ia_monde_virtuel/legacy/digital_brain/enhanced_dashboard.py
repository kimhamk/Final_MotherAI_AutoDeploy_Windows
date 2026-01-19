
from flask import Flask, render_template, jsonify
from digital_brain.future_scenarios import FutureScenarioGenerator
from cortex_center.probability_hub import ProbabilityHub
from digital_brain.prioritization import Prioritizer
from adaptive_core.emotion_persona import UserProfile
import threading
import time

app = Flask(__name__, template_folder='templates')
prob_hub = ProbabilityHub()
user_profile = UserProfile()
prioritizer = Prioritizer(user_profile, prob_hub)
scenario_generator = FutureScenarioGenerator(prob_hub)

# In-memory cache of alerts to prevent spam
sent_alerts = set()

@app.route('/enhanced_dashboard')
def dashboard():
    return render_template('enhanced_dashboard.html')

@app.route('/api/scenarios')
def scenarios():
    top = scenario_generator.generate_scenarios(top_k=10)
    return jsonify(top)

@app.route('/api/prioritized_goals')
def prioritized_goals():
    # load goals from digital_brain/goals.json
    import json
    from pathlib import Path
    goals_file = Path('digital_brain/goals.json')
    goals = []
    if goals_file.exists():
        with open(goals_file,'r') as f:
            goals = json.load(f)
    scored = []
    for g in goals:
        score = prioritizer.score_goal(g)
        g_copy = g.copy()
        g_copy['priority_score'] = score
        scored.append(g_copy)
    scored.sort(key=lambda x: x.get('priority_score',0), reverse=True)
    return jsonify(scored)

def alert_loop():
    global sent_alerts
    while True:
        scenarios = scenario_generator.generate_scenarios(top_k=5)
        for s in scenarios:
            key = s['scenario']
            impact = s['expected_impact_score']
            if impact > 0.5 and key not in sent_alerts:
                # simplistic alert trigger
                print(f"[ALERT] Scenario high impact: {s['scenario']} prob {s['combined_probability']:.2f} impact {impact:.2f}")
                sent_alerts.add(key)
        time.sleep(30)

def start_alert_thread():
    t = threading.Thread(target=alert_loop, daemon=True)
    t.start()

if __name__ == '__main__':
    start_alert_thread()
    app.run(host='0.0.0.0', port=6080)
