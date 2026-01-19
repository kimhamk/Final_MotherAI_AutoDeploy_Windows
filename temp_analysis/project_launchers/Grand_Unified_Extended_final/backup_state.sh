#!/bin/bash
set -e
TIMESTAMP=$(date -u +"%Y%m%dT%H%M%SZ")
BACKUP_DIR="backups/backup_$TIMESTAMP"
mkdir -p "$BACKUP_DIR"
# list of directories to snapshot
for d in mini_universe nano_society web_interface core; do
  if [ -d "$d" ]; then
    cp -r "$d" "$BACKUP_DIR/"
  fi
done
# include approvals and suggestions
for f in approvals pr_workflow fine_tuning learning_pipeline; do
  if [ -e "$f" ]; then
    cp -r "$f" "$BACKUP_DIR/" || true
  fi
done
# compress logs
mkdir -p "$BACKUP_DIR/logs"
for log in *.log server_universe.log web_interface.log audit_ui.log finetune.log patch_history.log; do
  if [ -f "$log" ]; then
    cp "$log" "$BACKUP_DIR/logs/"
  fi
done
# create archive
ARCHIVE_NAME="backup_$TIMESTAMP.tar.gz"
tar -czf "$ARCHIVE_NAME" -C "backups" "backup_$TIMESTAMP"
echo "Backup created: backups/$ARCHIVE_NAME"
