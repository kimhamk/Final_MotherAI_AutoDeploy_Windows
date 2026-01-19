
from flask import Flask, jsonify, request, render_template
import json
import os
from pathlib import Path

app = Flask(__name__, template_folder='templates')
GOALS_FILE = Path('digital_brain/goals.json')

def load_goals():
    if GOALS_FILE.exists():
        with open(GOALS_FILE,'r') as f:
            return json.load(f)
    return []

def save_goals(goals):
    with open(GOALS_FILE,'w') as f:
        json.dump(goals, f, indent=2)

@app.route('/ambition_dashboard')
def dashboard():
    goals = load_goals()
    return render_template('ambition_dashboard.html', goals=goals)

@app.route('/api/goals', methods=['GET','POST','PUT','DELETE'])
def goals():
    if request.method == 'GET':
        return jsonify(load_goals())
    data = request.get_json()
    goals = load_goals()
    if request.method == 'POST':
        goals.append(data)
    elif request.method == 'PUT':
        # update by id
        for i,g in enumerate(goals):
            if g.get('id') == data.get('id'):
                goals[i] = data
    elif request.method == 'DELETE':
        goals = [g for g in goals if g.get('id') != data.get('id')]
    save_goals(goals)
    return jsonify(goals)
