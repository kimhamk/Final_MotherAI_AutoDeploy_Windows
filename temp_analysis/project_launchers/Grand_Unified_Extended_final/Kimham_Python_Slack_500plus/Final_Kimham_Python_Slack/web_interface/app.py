from flask import Flask, jsonify, render_template
from mini_universe.universe import Universe
from core.rule_engine import load_rules
app=Flask(__name__, template_folder='templates', static_folder='static')
uni=Universe()
@app.route('/webgl')
def webgl():
    return render_template('webgl.html')
@app.route('/api/agents')
def agents():
    uni.step()
    return jsonify(uni.snapshot())
@app.route('/audit')
def audit():
    rules=load_rules()
    return jsonify({'rules':rules,'last_snapshot':uni.snapshot()[-1] if uni.snapshot() else []})
if __name__=='__main__':
    app.run(port=5002)
