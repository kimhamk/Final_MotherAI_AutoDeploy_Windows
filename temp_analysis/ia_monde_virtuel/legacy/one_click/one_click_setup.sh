
#!/bin/bash
set -e
echo "=== One-click setup and launch for Kimham Superbrain ==="

# Create virtual environment
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi
source venv/bin/activate

# Upgrade pip and install requirements
pip install --upgrade pip
if [ -f requirements.txt ]; then
  pip install -r requirements.txt || true
fi

# Install extra dependencies for quantum/nano society view
pip install flask flask_socketio pyttsx3 textblob faiss-cpu future numpy matplotlib

# Create placeholder .env if missing
if [ ! -f .env ]; then
  cat <<EOF > .env
LLM_API_URL=
LLM_API_KEY=
YOUTUBE_API_KEY=
FRED_API_KEY=
DOMAIN=localhost
EMAIL=you@example.com
EOF
fi

# Start enhanced dashboard
echo "[*] Starting enhanced dashboard..."
nohup python digital_brain/enhanced_dashboard.py > enhanced_dashboard.log 2>&1 &

# Start dynamic alert engine
echo "[*] Starting dynamic alerts..."
nohup python adaptive_core/dynamic_alerts.py > dynamic_alerts.log 2>&1 &

# Start ambition dashboard
echo "[*] Starting ambition dashboard..."
nohup python digital_brain/ambition_dashboard.py > ambition_dashboard.log 2>&1 &

# Start real-time awareness aggregator if exists
if [ -f global_awareness/real_time_aggregator.py ]; then
  echo "[*] Starting global awareness aggregator..."
  nohup python global_awareness/real_time_aggregator.py > global_awareness.log 2>&1 &
fi

# Start quantum core stub
if [ -f virtual_quantum_core/virtual_quantum_core.py ]; then
  echo "[*] Starting virtual quantum core..."
  nohup python virtual_quantum_core/virtual_quantum_core.py > quantum_core.log 2>&1 &
fi

# Start nano agents outside mini-universe
if [ -f virtual_quantum_core/quantum_agent_manager.py ]; then
  echo "[*] Starting quantum agent manager..."
  nohup python virtual_quantum_core/quantum_agent_manager.py > agent_manager.log 2>&1 &
fi

# Serve nano society close-up view
echo "[*] Launching mini-universe close-up view server on port 8090..."
pushd nano_society_view > /dev/null 2>&1 || true
nohup python -m http.server 8090 > closeup_view.log 2>&1 &
popd > /dev/null 2>&1

echo "One-click launch complete. Access:"
echo "Enhanced Dashboard: http://localhost:6080"
echo "Ambition Dashboard: http://localhost:5000/ambition_dashboard"
echo "Nano society close-up: http://localhost:8090/closeup.html"
