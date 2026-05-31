#!/usr/bin/env bash
# Tests for render-milestone.sh
# Usage: bash tests/test-render.sh

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
RENDER="$SKILL_DIR/scripts/render-milestone.sh"

PASS=0
FAIL=0
TMPDIR=""

setup() {
  TMPDIR=$(mktemp -d)
  mkdir -p "$TMPDIR/content"
}

teardown() {
  rm -rf "$TMPDIR"
}

assert_eq() {
  local desc="$1" expected="$2" actual="$3"
  if [[ "$expected" == "$actual" ]]; then
    echo "  ✓ $desc"
    ((PASS++))
  else
    echo "  ✗ $desc"
    echo "    expected: $expected"
    echo "    actual:   $actual"
    ((FAIL++))
  fi
}

assert_contains() {
  local desc="$1" haystack="$2" needle="$3"
  if [[ "$haystack" == *"$needle"* ]]; then
    echo "  ✓ $desc"
    ((PASS++))
  else
    echo "  ✗ $desc"
    echo "    expected to contain: $needle"
    echo "    in: ${haystack:0:200}"
    ((FAIL++))
  fi
}

assert_file_exists() {
  local desc="$1" filepath="$2"
  if [[ -f "$filepath" ]]; then
    echo "  ✓ $desc"
    ((PASS++))
  else
    echo "  ✗ $desc"
    echo "    file not found: $filepath"
    ((FAIL++))
  fi
}

assert_file_contains() {
  local desc="$1" filepath="$2" needle="$3"
  local content
  content=$(cat "$filepath")
  assert_contains "$desc" "$content" "$needle"
}

# ========== Tests ==========

echo "=== Test 1: Fails with no arguments ==="
output=$(bash "$RENDER" 2>&1 || true)
assert_contains "exits with usage message" "$output" "Usage:"

echo ""
echo "=== Test 2: Fails with only screen_dir ==="
output=$(bash "$RENDER" "$TMPDIR/content" 2>&1 || true)
assert_contains "exits with usage message" "$output" "Usage:"

echo ""
echo "=== Test 3: Single-project mode uses milestone-form.html ==="
setup
JSON='{"project":"Test","existing":[],"milestones":[]}'
output=$(bash "$RENDER" "$TMPDIR/content" "$JSON")
FILE=$(echo "$output" | python3 -c "import sys,json; print(json.load(sys.stdin)['file'])")
assert_file_exists "HTML file created" "$TMPDIR/content/$FILE"
assert_file_contains "contains project title element" "$TMPDIR/content/$FILE" "project-title"
assert_file_contains "contains existing-list element" "$TMPDIR/content/$FILE" "existing-list"
teardown

echo ""
echo "=== Test 4: Batch mode uses milestone-batch.html ==="
setup
JSON='[{"name":"Test","existing":[],"milestones":[]}]'
output=$(bash "$RENDER" "$TMPDIR/content" --batch "$JSON")
FILE=$(echo "$output" | python3 -c "import sys,json; print(json.load(sys.stdin)['file'])")
assert_file_exists "HTML file created" "$TMPDIR/content/$FILE"
assert_file_contains "contains batch-data element" "$TMPDIR/content/$FILE" "batch-data"
assert_file_contains "contains progress-bar element" "$TMPDIR/content/$FILE" "progress-bar"
teardown

echo ""
echo "=== Test 5: Output is valid JSON ==="
setup
JSON='{"project":"Test","existing":[],"milestones":[]}'
output=$(bash "$RENDER" "$TMPDIR/content" "$JSON")
echo "$output" | python3 -c "import sys,json; json.load(sys.stdin)" 2>/dev/null
assert_eq "output is valid JSON" "0" "$?"
teardown

echo ""
echo "=== Test 6: Batch output is valid JSON ==="
setup
JSON='[{"name":"Test","existing":[],"milestones":[]}]'
output=$(bash "$RENDER" "$TMPDIR/content" --batch "$JSON")
echo "$output" | python3 -c "import sys,json; json.load(sys.stdin)" 2>/dev/null
assert_eq "batch output is valid JSON" "0" "$?"
teardown

