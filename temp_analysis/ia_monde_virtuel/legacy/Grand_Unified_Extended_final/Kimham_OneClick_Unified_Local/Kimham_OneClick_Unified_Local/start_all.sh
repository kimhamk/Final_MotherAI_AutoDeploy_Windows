
#!/bin/bash
set -e
# One-shot start: creates venv, installs, and launches components for local unified environment.

# environment
VENV=venv
PYTHON=python3

if [ ! -d "$VENV" ]; then
  echo "[*] Setting up virtualenv"
  $PYTHON -m venv $VENV
fi
source $VENV/bin/activate

echo "[*] Installing dependencies"
pip install --upgrade pip
pip install flask flask_socketio flask_cors sklearn

# Start processes: server, audit_ui, auto-update pipeline
echo "[*] Launching server (mini-universe + evolver + reconstructor) in background"
nohup $VENV/bin/python server/app.py > server.log 2>&1 &

echo "[*] Launching audit UI in background"
nohup $VENV/bin/python audit_ui/audit_app.py > audit_ui.log 2>&1 &

echo "[*] Launching auto-update pipeline in background"
nohup ./auto_update_pipeline.sh > update_pipeline.log 2>&1 &

echo "[*] All components started."
echo " - WebGL interface: http://localhost:5002/webgl"
echo " - Audit UI: http://localhost:5002/ (assuming it's proxied or run separately at port 5000 if modified)"
echo "Check logs: server.log, audit_ui.log, update_pipeline.log"
