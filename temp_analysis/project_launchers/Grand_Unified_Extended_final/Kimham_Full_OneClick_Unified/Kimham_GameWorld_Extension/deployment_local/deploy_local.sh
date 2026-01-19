
#!/bin/bash
# Local python deployment for mini-universe gameworld with all modules
set -e
PROJECT=$(pwd)
python3 -m venv venv
source venv/bin/activate
pip install flask flask_socketio flask_cors sklearn
# Run server (includes simulation, evolver, reconstructor)
cd server
python app.py
