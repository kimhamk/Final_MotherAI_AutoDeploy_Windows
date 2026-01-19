
from flask import Flask, render_template, jsonify, request
from mini_universe.universe import Universe
from mother_ai.engine import MotherAI
import threading, time, os, json

app = Flask(__name__, template_folder='templates', static_folder='static')
universe = Universe()
mother = MotherAI(universe)

# background simulation
def background():
    while True:
        universe.step()
        time.sleep(1)
threading.Thread(target=background, daemon=True).start()

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/agents')
def agents():
    # return latest snapshot
    snaps=universe.snapshot(1)
    if snaps:
        return jsonify(snaps[-1])
    else:
        return jsonify([])

@app.route('/api/agent/<marker>')
def agent_detail(marker):
    a=universe.find_by_marker(marker)
    if a:
        return jsonify(a.snapshot())
    return jsonify({'error':'not found'}),404

@app.route('/api/modify_agent', methods=['POST'])
def modify_agent():
    data=request.json
    marker=data.get('marker')
    changes=data.get('changes',{})
    success=universe.modify_agent(marker, **changes)
    return jsonify({'success': success})

@app.route('/api/societies')
def societies():
    return jsonify(universe.society_info())

@app.route('/api/create_society', methods=['POST'])
def create_society():
    payload=request.json
    name=payload.get('name')
    ethics=payload.get('ethics', [])
    universe.create_society(name, ethics)
    return jsonify({'created': True, 'society': universe.society_info().get(name)})

@app.route('/api/projects')
def projects():
    return jsonify(universe.project_status())

@app.route('/api/create_project', methods=['POST'])
def create_project():
    data=request.json
    name=data.get('name')
    owner=data.get('owner')
    desc=data.get('description')
    universe.create_project(name, owner, desc)
    return jsonify({'created':True, 'project': universe.project_status().get(name)})

@app.route('/chat', methods=['POST'])
def chat():
    q=request.json.get('query','')
    resp=mother.respond(q)
    return jsonify(resp)

@app.route('/backup', methods=['POST'])
def backup():
    timestamp=int(time.time())
    os.makedirs('backups', exist_ok=True)
    state={
        'agents': universe.snapshot(10),
        'projects': universe.project_status(),
        'societies': universe.society_info()
    }
    fname=f'backups/backup_{timestamp}.json'
    with open(fname,'w') as f:
        json.dump(state,f, indent=2)
    return jsonify({'saved': fname})

@app.route('/audit')
def audit():
    # minimal audit: last project and society
    return jsonify({
        'projects': universe.project_status(),
        'societies': universe.society_info()
    })

if __name__=='__main__':
    app.run(port=6000)
