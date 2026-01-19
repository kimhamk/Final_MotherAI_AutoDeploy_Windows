
#!/usr/bin/env bash
set -euo pipefail

# 1) create venv if missing
if [ ! -d "venv" ]; then
  python -m venv venv
fi

# 2) activate
if [ -f "venv/bin/activate" ]; then
  source venv/bin/activate
elif [ -f "venv/Scripts/activate" ]; then
  # Windows Git Bash
  source venv/Scripts/activate
fi

# 3) upgrade pip & install deps
python -m pip install -U pip wheel
pip install -r requirements.txt

# 4) run
export PYTHONPATH=".:legacy:${PYTHONPATH:-}"
python mother_dashboard/app.py
