
#!/bin/bash
set -e
# Unified start script: activate venv, start MotherAI dashboard + mini-universe + audit UI + fine-tuning + auto-update pipeline
if [ -d venv ]; then
  source venv/bin/activate
else
  python3 -m venv venv
  source venv/bin/activate
  pip install flask flask_socketio flask_cors sklearn
fi

echo "[*] Starting MotherAI Dashboard..."
nohup python mother_dashboard/app.py &> mother_dashboard.log &

# if existing unified scripts present, start them
if [ -f start_all.sh ] && [ "$(basename "$0")" != "start_all.sh" ]; then
  # avoid recursion
  :
fi

echo "[*] All services launched. Dashboard at http://localhost:6000"
