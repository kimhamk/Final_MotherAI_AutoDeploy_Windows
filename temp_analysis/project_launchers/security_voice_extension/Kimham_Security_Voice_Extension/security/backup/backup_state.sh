
#!/bin/bash
# Encrypted backup stub using restic (assumes restic installed and repo initialized)
export RESTIC_REPOSITORY=/path/to/backuprepo
export RESTIC_PASSWORD='change_this_securely'

# initialize repo if not exists
if [ ! -d "$RESTIC_REPOSITORY" ]; then
    restic init
fi

# backup important directories
restic backup mini_universe core security web_interface mother_ai_dashboard

# prune old snapshots (keep last 7)
restic forget --keep-last 7 --prune

# verify
restic snapshots
