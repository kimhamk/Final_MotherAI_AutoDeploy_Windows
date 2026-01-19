#!/bin/bash
# One-click unzip of this archive. Usage: place this script next to Kimham_Grand_Unified_All.zip and run
ZIP_NAME=${1:-Kimham_Grand_Unified_All.zip}
DEST=${2:-Kimham_Grand_Unified_All_extracted}
mkdir -p "$DEST"
unzip -o "$ZIP_NAME" -d "$DEST"
echo "Extracted to $DEST"
