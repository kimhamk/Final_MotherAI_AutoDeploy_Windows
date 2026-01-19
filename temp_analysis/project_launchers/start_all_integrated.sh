#!/bin/bash
# One-click launch for entire Kimham Mega Unified stack including:
# - MotherAI Dashboard / API
# - Voice module
# - Humanoid/Holographic stack (edge agent, avatar)
# - Mini-universe, nano-societies, audit & lineage if present
# - Security & self-update pipeline
set -e

# Activate or create venv
if [ -d "venv" ]; then
  source venv/bin/activate
else
  python3 -m venv venv
  source venv/bin/activate
fi

# Install common requirements if not already
pip install --upgrade pip
REQS=""
if [ -f requirements.txt ]; then
  REQS="requirements.txt"
elif [ -f "requirements-base.txt" ]; then
  REQS="requirements-base.txt"
fi
if [ -n "$REQS" ]; then
  pip install -r "$REQS"
fi
# install extras for voice and web if needed
pip install flask pyttsx3 flask_socketio flask_cors

# Launch components in background with logging
echo "[*] Starting MotherAI API / Dashboard"
if [ -f mother_api/app.py ]; then
  nohup python mother_api/app.py &> logs/motherai.log &
fi

echo "[*] Starting voice agent (embedded in MotherAI if used)"
# voice handled by mother_api usually

echo "[*] Starting edge agent"
if [ -f edge_agent/edge_agent.py ]; then
  nohup python edge_agent/edge_agent.py &> logs/edge_agent.log &
fi

echo "[*] Starting avatar web interface"
# serve avatar via simple HTTP if not behind other server
if [ -f avatar_web/avatar.html ]; then
  pushd avatar_web > /dev/null
  nohup python -m http.server 8001 &> ../logs/avatar_http.log &
  popd > /dev/null
fi

echo "[*] Starting audit & lineage dashboard if present"
if [ -f audit_ui/audit_app.py ]; then
  nohup python audit_ui/audit_app.py &> logs/audit_ui.log &
fi

echo "[*] Starting fine-tuning loop if present"
if [ -f fine_tuning/continuous_finetune.py ]; then
  nohup python fine_tuning/continuous_finetune.py &> logs/finetune.log &
fi

echo "[*] Starting security extension components if available"
if [ -d security_voice_extension ]; then
  # placeholder for MFA or logging monitors
  echo "[*] Security extension directory present"
fi

echo "[*] All background services started. Check logs/ for outputs."
echo "Avatar at http://localhost:8001/avatar.html"
echo "MotherAI API at http://localhost:5000"
echo "Audit UI at http://localhost:5010 (if available)"
