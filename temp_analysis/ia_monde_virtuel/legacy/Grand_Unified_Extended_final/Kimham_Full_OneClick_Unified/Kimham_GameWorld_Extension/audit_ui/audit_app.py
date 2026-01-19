
from flask import Flask, render_template, jsonify, request
import os, json, hashlib, time

app = Flask(__name__, template_folder='templates')
# show last applied patches and pending suggestions, allow manual approval

SUGGESTION_FILE='learning_pipeline/meta_suggestion.json'
PATCH_LOG='patch_history.log'
APPROVAL_DIR='approvals/pr_approvals'

@app.route('/')
def index():
    # read suggestions and patch log
    pending = {}
    if os.path.exists(SUGGESTION_FILE):
        with open(SUGGESTION_FILE) as f:
            suggestion=json.load(f)
        pr_id=hashlib.sha256(json.dumps(suggestion).encode()).hexdigest().split()[0]
        pending={'id': pr_id, 'suggestion': suggestion}
    applied=[]
    if os.path.exists(PATCH_LOG):
        with open(PATCH_LOG) as f:
            applied = [line.strip() for line in f.readlines() if line.strip()]
    return render_template('audit.html', pending=pending, applied=applied)

@app.route('/approve', methods=['POST'])
def approve():
    data=request.form
    pr_id=data.get('pr_id')
    if not pr_id:
        return "Missing pr_id", 400
    os.makedirs(APPROVAL_DIR, exist_ok=True)
    with open(os.path.join(APPROVAL_DIR, f"{pr_id}.approved"), 'w') as f:
        f.write(f"approved_at={time.time()}\n")
    return "Approved " + pr_id

@app.route('/status')
def status():
    result={}
    if os.path.exists(SUGGESTION_FILE):
        with open(SUGGESTION_FILE) as f:
            suggestion=json.load(f)
        pr_id=hashlib.sha256(json.dumps(suggestion).encode()).hexdigest().split()[0]
        result['pending']={'id': pr_id, 'suggestion': suggestion}
    if os.path.exists(PATCH_LOG):
        with open(PATCH_LOG) as f:
            result['applied']=[line.strip() for line in f.readlines() if line.strip()]
    return jsonify(result)

if __name__=='__main__':
    app.run(port=5010)
