
#!/bin/bash
set -e
APPROVAL_DIR="approvals/pr_approvals"
SUGGESTION_FILE="learning_pipeline/meta_suggestion.json"
LOGFILE="update_pipeline.log"
CORE_PATCH_LOG="patch_history.log"

mkdir -p "$APPROVAL_DIR"

echo "$(date -u) : Starting auto-update pipeline" >> "$LOGFILE"
while true; do
  if [ -f "$SUGGESTION_FILE" ]; then
    suggestion=$(cat "$SUGGESTION_FILE")
    pr_id=$(echo "$suggestion" | sha256sum | cut -d' ' -f1)
    approved_file="$APPROVAL_DIR/${pr_id}.approved"

    if [ ! -f "$approved_file" ]; then
      echo "$(date -u) : Suggestion $pr_id pending approval" >> "$LOGFILE"
    else
      if [ ! -f "$CORE_PATCH_LOG" ] || ! grep -q "$pr_id" "$CORE_PATCH_LOG"; then
        echo "$(date -u) : Applying approved suggestion $pr_id" >> "$LOGFILE"
        echo "$(date -u) : Applied suggestion $pr_id -> $suggestion" >> "$CORE_PATCH_LOG"
        mv "$SUGGESTION_FILE" "${SUGGESTION_FILE}.applied_$(date +%s)"
      fi
    fi
  fi
  sleep 20
done
