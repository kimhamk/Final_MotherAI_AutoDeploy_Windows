
from flask import Flask, render_template, request, jsonify
import os, json, time
app=Flask(__name__, template_folder='templates')
# Simplified MotherAI interface

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/agents')
def agents():
    # return stub list of agents and their projects
    return jsonify({'agents':[{'id':'a1','status':'active','projects':['proj1']}], 'timestamp':time.time()})

@app.route('/api/incident')
def incident():
    return jsonify({'playbook':['unauthorized_access','data_exfiltration']})

@app.route('/chat', methods=['POST'])
def chat():
    data=request.json
    msg=data.get('message')
    # simple echo for demo
    return jsonify({'response':f"MotherAI heard: {msg}"})

if __name__=='__main__':
    app.run(port=6000)
