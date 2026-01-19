
from flask import Flask, jsonify, request, send_from_directory, render_template
from flask_cors import CORS
import threading, time, random
from modules.nano_code_evolver.evolver import NanoEvolver
from modules.event_reconstruction.reconstructor import EventReconstructor
from server.simulation import Simulation4D
import os

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# instantiate universe simulation (could be shared with previous implementation)
sim = Simulation4D()
evolver = NanoEvolver(sim)
reconstructor = EventReconstructor()

@app.route('/api/universe_snapshot')
def snapshot():
    limit = int(request.args.get('limit', '100'))
    data = sim.get_snapshot_history(limit)
    return jsonify(data)

@app.route('/control/mutate', methods=['POST'])
def mutate():
    # ask nano-evolver to inject mutation into random agent
    evolver.inject_random_mutation()
    return jsonify({'status':'mutation injected'})

@app.route('/control/freeze', methods=['POST'])
def toggle_freeze():
    sim.toggle_freeze()
    return jsonify({'frozen': sim.frozen})

@app.route('/control/focus/<marker>')
def focus(marker):
    agent = sim.find_by_marker(marker)
    if agent:
        return jsonify(agent.snapshot())
    return jsonify({'error':'not found'}), 404

@app.route('/control/apply_suggestion', methods=['POST'])
def apply_suggestion():
    suggestion = request.json.get('suggestion', {})
    # apply to core (placeholder)
    sim.apply_suggestion_to_core(suggestion)
    return jsonify({'applied': True})

@app.route('/reconstruct', methods=['GET'])
def reconstruct():
    # returns reconstructed event timeline from reconstructor
    timeline = reconstructor.reconstruct(sim)
    return jsonify(timeline)

@app.route('/webgl')
def webgl_ui():
    return send_from_directory('../webgl_client', 'index.html')

def background_loop():
    while True:
        sim.step()
        reconstructor.capture_environment(sim)
        evolver.step()  # evolves code proposals based on agent fitness
        time.sleep(1)

if __name__ == '__main__':
    # start simulation background
    thread = threading.Thread(target=background_loop, daemon=True)
    thread.start()
    app.run(host='0.0.0.0', port=5002)
