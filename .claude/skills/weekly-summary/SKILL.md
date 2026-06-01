---
name: weekly-summary
description: >
  Generate the weekly staff call deck view (weekly-staff-call.html).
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

Generate the KMAE Flywheel Weekly Staff Call Summary deck (`weekly-staff-call.html`).

## Target Files

- Source: `key milestone.md` (single source of truth)
- Template: `templates/staff-call-template.html`
- Output: `weekly-staff-call.html`

## Execution Steps

### Step 1: Render staff call deck

```bash
python3 scripts/generate_staff_call.py "key milestone.md" weekly-staff-call.html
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

## Output Example

```
Staff Call Deck — Weekly Summary

- Total projects: 23
- Green: 16, Yellow: 6, Red: 1
- Categories: 4

Staff call deck generated: weekly-staff-call.html
```
