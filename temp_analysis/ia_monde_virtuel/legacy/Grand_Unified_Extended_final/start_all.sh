
#!/bin/bash
set -e
# Activate environment if exists
if [ -f venv/bin/activate ]; then
  source venv/bin/activate
else
  python3 -m venv venv
  source venv/bin/activate
  pip install flask flask_socketio flask_cors sklearn
fi

echo "[Start] Launching components..."
nohup python web_interface/app.py &> web_interface.log &
nohup python audit_ui/audit_app.py &> audit_ui.log &
nohup python fine_tuning/continuous_finetune.py &> finetune.log &
# If mini universe has separate entry, run it
if [ -f mini_universe/universe.py ]; then
  nohup python -c "from mini_universe.universe import Universe; u=Universe(); import time
  while True:
    u.step()
    time.sleep(1)" &> universe.log &
fi
echo "[Start] Running oversight example"
nohup python - <<'PY'
from mother_ai.oversight import MotherAI
m=MotherAI()
# create society and register a dummy agent
m.register_agent('agent001','FirstSociety','leader')
pid=m.propose_project('FirstSociety','BuildBridge','Create a bridge', 'agent001')
m.project_manager.complete_project(pid)
m.evaluate_and_integrate()
PY
&> oversight.log &
echo "All services started. Check logs: web_interface.log, audit_ui.log, finetune.log, universe.log, oversight.log"
