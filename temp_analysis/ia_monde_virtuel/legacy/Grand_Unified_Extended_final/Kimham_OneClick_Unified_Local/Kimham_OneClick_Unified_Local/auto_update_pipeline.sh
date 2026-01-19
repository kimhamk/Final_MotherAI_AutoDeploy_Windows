
#!/bin/bash
set -e
APPROVAL_DIR="approvals/pr_approvals"
LOGFILE="update_pipeline.log"
SUGGESTION_FILE="learning_pipeline/meta_suggestion.json"
CORE_PATCH_LOG="patch_history.log"

echo "$(date -u) : Pipeline démarré" >> "$LOGFILE"

while true; do
  if [ -f "$SUGGESTION_FILE" ]; then
    suggestion=$(cat "$SUGGESTION_FILE")
    pr_id=$(echo "$suggestion" | sha256sum | cut -d' ' -f1)
    approved_file="$APPROVAL_DIR/${pr_id}.approved"

    if [ ! -f "$approved_file" ]; then
      echo "$(date -u) : Suggestion $pr_id en attente d'approbation" >> "$LOGFILE"
    else
      echo "$(date -u) : Suggestion $pr_id approuvée, application" >> "$LOGFILE"
      # Simuler application: log
      echo "$(date -u) : Applied suggestion $pr_id -> $suggestion" >> "$CORE_PATCH_LOG"
      mv "$SUGGESTION_FILE" "${SUGGESTION_FILE}.applied_$(date +%s)" || true
    fi
  fi
  sleep 20
done
