---
name: project-status-update
description: >
  Update project status, summary, and weekly progress in key milestone.md.
  当用户提到以下场景时触发此 skill：
  - "更新项目状态"
  - "update project status"
  - "这个项目变黄了"
  - "更新本周进展"
  - "this week update"
  - "更新 cockpit"
---

# Project Status Update

Update project status, summary, this week, next week, and last updated in `key milestone.md`.

## Target File

`key milestone.md` — project status and review source of truth.

Status fields live under `#### Status` in each H3 project section.

## Updatable Fields

| Field | Values | Description |
|-------|--------|-------------|
| status | Green / Yellow / Red | Current project health |
| summary | Free text | One-line management judgment |
| this_week | Free text | What was done this week |
| next_week | Free text | What will be done next week |
| top_risk | Free text or None | Current top risk |
| dependency | Free text or None | External dependency |
| support_needed | Free text or None | What support is needed |
| current_phase | Planning / Build / Delivery | Current project phase |
| confidence | High / Medium / Low | Confidence level |
| weekly_review | Yes / No | Flag for weekly review |
| last_updated | YYYY-MM-DD | Auto-set to today |

## Execution Steps

### Step 1: Clarify with user

Ask for:
- Which project to update
- Which fields to change
- New values for each field

### Step 2: Read `key milestone.md`

Find the target project's `#### Status` section.

### Step 3: Show change plan

Show the diff (old → new) for each field. Wait for user confirmation.

### Step 4: Apply changes

Use Edit tool to modify the specific `- key: value` lines under `#### Status`.

### Step 5: Auto-update `last_updated`

Set `last_updated` to today's date.

### Step 6: Verify

Read the modified file to confirm changes are correct.

### Step 7: Git commit and push

验证通过后，提交并推送变更：

```bash
git add "key milestone.md" && git commit -m "$(cat <<'EOF'
update project status: <project name>
EOF
)" && git push
```

- `<project name>` 替换为本次更新的项目名称
- 如果 push 失败（如网络问题），告知用户手动 `git push`
