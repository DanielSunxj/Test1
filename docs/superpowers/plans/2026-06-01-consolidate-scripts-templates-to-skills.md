# Consolidate scripts/templates into weekly-summary skill — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move root-level `scripts/` and `templates/` into `.claude/skills/weekly-summary/`, making the skill self-contained like `timeline-render` already is.

**Architecture:** File migration + path fix. Four files move from project root into the skill directory. Internal paths in two scripts get updated. External references in tests, README, and SKILL.md get updated. Root `scripts/` and `templates/` directories are deleted.

**Tech Stack:** Python 3, pytest

---

### Task 1: Move files into skill directory

**Files:**
- Create: `.claude/skills/weekly-summary/scripts/` (directory)
- Create: `.claude/skills/weekly-summary/templates/` (directory)
- Move: `scripts/generate_cockpit.py` → `.claude/skills/weekly-summary/scripts/generate_cockpit.py`
- Move: `scripts/generate_staff_call.py` → `.claude/skills/weekly-summary/scripts/generate_staff_call.py`
- Move: `templates/cockpit_template.html` → `.claude/skills/weekly-summary/templates/cockpit_template.html`
- Move: `templates/staff-call-template.html` → `.claude/skills/weekly-summary/templates/staff-call-template.html`

- [ ] **Step 1: Create directories and move files**

```bash
mkdir -p .claude/skills/weekly-summary/scripts .claude/skills/weekly-summary/templates
mv scripts/generate_cockpit.py .claude/skills/weekly-summary/scripts/generate_cockpit.py
mv scripts/generate_staff_call.py .claude/skills/weekly-summary/scripts/generate_staff_call.py
mv templates/cockpit_template.html .claude/skills/weekly-summary/templates/cockpit_template.html
mv templates/staff-call-template.html .claude/skills/weekly-summary/templates/staff-call-template.html
```

- [ ] **Step 2: Verify files are in new location**

```bash
ls .claude/skills/weekly-summary/scripts/ .claude/skills/weekly-summary/templates/
```

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/weekly-summary/scripts/ .claude/skills/weekly-summary/templates/ scripts/ templates/
git commit -m "$(cat <<'EOF'
move scripts and templates into weekly-summary skill directory
EOF
)"
```

---

### Task 2: Fix `generate_staff_call.py` internal paths

**Files:**
- Modify: `.claude/skills/weekly-summary/scripts/generate_staff_call.py:9-11`

The script uses `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` to compute `PROJECT_DIR`. After moving from `scripts/` to `.claude/skills/weekly-summary/scripts/`, the same expression would resolve to the skill directory, not the project root. Fix by computing `SKILL_DIR` and deriving `PROJECT_DIR` from it.

- [ ] **Step 1: Replace lines 9-11**

Old:
```python
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_PATH = os.path.join(PROJECT_DIR, "templates", "staff-call-template.html")
OUTPUT_PATH = os.path.join(PROJECT_DIR, "weekly-staff-call.html")
```

New:
```python
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(SKILL_DIR)))
TEMPLATE_PATH = os.path.join(SKILL_DIR, "templates", "staff-call-template.html")
OUTPUT_PATH = os.path.join(PROJECT_DIR, "weekly-staff-call.html")
```

- [ ] **Step 2: Verify the script can find its template**

```bash
python3 -c "
import os, sys
sys.path.insert(0, '.claude/skills/weekly-summary/scripts')
import generate_staff_call
print('TEMPLATE_PATH:', generate_staff_call.TEMPLATE_PATH)
print('exists:', os.path.exists(generate_staff_call.TEMPLATE_PATH))
"
```

Expected: `exists: True`

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/weekly-summary/scripts/generate_staff_call.py
git commit -m "$(cat <<'EOF'
fix generate_staff_call.py paths after moving to skill directory
EOF
)"
```

---

### Task 3: Update `conftest.py` for new scripts location

**Files:**
- Modify: `conftest.py`

The conftest currently adds the project root to `sys.path` so `scripts.generate_cockpit` is importable. After migration, the scripts live under `.claude/skills/weekly-summary/scripts/`.

- [ ] **Step 1: Update `conftest.py`**

Old:
```python
import sys
from pathlib import Path

# Add project root to sys.path so that `scripts` package is importable
sys.path.insert(0, str(Path(__file__).parent))
```

New:
```python
import sys
from pathlib import Path

# Add skill scripts dir to sys.path so generate_cockpit/generate_staff_call are importable
sys.path.insert(0, str(Path(__file__).parent / ".claude" / "skills" / "weekly-summary" / "scripts"))
```

- [ ] **Step 2: Verify import works**

```bash
python3 -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path('conftest.py').parent / '.claude' / 'skills' / 'weekly-summary' / 'scripts')); from generate_cockpit import normalize_project_title; print(normalize_project_title('Test (GL)'))"
```

Expected: `Test`

- [ ] **Step 3: Commit**

```bash
git add conftest.py
git commit -m "$(cat <<'EOF'
update conftest.py sys.path for new skill scripts location
EOF
)"
```

