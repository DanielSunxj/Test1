---
name: project-intake
description: >
  Create a new project entry in key milestone.md.
  当用户提到以下场景时触发此 skill：
  - "新建一个项目"
  - "加一个项目"
  - "注册一个新项目"
  - "add a new project"
  - "create project entry"
---

# Project Intake

Create a new project entry in `key milestone.md`.

## Target File

`key milestone.md` — project status and review source of truth.

## Format

Each project entry must follow this format under the correct H2 category:

```markdown
### Project Name (Owner)

#### Milestones
- [Go live] YYYY-MM-DD: Go live

#### Status
- status: Green
- summary: New project.
- this_week: TBD
- next_week: TBD
- current_phase: Planning
- next_milestone: TBD
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No
- last_updated: YYYY-MM-DD
```

## Execution Steps

### Step 1: Clarify with user

Ask for:
- Project name (required)
- Owner (required)
- Collaborating teams / category (optional, default last category)
- First milestone (optional, can add later)

### Step 2: Read `key milestone.md`

Find the correct H2 category section. If no category matches, ask the user which category to use.

### Step 3: Show change plan

Show the user the exact entry that will be added, wait for confirmation.

### Step 4: Insert entry

Use Edit tool to insert the new H3 entry (with `#### Milestones` and `#### Status` sections) at the correct position within the category.

### Step 5: Verify

Read the modified file to confirm the entry was inserted correctly.

### Step 6: Git commit and push

验证通过后，提交并推送变更：

```bash
git add "key milestone.md" && git commit -m "$(cat <<'EOF'
add new project: <project name>
EOF
)" && git push
```

- `<project name>` 替换为新项目的名称
- 如果 push 失败（如网络问题），告知用户手动 `git push`
