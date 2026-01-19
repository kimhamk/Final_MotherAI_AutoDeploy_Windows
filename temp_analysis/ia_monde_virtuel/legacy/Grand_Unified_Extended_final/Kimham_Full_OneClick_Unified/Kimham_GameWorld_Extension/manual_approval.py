
import os, hashlib, json, time
from flask import Flask, request, jsonify

app = Flask(__name__)
APPROVAL_DIR='approvals/pr_approvals'
SUGGESTION_FILE='learning_pipeline/meta_suggestion.json'

@app.route('/manual_approve', methods=['POST'])
def manual_approve():
    if not os.path.exists(SUGGESTION_FILE):
        return jsonify({'error':'no suggestion'}),400
    with open(SUGGESTION_FILE) as f:
        suggestion=json.load(f)
    pr_id=hashlib.sha256(json.dumps(suggestion).encode()).hexdigest().split()[0]
    os.makedirs(APPROVAL_DIR, exist_ok=True)
    with open(os.path.join(APPROVAL_DIR,f"{pr_id}.approved"),'w') as f:
        f.write(f"manual_approved_at={time.time()}\n")
    return jsonify({'approved':pr_id})

@app.route('/list_approvals')
def list_approvals():
    approvals=[]
    if os.path.isdir(APPROVAL_DIR):
        for f in os.listdir(APPROVAL_DIR):
            approvals.append(f)
    return jsonify({'approvals':approvals})

if __name__=='__main__':
    app.run(port=5011)
