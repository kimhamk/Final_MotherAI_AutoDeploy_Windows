
#!/bin/bash
if [ -z "$1" ]; then
  echo "Usage: ./oneclick_dezip.sh archive.zip"
  exit 1
fi
unzip -o "$1"
