#!/bin/bash
echo "Verifying core components..."
missing=0
for item in mini_universe nano_society audit_ui web_interface core start_all.sh; do
  if [ ! -e "$item" ]; then
    echo "MISSING: $item"
    missing=$((missing+1))
  else
    echo "FOUND: $item"
  fi
done
if [ $missing -gt 0 ]; then
  echo "$missing items missing."
  exit 1
else
  echo "All core components present."
fi
