#!/bin/bash
set -e
source venv/bin/activate 2>/dev/null || python3 -m venv venv && source venv/bin/activate
pip install flask flask_socketio flask_cors
echo 'Starting universe, audit UI, fine-tuning in background...'
nohup python mini_universe/universe.py &> server_universe.log &
nohup python web_interface/app.py &> web_interface.log &
nohup python audit_ui/audit_app.py &> audit_ui.log &
nohup python fine_tuning/continuous_finetune.py &> finetune.log &
echo 'All started. WebGL at http://localhost:5002/webgl, audit UI at http://localhost:5010'
