
#!/bin/bash
ts=$(date +%s)
mkdir -p backups
python - <<'PY'
import json, os, time
from mini_universe.universe import Universe
u=Universe()
# snapshot current (simplistic)
state={'agents': u.snapshot(5), 'projects': u.project_status() if hasattr(u,'project_status') else {}, 'societies': u.society_info() if hasattr(u,'society_info') else {}}
with open(f'backups/backup_{ts}.json','w') as f:
    json.dump(state,f, indent=2)
print('backup saved')
PY
