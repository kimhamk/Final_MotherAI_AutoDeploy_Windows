
from flask import Flask, render_template, jsonify, request
from digital_brain.future_scenarios import FutureScenarioGenerator
from cortex_center.probability_hub import ProbabilityHub
from digital_brain.prioritization import Prioritizer
from adaptive_core.emotion_persona import UserProfile
import json
from pathlib import Path
from virtual_quantum_core.lineage_manager import LineageManager

app = Flask(__name__, template_folder='templates')
prob_hub = ProbabilityHub()
user_profile = UserProfile()
prioritizer = Prioritizer(user_profile, prob_hub)
scenario_generator = FutureScenarioGenerator(prob_hub)
lineage_mgr = LineageManager()

@app.route('/4d')
def view():
    return render_template('4d_dashboard.html')

@app.route('/api/4d/scenarios')
def scenarios():
    top = scenario_generator.generate_scenarios(top_k=10)
    return jsonify(top)

@app.route('/api/4d/priorities')
def priorities():
    goals = []
    goals_file = Path('digital_brain/goals.json')
    if goals_file.exists():
        with open(goals_file,'r') as f:
            goals = json.load(f)
    scored=[]
    for g in goals:
        score = prioritizer.score_goal(g)
        g_copy = g.copy()
        g_copy['priority_score']=score
        scored.append(g_copy)
    scored.sort(key=lambda x:x.get('priority_score',0), reverse=True)
    return jsonify(scored)

@app.route('/api/4d/lineage')
def lineage():
    return jsonify(lineage_mgr.get_lineage())


from agent_evolution.agent_manager import EvolutionManager

evolution_manager = EvolutionManager()

@app.route('/api/4d/agents')
def agents():
    snapshot = evolution_manager.get_snapshot()
    return jsonify(snapshot)

@app.route('/api/4d/evolution_events')
def evolution_events():
    # return last 100 events
    try:
        with open('agent_evolution/evolution_events.log','r') as f:
            lines = f.read().splitlines()[-100:]
        entries = [json.loads(l) for l in lines if l.strip()]
    except FileNotFoundError:
        entries = []
    return jsonify(entries)

@app.route('/api/4d/language_evolution')
def language_evolution():
    snapshot = evolution_manager.get_snapshot()
    # return per-agent language diversity and top predictions for a sample context
    out = {}
    for aid, data in snapshot.items():
        lm = data.get('language_model',{})
        # convert to simple structure
        # diversity placeholder: not computing here (could be stored)
        out[aid] = {
            'diversity_estimate': lm.get('total',0),
            'specialty': data.get('specialty'),
            'status': data.get('status'),
            'top_next_token_examples': {}  # left empty for client-side
        }
    return jsonify(out)



from flask import request
# Planet & artifact endpoints
import json
PLANET_REGISTRY = 'scenarios/planet_registry.json'
EXPEDITIONS_FILE = 'scenarios/expeditions.json'
ARTIFACTS_FILE = 'scenarios/artifacts.json'
ELITE_LOG = 'elite_group/elite_events.log'

def load_json(path):
    try:
        with open(path,'r') as f:
            return json.load(f)
    except:
        return {}

@app.route('/api/4d/planets')
def planets():
    return jsonify(load_json(PLANET_REGISTRY))

@app.route('/api/4d/artifacts')
def artifacts():
    return jsonify(load_json(ARTIFACTS_FILE))

@app.route('/api/4d/notifications')
def notifications():
    notes = []
    # expedition updates
    exp = load_json(EXPEDITIONS_FILE)
    for sid, v in exp.items():
        notes.append({'source':'expedition','scenario':sid,'status':v.get('status'),'updated':v.get('last_updated')})
    # elite logs
    try:
        with open(ELITE_LOG,'r') as f:
            lines = f.read().splitlines()[-20:]
            for l in lines:
                e = json.loads(l)
                notes.append({'source':'elite','event':e})
    except:
        pass
    # belief changes could be added
    return jsonify(notes)

