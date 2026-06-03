# Design: Milestone Completion Tracking System

## Goal

Build a completion tracking system on top of the existing skills architecture to identify which milestone nodes are completed and which are not. This system:

- Provides a dedicated `#### Completion` data layer (independent from Tracking)
- Supports manual marking + auto-detection of overdue milestones
- Enhances both `milestone.html` Gantt chart and `weekly-staff-call.html` with completion visualization
- Reserves extension points for future conditional completion logic

## Motivation

The existing `#### Tracking` section handles delay history (when dates shift, why). It does not systematically answer: "is this milestone done or not?" A separate Completion layer avoids semantic overload on Tracking and allows independent evolution of completion criteria.

## Data Model

### New `#### Completion` section

Placed after `#### Status` (and after `#### Tracking` if present) in each project block:

```markdown
#### Completion
- [Req. lock] status: completed | date: 2026-06-14 | on_time: true | late_days: -
- [Req. Spec Sign off] status: overdue | date: - | on_time: - | late_days: -
- [Go live] status: not_started | date: - | on_time: - | late_days: -
```

### Fields

| Field | Meaning | Values |
|-------|---------|--------|
| `status` | Completion state | `not_started` / `completed` / `overdue` |
| `date` | Actual completion date | YYYY-MM-DD or `-` |
| `on_time` | Whether completed on schedule | `true` / `false` / `-` |
| `late_days` | Days late (auto-calculated) | number or `-` |

### Future extension: `condition` field

When conditional completion logic is implemented, each Completion entry may include:

```
- [Type] status: not_started | date: - | on_time: - | late_days: - | condition: all_subtasks_done
```

The `condition` field defines what "done" means for this milestone type. Not implemented in v1.

### State transitions

```
not_started ──(mark done)──→ completed (on_time: true/false)
     │                            │
     ├──(date passed)──→ overdue  │
     │                      │     │
     └──(mark undone)───────┴─────┘
```

- `not_started → overdue`: detected by `scan` command (milestone date < today, no completion)
- `not_started → completed`: user executes `mark done [type] [date]`
- `completed/overdue → not_started`: user executes `mark undone [type]`

### Relationship with Tracking

| Aspect | Tracking | Completion |
|--------|----------|------------|
| Purpose | Delay history, date change audit | Completion status, actual finish date |
| Key question | "Why did this date change?" | "Is this done? On time?" |
| Trigger | Date modification in milestone-update | User marks done, or scan detects overdue |
| Required | Optional | Optional |

Both sections are optional and independent. A project can have Completion without Tracking, and vice versa.

When `mark done` sets `on_time: false`, and Tracking has no delay entries for that milestone, the system prompts the user to optionally backfill delay history.

## Skill Design: `milestone-completion`

New skill file: `.claude/skills/milestone-completion/SKILL.md`

### Trigger keywords

- "mark done", "标记完成", "完成了"
- "mark undone", "取消完成", "没完成"
- "scan", "扫描逾期", "检查完成状态"
- "list overdue", "逾期列表", "哪些没完成"
- "list completed", "已完成列表"
- "completion report", "完成度报告"

### Commands

| User command | Behavior |
|-------------|----------|
| `mark done [type] [date]` | Set status=completed, record date, auto-calculate on_time |
| `mark undone [type]` | Reset to not_started, clear date/on_time/late_days |
| `scan` | Scan all projects, auto-detect overdue, create/update Completion entries |
| `list overdue` | List all overdue milestones grouped by project |
| `list completed` | List all completed milestones with completion dates |
| `report` | Per-project completion stats: completed/total, overdue count |

### `mark done` flow

1. Fuzzy-match target milestone by type keyword
2. Compare actual date vs milestone date → auto-calculate `on_time` and `late_days`
3. Create/update Completion entry
4. If late (on_time=false) and no Tracking delay entries exist, prompt user to optionally backfill
5. Display change → user confirm → write → git commit

