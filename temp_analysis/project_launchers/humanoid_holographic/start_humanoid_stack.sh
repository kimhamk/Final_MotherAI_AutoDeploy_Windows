
#!/bin/bash
set -e
# Activate environment if exists
if [ -d "venv" ]; then
  source venv/bin/activate
else
  python3 -m venv venv
  source venv/bin/activate
  pip install flask pyttsx3
  # whisper optional: pip install -U openai-whisper
fi

# Start MotherAI API
nohup python mother_api/app.py &> motherai.log &

# Start edge agent (simulated)
nohup python edge_agent/edge_agent.py &> edge_agent.log &

# Start a simple HTTP server for avatar (serving avatar.html)
nohup python -m http.server 8001 &> avatar_http.log &

echo "Stack démarrée. MotherAI API sur http://localhost:5000, Avatar sur http://localhost:8001/avatar.html"
