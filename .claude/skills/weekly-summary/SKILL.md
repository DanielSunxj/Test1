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