---

### Task 4: Update test import

**Files:**
- Modify: `tests/test_cockpit_parser.py:2`

- [ ] **Step 1: Update the import line**

Old:
```python
from scripts.generate_cockpit import normalize_project_title, parse_milestone_md, render_cockpit
```

New:
```python
from generate_cockpit import normalize_project_title, parse_milestone_md, render_cockpit
```

- [ ] **Step 2: Run tests to verify**

```bash
pytest tests/test_cockpit_parser.py -v
```

Expected: all 6 tests pass

- [ ] **Step 3: Commit**

```bash
git add tests/test_cockpit_parser.py
git commit -m "$(cat <<'EOF'
update test import path after scripts migration
EOF
)"
```

---

### Task 5: Update `weekly-summary/SKILL.md`

**Files:**
- Modify: `.claude/skills/weekly-summary/SKILL.md`

Two changes: (a) fix paths to use skill-local scripts/templates, (b) add cockpit generation step.

- [ ] **Step 1: Rewrite SKILL.md**

Replace entire file content:

```markdown
---
name: weekly-summary
description: >
  Generate the weekly staff call deck view (weekly-staff-call.html) and project cockpit (project-cockpit.html).
  当用户提到以下场景时触发此 skill：
  - "生成周报视图"
  - "weekly summary"
  - "open cockpit"
  - "show me the project overview"
  - "周会准备"
  - "update cockpit page"
  - "update staff call"
---

# Weekly Summary

Generate KMAE Flywheel Weekly Staff Call Summary (`weekly-staff-call.html`) and Project Cockpit (`project-cockpit.html`) from `key milestone.md`.

## Target Files

- Source: `key milestone.md` (single source of truth)
- Staff call template: `.claude/skills/weekly-summary/templates/staff-call-template.html`
- Cockpit template: `.claude/skills/weekly-summary/templates/cockpit_template.html`
- Output 1: `weekly-staff-call.html`
- Output 2: `project-cockpit.html`

## Execution Steps

### Step 1: Generate staff call deck

```bash
python3 .claude/skills/weekly-summary/scripts/generate_staff_call.py "key milestone.md" weekly-staff-call.html
```

### Step 2: Generate project cockpit

```bash
python3 .claude/skills/weekly-summary/scripts/generate_cockpit.py "key milestone.md" project-cockpit.html
```

### Step 3: Report results

Show the user:
- Total projects counted
- Status distribution (Green/Yellow/Red)
- Number of categories

### Step 4: Open in browser

Both outputs can be opened directly:
- `weekly-staff-call.html` — staff call deck
- `project-cockpit.html` — project management cockpit

### Step 5: Git commit and push

更新完成后，提交并推送变更：

```bash
git add "weekly-staff-call.html" "project-cockpit.html" && git commit -m "$(cat <<'EOF'
update weekly-staff-call.html and project-cockpit.html
EOF
)" && git push
```

- 如果 push 失败（如网络问题），告知用户手动 `git push`
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/weekly-summary/SKILL.md
git commit -m "$(cat <<'EOF'
update weekly-summary SKILL.md: fix paths, add cockpit generation step
EOF
)"
```

---

### Task 6: Update `README.md`

**Files:**
- Modify: `README.md:117`

- [ ] **Step 1: Update the cockpit generation command**

Old:
```
python scripts/generate_cockpit.py project-cockpit.md "key milestone.md" project-cockpit.html
```

New:
```
python .claude/skills/weekly-summary/scripts/generate_cockpit.py "key milestone.md" project-cockpit.html
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "$(cat <<'EOF'
update README.md script path after migration
EOF
)"
```

---

### Task 7: Delete empty root `scripts/` and `templates/`

- [ ] **Step 1: Remove the now-empty directories**

```bash
rm -rf scripts/ templates/
```

- [ ] **Step 2: Verify nothing is left**

```bash
ls -d scripts templates 2>&1
```

Expected: `ls: cannot access 'scripts': No such file or directory` and same for `templates`

- [ ] **Step 3: Commit**

```bash
git add scripts/ templates/
git commit -m "$(cat <<'EOF'
remove root-level scripts/ and templates/ directories
EOF
)"
```

---

### Task 8: Final verification

- [ ] **Step 1: Run full test suite**

```bash
pytest tests/ -v
```

Expected: all tests pass

- [ ] **Step 2: Verify staff call script runs end-to-end**

```bash
python3 .claude/skills/weekly-summary/scripts/generate_staff_call.py "key milestone.md" /tmp/test-staff-call.html
```

Expected: prints project stats, creates output file

- [ ] **Step 3: Verify cockpit script runs end-to-end**

```bash
python3 .claude/skills/weekly-summary/scripts/generate_cockpit.py "key milestone.md" /tmp/test-cockpit.html
```

Expected: prints "Generated:", creates output file

- [ ] **Step 4: Commit if any fixes were needed**

Only if the verification steps required changes.
