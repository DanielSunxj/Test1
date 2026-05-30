#!/usr/bin/env bash
# Render milestone form HTML from JSON data
# Usage: render-milestone.sh <screen_dir> <json_data>
#
# JSON format:
# {
#   "project": "Project Name (Owner)",
#   "existing": [{"type":"Go live","date":"2026-10-12","icon":"🚀"}],
#   "milestones": [{"type":"MVP Finish","icon":"🏆","source":"TBD"},{"type":"SIT","icon":"🧪","source":"missing"}]
# }

SCREEN_DIR="$1"
JSON_DATA="$2"

if [[ -z "$SCREEN_DIR" || -z "$JSON_DATA" ]]; then
  echo "Usage: render-milestone.sh <screen_dir> <json_data>"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TEMPLATE="$SCRIPT_DIR/milestone-form.html"

# Generate unique filename
FILE="milestones-$(date +%s).html"

# Use Python for reliable string replacement (sed breaks on JSON special chars)
python3 -c "
import sys
with open(sys.argv[1]) as f:
    html = f.read()
html = html.replace('__DATA__', sys.argv[2])
with open(sys.argv[3], 'w') as f:
    f.write(html)
" "$TEMPLATE" "$JSON_DATA" "$SCREEN_DIR/$FILE"

echo "{\"type\":\"rendered\",\"file\":\"$FILE\",\"screen_dir\":\"$SCREEN_DIR\"}"
