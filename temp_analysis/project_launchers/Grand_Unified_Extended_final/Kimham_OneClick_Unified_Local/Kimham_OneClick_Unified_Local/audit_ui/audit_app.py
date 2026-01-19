
from flask import Flask, render_template, request, redirect, url_for, jsonify
import os, json, hashlib, time

app = Flask(__name__, template_folder='templates')

SUGGESTION_FILE = 'learning_pipeline/meta_suggestion.json'
APPROVAL_DIR = 'approvals/pr_approvals'
PATCH_HISTORY = 'patch_history.log'

def compute_pr_id(suggestion_content):
    # Use sha256 of suggestion JSON as ID
    return hashlib.sha256(json.dumps(suggestion_content, sort_keys=True).encode()).hexdigest()

@app.route('/')
def index():
    suggestion = {}
    if os.path.exists(SUGGESTION_FILE):
        with open(SUGGESTION_FILE) as f:
            suggestion = json.load(f)
    pr_id = compute_pr_id(suggestion) if suggestion else None
    approved = False
    if pr_id and os.path.exists(os.path.join(APPROVAL_DIR, f"{pr_id}.approved")):
        approved = True
    history = []
    if os.path.exists(PATCH_HISTORY):
        with open(PATCH_HISTORY) as f:
            history = f.read().splitlines()[-50:]
    return render_template('audit.html', suggestion=suggestion, pr_id=pr_id, approved=approved, history=history)

@app.route('/approve', methods=['POST'])
def approve():
    if not os.path.exists(SUGGESTION_FILE):
        return "No suggestion", 400
    with open(SUGGESTION_FILE) as f:
        suggestion = json.load(f)
    pr_id = compute_pr_id(suggestion)
    os.makedirs(APPROVAL_DIR, exist_ok=True)
    approval_path = os.path.join(APPROVAL_DIR, f"{pr_id}.approved")
    with open(approval_path, 'w') as f:
        f.write(f"approved_by=sovereign\n")
        f.write(f"timestamp={time.time()}\n")
    return redirect(url_for('index'))

@app.route('/history')
def history():
    if os.path.exists(PATCH_HISTORY):
        with open(PATCH_HISTORY) as f:
            lines = f.read().splitlines()
    else:
        lines = []
    return jsonify(lines)