### `scan` flow

1. Parse all milestones from all projects
2. For each milestone:
   - No Completion entry + date < today → create `status: overdue`
   - No Completion entry + date >= today → create `status: not_started`
   - Existing not_started + date < today → update to `status: overdue`
   - Existing completed → skip
3. Output summary with counts
4. Display changes → user confirm → write → git commit

### `report` output format

```
📊 Milestone Completion Report

| Project | Total | Completed | Overdue | Not Started | Rate |
|---------|-------|-----------|---------|-------------|------|
| KMP Migration | 3 | 1 | 1 | 1 | 33% |
| Super Agent | 5 | 2 | 0 | 3 | 40% |
...

Global: 15/68 completed (22%), 5 overdue
```

### Integration with milestone-update

- **Add milestone**: optionally create a `not_started` Completion entry (ask user)
- **Delete milestone**: also delete its Completion entry if exists
- **Modify date**: if Completion is `not_started` and new date is past, prompt to mark overdue

## Visualization

### milestone.html Gantt chart

**Option A — Badge overlay (selected):**

- `completed + on_time`: green badge (✓) at marker bottom-right
- `completed + late`: orange badge (✓) at marker bottom-right
- `overdue`: marker border changes to red dashed, icon replaced with `!`
- `not_started`: default marker, no overlay

CSS classes added:
```css
.completion-badge { /* positioned absolutely, 10x10 circle */ }
.completion-badge.on-time { background: #2E7D32; }
.completion-badge.late    { background: #E67E22; }
.milestone-marker.overdue { border: 2px dashed #E1251B; background: transparent; }
```

Legend section extended with completion status entries.

### weekly-staff-call.html

**Project card bottom — completion bar:**
- Progress bar: green segment = completed, red segment = overdue, grey = not started
- Text: "X/Y done"
- Sub-text: "✓ N completed · ⚠ N overdue"

**Header summary bar:**
- Global stats: Total · Completed (green) · Overdue (red) · Not Started
- Overall progress bar with percentage

## Data Flow

```
key milestone.md
  #### Milestones  ──┐
  #### Status         ├── generate_html.py ──→ milestone.html (badge overlay)
  #### Tracking       ├── generate_staff_call.py ──→ weekly-staff-call.html
  #### Completion   ──┘                              (completion bar + stats)
```

`generate_html.py` parses `#### Completion`, attaches `completion` object per milestone in `MILESTONE_DATA`. JS renders badge overlay.

`generate_staff_call.py` parses `#### Completion`, attaches `completion_stats` per project. Template JS renders progress bar and header summary.

## Files Changed

| File | Change | Effort |
|------|--------|--------|
| `key milestone.md` | Data (skill output, not manual edit) | — |
| `.claude/skills/milestone-completion/SKILL.md` | **New** — completion skill definition | M |
| `.claude/skills/milestone-update/SKILL.md` | Add Completion sync rules on add/delete/modify | S |
| `.claude/skills/timeline-render/scripts/generate_html.py` | Parse Completion, attach to MILESTONE_DATA | M |
| `.claude/skills/timeline-render/templates/milestone_template.html` | JS badge overlay + overdue styling + legend | M |
| `.claude/skills/weekly-summary/scripts/generate_staff_call.py` | Parse Completion, inject completion_stats | M |
| `.claude/skills/weekly-summary/templates/staff-call-template.html` | Card completion bar + header summary bar | S |

## Backward Compatibility

- Projects without `#### Completion` render as before (no badge, no bar)
- `#### Tracking` section unchanged, no dependency
- `#### Status` section unchanged
- All existing skills continue to work without modification (milestone-update gets minor sync additions)

## Future Extensions

- `condition` field for custom completion criteria per milestone type
- Auto-detection by external signals (e.g., JIRA ticket status, CI/CD pipeline)
- Email/Slack notification for approaching overdue milestones
- Completion trend chart over time
