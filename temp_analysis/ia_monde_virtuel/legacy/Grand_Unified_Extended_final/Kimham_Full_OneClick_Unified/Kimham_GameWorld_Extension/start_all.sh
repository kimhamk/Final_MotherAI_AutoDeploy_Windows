
#!/bin/bash
set -e
# One-shot start for full environment: local dev/production (without requiring Slack)
VENV=venv
PYTHON=python3

if [ ! -d "$VENV" ]; then
  echo "[*] Creating venv"
  $PYTHON -m venv $VENV
fi
source $VENV/bin/activate

echo "[*] Installing required packages"
pip install --upgrade pip
pip install flask flask_socketio flask_cors sklearn

# Start core services
echo "[*] Starting mini-universe server"
nohup $VENV/bin/python server/app.py > server.log 2>&1 &

echo "[*] Starting audit & lineage UI"
nohup $VENV/bin/python audit_ui/audit_app.py > audit_ui.log 2>&1 &

echo "[*] Starting auto-update pipeline"
nohup ./auto_update_pipeline.sh > update_pipeline.log 2>&1 &

echo "[*] All services started."
echo "View WebGL world at http://localhost:5002/webgl"
echo "Audit UI at http://localhost:5002/ (if proxied) or open audit_ui separately"
echo "Check logs: server.log, audit_ui.log, update_pipeline.log"