echo ""
echo "=== Test 7: __DATA__ placeholder is replaced in single mode ==="
setup
JSON='{"project":"MyProject","existing":[],"milestones":[]}'
output=$(bash "$RENDER" "$TMPDIR/content" "$JSON")
FILE=$(echo "$output" | python3 -c "import sys,json; print(json.load(sys.stdin)['file'])")
assert_file_contains "JSON data embedded in HTML" "$TMPDIR/content/$FILE" "MyProject"
# Verify __DATA__ is NOT in the output (it should be replaced)
content=$(cat "$TMPDIR/content/$FILE")
if [[ "$content" == *"__DATA__"* ]]; then
  echo "  ✗ __DATA__ placeholder not replaced"
  ((FAIL++))
else
  echo "  ✓ __DATA__ placeholder replaced"
  ((PASS++))
fi
teardown

echo ""
echo "=== Test 8: __DATA__ placeholder is replaced in batch mode ==="
setup
JSON='[{"name":"BatchProject","existing":[],"milestones":[]}]'
output=$(bash "$RENDER" "$TMPDIR/content" --batch "$JSON")
FILE=$(echo "$output" | python3 -c "import sys,json; print(json.load(sys.stdin)['file'])")
assert_file_contains "batch JSON data embedded" "$TMPDIR/content/$FILE" "BatchProject"
content=$(cat "$TMPDIR/content/$FILE")
if [[ "$content" == *"__DATA__"* ]]; then
  echo "  ✗ __DATA__ placeholder not replaced in batch"
  ((FAIL++))
else
  echo "  ✓ __DATA__ placeholder replaced in batch"
  ((PASS++))
fi
teardown

echo ""
echo "=== Test 9: Multiple renders create unique files ==="
setup
JSON='{"project":"Test","existing":[],"milestones":[]}'
output1=$(bash "$RENDER" "$TMPDIR/content" "$JSON")
FILE1=$(echo "$output1" | python3 -c "import sys,json; print(json.load(sys.stdin)['file'])")
sleep 1
output2=$(bash "$RENDER" "$TMPDIR/content" "$JSON")
FILE2=$(echo "$output2" | python3 -c "import sys,json; print(json.load(sys.stdin)['file'])")
assert_eq "files have different names" "0" "$([[ "$FILE1" != "$FILE2" ]] && echo 0 || echo 1)"
assert_file_exists "first file exists" "$TMPDIR/content/$FILE1"
assert_file_exists "second file exists" "$TMPDIR/content/$FILE2"
teardown

echo ""
echo "=== Test 10: Batch mode with real milestone data ==="
setup
JSON='[
  {"name":"Project A (Alice)","existing":[{"type":"Go live","date":"2026-06-30","icon":"🚀"}],"milestones":[{"type":"SIT","icon":"🧪","source":"TBD"},{"type":"Req. lock","icon":"🔑","source":"missing"}]},
  {"name":"Project B (Bob)","existing":[{"type":"MVP Design","date":"2026-08-14","icon":"🎯"}],"milestones":[{"type":"UAT","icon":"✅","source":"missing"}]}
]'
output=$(bash "$RENDER" "$TMPDIR/content" --batch "$JSON")
FILE=$(echo "$output" | python3 -c "import sys,json; print(json.load(sys.stdin)['file'])")
assert_file_contains "contains Project A" "$TMPDIR/content/$FILE" "Project A"
assert_file_contains "contains Project B" "$TMPDIR/content/$FILE" "Project B"
assert_file_contains "contains milestone type SIT" "$TMPDIR/content/$FILE" "SIT"
assert_file_contains "contains milestone type UAT" "$TMPDIR/content/$FILE" "UAT"
teardown

# ========== Summary ==========

echo ""
echo "=============================="
echo "Results: $PASS passed, $FAIL failed"
echo "=============================="

if [[ $FAIL -gt 0 ]]; then
  exit 1
fi
