#!/bin/bash
while true; do
  if [ -f learning_pipeline/meta_suggestion.json ]; then
    echo 'Found suggestion, awaiting manual approval via audit UI'
  fi
  sleep 20
done
