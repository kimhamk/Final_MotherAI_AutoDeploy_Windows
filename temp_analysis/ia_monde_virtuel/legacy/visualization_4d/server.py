
from flask import Flask, jsonify, send_from_directory, request
import os, json, time

app=Flask(__name__, static_folder='.')

# Mock data endpoint
@app.route("/data")
def data():
    # This would compile history of prompts/deals with timestamps.
    # Example structure
    items = [
        {"id":"p1","type":"prompt","score":0.8,"timestamp": time.time()-300, "label":"Launch Product"},
        {"id":"d1","type":"deal","score":0.9,"timestamp": time.time()-200, "label":"Discount Tool"},
        {"id":"p2","type":"prompt","score":0.6,"timestamp": time.time()-100, "label":"Improve Feature"},
    ]
    return jsonify(items)

@app.route("/")
def index():
    return send_from_directory('.', 'index.html')

if __name__=="__main__":
    app.run(port=6070, host='0.0.0.0')
