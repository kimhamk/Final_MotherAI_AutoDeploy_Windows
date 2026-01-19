from flask import Flask, request, jsonify
import os, hmac, hashlib
app=Flask(__name__)
SECRET=os.environ.get('SLACK_SIGNING_SECRET','change_me')
@app.route('/slack/events', methods=['POST'])
def events():
    # very simplified stub: approve any /approve command
    data=request.form
    text=data.get('text','')
    suggestion_id=text.strip()
    os.makedirs('approvals/pr_approvals', exist_ok=True)
    with open(f'approvals/pr_approvals/{suggestion_id}.approved','w') as f:
        f.write('approved_by=slack\n')
    return jsonify({'status':'approved', 'id':suggestion_id})
if __name__=='__main__':
    app.run(port=5050)
