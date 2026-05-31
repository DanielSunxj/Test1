---
name: project-intake
description: >
  Create a new project entry in project-cockpit.md.
  当用户提到以下场景时触发此 skill：
  - "新建一个项目"
  - "加一个项目到 cockpit"
  - "注册一个新项目"
  - "add a new project"
  - "create project entry"
---

# Project Intake

Create a new project entry in `project-cockpit.md`.

## Target File

`project-cockpit.md` — project status and review source of truth.

## Format

Each project entry must follow this format under the correct H2 category:

```markdown
### Project Name
- owner: Name
- collaborating_teams: Team1, Team2
- status: Green
- last_updated: YYYY-MM-DD
- summary: One-line summary of current status.
- this_week: What was done this week.
- next_week: What will be done next week.
- current_phase: Planning | Build | Delivery
- next_milestone: Milestone Name | YYYY-MM-DD
- top_risk: Risk description or None
- dependency: Dependency description or None
- support_needed: Support needed or None
- confidence: High | Medium | Low
- weekly_review: Yes | No
```

## Execution Steps

### Step 1: Clarify with user

Ask for:
- Project name (required)
- Owner (required)
- Collaborating teams (optional)
- Current phase (default: Planning)
- First milestone (optional, can add later)

### Step 2: Read `project-cockpit.md`

Find the correct H2 category section. If no category matches, ask the user which category to use.

### Step 3: Show change plan

Show the user the exact entry that will be added, wait for confirmation.

### Step 4: Insert entry

Use Edit tool to insert the new H3 entry at the correct position within the category.

### Step 5: Verify

Read the modified file to confirm the entry was inserted correctly.
