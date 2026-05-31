#!/usr/bin/env bash
# Render milestone form HTML from JSON data
# Usage: render-milestone.sh <screen_dir> [--batch] <json_data>
#
# Without --batch: renders single-project form (milestone-form.html)
# With --batch: renders all-project wizard (milestone-batch.html)

BATCH_MODE=false
SCREEN_DIR=""
JSON_DATA=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --batch) BATCH_MODE=true; shift ;;
    *)
      if [[ -z "$SCREEN_DIR" ]]; then
        SCREEN_DIR="$1"
      elif [[ -z "$JSON_DATA" ]]; then
        JSON_DATA="$1"
      fi
      shift ;;
  esac
done

if [[ -z "$SCREEN_DIR" || -z "$JSON_DATA" ]]; then
  echo "Usage: render-milestone.sh <screen_dir> [--batch] <json_data>"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if [[ "$BATCH_MODE" == "true" ]]; then
  TEMPLATE="$SCRIPT_DIR/milestone-batch.html"
else
  TEMPLATE="$SCRIPT_DIR/milestone-form.html"
fi

FILE="milestones-$(date +%s).html"

python3 -c "
import sys
with open(sys.argv[1]) as f:
    html = f.read()
html = html.replace('__DATA__', sys.argv[2])
with open(sys.argv[3], 'w') as f:
    f.write(html)
" "$TEMPLATE" "$JSON_DATA" "$SCREEN_DIR/$FILE"

echo "{\"type\":\"rendered\",\"file\":\"$FILE\",\"screen_dir\":\"$SCREEN_DIR\"}"
