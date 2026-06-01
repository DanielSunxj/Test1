---
name: weekly-summary
description: >
  Generate the weekly staff call deck view (weekly-staff-call.html).
  当用户提到以下场景时触发此 skill：
  - "生成周报视图"
  - "weekly summary"
  - "show me the project overview"
  - "周会准备"
  - "update staff call"
---

# Weekly Summary

Generate KMAE Flywheel Weekly Staff Call Summary (`weekly-staff-call.html`) from `key milestone.md`.

## Target Files

- Source: `key milestone.md` (single source of truth)
- Template: `.claude/skills/weekly-summary/templates/staff-call-template.html`
- Output: `weekly-staff-call.html`

## Execution Steps

### Step 1: Generate staff call deck

```bash
python3 .claude/skills/weekly-summary/scripts/generate_staff_call.py "key milestone.md" weekly-staff-call.html
```

### Step 2: Report results

Show the user:
- Total projects counted
- Status distribution (Green/Yellow/Red)
- Number of categories

### Step 3: Open in browser

The staff call deck can be opened directly at `weekly-staff-call.html`.

### Step 4: Git commit and push

更新完成后，提交并推送变更：

```bash
git add "weekly-staff-call.html" && git commit -m "$(cat <<'EOF'
update weekly-staff-call.html weekly summary
EOF
)" && git push
```

- 如果 push 失败（如网络问题），告知用户手动 `git push`
