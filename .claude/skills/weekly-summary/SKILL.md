---
name: weekly-summary
description: >
  Generate the weekly project review view (project-cockpit.html).
  当用户提到以下场景时触发此 skill：
  - "生成周报视图"
  - "weekly summary"
  - "open cockpit"
  - "show me the project overview"
  - "周会准备"
  - "update cockpit page"
---

# Weekly Summary

Generate the Project Cockpit weekly review page (`project-cockpit.html`).

## Target Files

- Source: `project-cockpit.md` + `key milestone.md`
- Output: `project-cockpit.html`

## Execution Steps

### Step 1: Read `project-cockpit.md`

Parse all projects and check for stale updates (>7 days since last_updated).

### Step 2: Read `key milestone.md`

Parse all projects and milestones.

### Step 3: Render cockpit

```bash
python scripts/generate_cockpit.py project-cockpit.md "key milestone.md" project-cockpit.html
```

### Step 4: Report results

Show the user:
- Total projects counted
- Status distribution (Green/Yellow/Red)
- Number of projects flagged for weekly review
- Any validation warnings (project name mismatches, missing summaries)

### Step 5: Open in browser

The cockpit page can be opened directly at `project-cockpit.html`.

## Output Example

```
Project Cockpit — Weekly Summary

- Total projects: 25
- Green: 18, Yellow: 6, Red: 1
- Weekly review: 6 projects
- Warnings: 0

Cockpit page generated: project-cockpit.html
```
