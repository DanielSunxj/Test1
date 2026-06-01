# Design: Single-Source Milestone (milestone.md as sole entry point)

## Goal

Consolidate `key milestone.md` as the single source of truth for all project data. Eliminate `project-cockpit.md` and its separate editing workflow. Users only edit one file; both HTML outputs are generated from it.

## New `key milestone.md` Format

Each H3 project section uses two H4 sub-headings: `#### Milestones` and `#### Status`.

```markdown
## SSOT

### Modular PD Support Downstream (Jinrui)

#### Milestones
- [POC] 2026-06-04: POC finish
- [Req. Spec Sign off] 2026-06-15: Req. Spec Sign off
- [SIT] 2026-06-30: SIT with Super Agent
- [Go live] 2026-10-12: Go live & Support Knowledge Agent

#### Status
- status: Green
- summary: On track for go live.
- this_week: Final integration work.
- next_week: Prepare go live checklist.
- current_phase: Delivery
- next_milestone: Go live | 2026-06-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No
- last_updated: 2026-05-31
```

### Key changes from current format

- H3 line keeps `(Owner)` suffix in parentheses (English or Chinese)
- `#### Milestones` section: milestone lines drop the `[里程碑]` prefix (no longer needed under H4)
- `#### Status` section: `- key: value` format, same field names as current `project-cockpit.md`
- TBD milestones: line reads `- [Type] TBD: title` — parsers skip TBD dates

## Parsing Rules

### H2 → Category
Lines starting with `## ` (but not `### `) become the category name.

### H3 → Project
Lines starting with `### ` become project entries. Owner is extracted from trailing parentheses:
- English: `### Project Name (Owner)`
- Chinese: `### Project Name（Owner）`

`normalize_project_title()` strips the owner suffix for join/match operations.

### H4 → Section
- `#### Milestones` — subsequent `- [Type] date: title` lines are milestone entries
- `#### Status` — subsequent `- key: value` lines are cockpit fields

### Milestone lines
Format: `- [Type] YYYY-MM-DD: Title` or `- [Type] TBD: Title`
- Type is one of: Go live, MVP Design, MVP Finish, Req. lock, Req. Spec Sign off, SIT, UAT, POC
- TBD dates are skipped during HTML rendering

### Status lines
Format: `- key: value`
- Keys: status, summary, this_week, next_week, current_phase, next_milestone, top_risk, dependency, support_needed, confidence, weekly_review, last_updated

## Script Changes

### `scripts/generate_cockpit.py`

**Before:** Reads `project-cockpit.md` + `key milestone.md`, joins by normalized title.

**After:** Reads only `key milestone.md`. Parses both `#### Milestones` and `#### Status` sections from the same file. No join step needed.

Parsing logic:
1. When H3 is encountered, create project dict
2. Track current section (`milestones` or `status`) based on H4 headers
3. Under `#### Milestones`: parse `- [Type] date: title` lines
4. Under `#### Status`: parse `- key: value` lines into the project dict

Sorting, template injection, and verification logic remain unchanged.

### `.claude/skills/timeline-render/scripts/generate_html.py`

**Before:** Only parses milestones from `key milestone.md`.

**After:** Same behavior — only reads `#### Milestones` sections. No change needed to parsing logic, but the parser must be updated to skip `#### Status` sections and only pick up lines under `#### Milestones`.

## Skill Changes

### Skills to keep and update

| Skill | Change |
|-------|--------|
| `milestone-update` | Add ability to edit Status fields (`- key: value` under `#### Status`). Keep milestone editing as-is but update parser to handle H4 format. |
| `project-status-update` | Retarget from `project-cockpit.md` to `key milestone.md`. Edit `- key: value` lines under `#### Status`. |
| `milestone-check` | Add Status field completeness check (are all required fields present?). Update parser for H4 format. |
| `timeline-render` | Update parser for H4 format (only read `#### Milestones`). No functional change. |
| `weekly-summary` | Retarget to read only `key milestone.md`. Remove dual-file join logic. |
| `project-intake` | Retarget from `project-cockpit.md` to `key milestone.md`. Create H3 + `#### Milestones` + `#### Status` sections. |

### Skills to delete

| Skill | Reason |
|-------|--------|
| `markdown-update` | Duplicate of `milestone-update` |
| `markdown-check` | Duplicate of `milestone-check` |
| `html-update` | Duplicate of `timeline-render` |

### Files to delete

- `project-cockpit.md` — data merged into `key milestone.md`

## Data Flow (after)

```
key milestone.md  ← user edits via:
  - milestone-update     (add/edit/delete milestones under #### Milestones)
  - project-status-update (edit status fields under #### Status)
  - project-intake        (add new H3 project with both sections)
  - milestone-check       (verify completeness of both sections)
       |
       ├──→ timeline-render      → milestone.html       (Gantt chart, milestones only)
       └──→ weekly-summary       → project-cockpit.html  (full cockpit view, milestones + status)
```

## Migration

1. Extend `key milestone.md` format with `#### Milestones` and `#### Status` H4 sections
2. Port cockpit data from `project-cockpit.md` into the new Status sections
3. Update `generate_cockpit.py` to parse single file
4. Update `generate_html.py` to handle H4 format
5. Update all 6 skill files
6. Delete `project-cockpit.md`
7. Delete 3 duplicate skills
