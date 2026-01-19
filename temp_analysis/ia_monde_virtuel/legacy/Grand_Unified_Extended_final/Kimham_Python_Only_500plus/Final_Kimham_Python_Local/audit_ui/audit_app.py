from flask import Flask, jsonify, request
import os, json
app=Flask(__name__)
@app.route('/pending')
def pending():
    # stub for pending suggestions
    return jsonify([{'id':'suggestion1','status':'waiting'}])
@app.route('/approve/<id>', methods=['POST'])
def approve(id):
    # create approval file
    os.makedirs('approvals/pr_approvals', exist_ok=True)
    with open(f'approvals/pr_approvals/{id}.approved','w') as f:
        f.write('approved_by=owner')
    return jsonify({'approved':id})
if __name__=='__main__':
    app.run(port=5010)
