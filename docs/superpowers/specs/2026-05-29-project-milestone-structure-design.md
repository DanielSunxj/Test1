# Design: Project-Based Milestone Structure

## Goal

Restructure `key milestone.md` from a flat list of milestones to a hierarchical model where a **project** contains multiple **milestones**. Update the `markdown-update` and `html-update` skills to support this new structure. The HTML gantt chart renders one row per project with multiple milestone markers on the same timeline.

## Current State

- Markdown: flat list of `- [里程碑][Type] date: name (owner)` under H2 categories
- HTML: one row per milestone, each with a single marker
- Some logical project groupings exist in Knowledge Agent (Super Agent, PD Guide, etc.) but are not explicitly represented

## New Data Model

```
Category (H2)
  └── Project (H3)
        └── Milestone (- [里程碑][Type] date: name)
```

## New Markdown Format

```markdown
# Key Milestones

## SSOT

### modularpd+支持消费 (Jinrui)
- [里程碑][Go live] 2026-06-30: Go live

### MBG 90%完成 (Theo+Jiayuan)
- [里程碑][Go live] 2026-07-30: Go live

### Super Agent (GL)
- [里程碑][Ontology MVP 5 Intent] 2026-06-15: MVP
- [里程碑][SIT] TBD: SIT
- [里程碑][UAT] 2026-09-16: UAT
- [里程碑][Go live] 2026-10-12: Go live
```

### Rules

- H2 = category (unchanged)
- H3 = project (new level). Format: `### Project Name (Owner)`
- Each `- [里程碑]...` line = one milestone within the project
- Every item must be under an H3 project — no standalone milestones
- Milestones under a project are sorted by date ascending

## Skill Changes

### markdown-update

Updated operations:

| Operation | Before | After |
|-----------|--------|-------|
| Add project | N/A | Insert H3 header + first milestone |
| Add milestone | Insert `- [里程碑]...` line | Find target H3, insert milestone under it |
| Modify milestone | Fuzzy match and edit | Same, scoped to project |
| Delete milestone | Remove line + sub-items | Remove line from under H3 |
| Delete project | N/A | Remove H3 and all its milestones |
| Move milestone | Move between categories | Move between projects (within or across categories) |

### html-update

**Parsing logic:**
1. Read H2 as category
2. Read H3 as project (collect project name and owner)
3. Collect all `- [里程碑]...` lines under each H3 as project milestones
4. H3 until next H3 or H2 defines the project scope

**Rendering logic:**
1. One `task-row` div per project
2. `task-name` shows the project name
3. `task-timeline` contains multiple `milestone-marker` + `milestone-label` pairs
4. Each marker positioned by its date using the existing percentage calculation
5. Same CSS classes, no new styles needed
6. Row height accommodates multiple labels (may need `min-height` or overlapping labels with offset)

**Label overlap handling:**
- When multiple milestones fall on the same date, stack labels vertically
- When milestones are close together, offset labels to avoid collision
- Use `data-assignee` on the row for the project owner

## Data Conversion

Convert existing `key milestone.md`:
- Knowledge Agent: group Super Agent, PD Guide, Resolve App, LUPE, MBG Repair Bot into H3 projects
- SSOT: wrap each item in its own H3
- Ontology: wrap each item in its own H3
- E2E Knowledge Eval: wrap each item in its own H3

## Files to Modify

1. `key milestone.md` — convert to new format
2. `.claude/skills/markdown-update/SKILL.md` — update skill instructions
3. `.claude/skills/html-update/SKILL.md` — update skill instructions
4. `milestone.html` — regenerate with new parsing logic
