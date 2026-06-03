# Design: Milestone On-Time/Delay Tracking

## Goal

Add a mechanism to track whether milestones are completed on time, and if delayed, record the revised timeline and reasons. This covers:
- Tracking original planned date, current expected date, and actual completion date per milestone
- Recording each delay event with date, old→new timeline, and reason
- Auto-detecting date changes in `/milestone-update` and recording delays
- Visualizing on-time vs delayed status in `/timeline-render` Gantt chart

## Data Model

### New `#### Tracking` section

After `#### Status`, add an optional `#### Tracking` section in each project block:

```markdown
#### Tracking
- [Req. lock] status: pending | original: 2026-06-15 | current: 2026-06-15 | actual: -
- [Req. Spec Sign off] status: delayed | original: 2026-06-30 | current: 2026-07-15 | actual: -
  - delay#1: 2026-06-20 | 2026-06-30 → 2026-07-15 | 需求方未按时签核
- [Go live] status: on_time | original: 2026-06-30 | current: 2026-06-30 | actual: 2026-06-30
```

### Fields

| Field | Meaning | Values |
|-------|---------|--------|
| `status` | Current tracking state | `pending` / `on_time` / `delayed` |
| `original` | First planned date | YYYY-MM-DD |
| `current` | Latest expected date | YYYY-MM-DD (equals original when no delay) |
| `actual` | Real completion date | YYYY-MM-DD or `-` (not yet completed) |

### Delay sub-entries (only when status=delayed)

Format: `  - delay#N: record_date | old_date → new_date | reason`

- `N` = sequential delay number
- `record_date` = when the delay was recorded
- `old_date → new_date` = the date change
- `reason` = free text, can be empty

### State transitions

```
pending ──(date pushed)──→ delayed ──(date pushed again)──→ delayed (append delay#N+1)
   │                          │
   └──(completed on time)──→ on_time     └──(completed late)──→ on_time
```

- `pending → delayed`: when `current > original` (date was pushed out)
- `pending → on_time`: when `actual ≤ original` and milestone is complete
- `delayed → on_time`: when `actual > original` (completed but late)

### Relationship with `#### Milestones`

- `#### Milestones` stores the **current** planned date (= Tracking `current`)
- `#### Tracking` is the audit layer — records history and actuals
- When a milestone date is updated, both sections must stay in sync

## milestone-update Skill Changes

### Auto-detection flow

When user modifies a milestone date in `#### Milestones`:

1. Compare old date vs new date
2. If new date > old date (delay):
   a. Check if `#### Tracking` section exists; create if not
   b. Check if tracking entry exists for this milestone type; create if not
   c. Update `current` field to new date
   d. Set `status` to `delayed`
   e. Append `delay#N` sub-entry with date change
   f. Prompt user for delay reason (can be deferred)
3. If new date ≤ old date (ahead or same): just update the date, no tracking change
4. If Milestones date changed but differs from Tracking `current`: sync Tracking `current`

### New operations

| User command | Behavior |
|-------------|----------|
| "record actual [type] [date]" | Set `actual` field, auto-determine `on_time`/`delayed` |
| "explain delay [type] [delay#N] [reason]" | Update reason in delay sub-entry |
| "mark on_time [type] [date]" | Set status=on_time, actual=date |

### Existing operations affected

| Operation | Change |
|-----------|--------|
| Modify milestone date | Trigger auto-detection flow above |
| Delete milestone | Also remove its tracking entry |
| Add milestone | Optionally create pending tracking entry |

## timeline-render Visualization

### Dual-marker + connector line (Option A)

For each milestone with tracking data:

**Delayed (status=delayed):**
- Ghost marker (opacity 0.3) at `original` date position
- Solid marker (red/accent-pink) at `current` date position
- Dashed line connecting the two markers
- Label below current marker: "M/D delayed"

**On-time (status=on_time):**
- Single solid marker (green) at `actual` date position
- Checkmark indicator
- Label: "M/D on time"

**Pending (status=pending, no delay):**
- Single solid marker (default color) at `current` date position
- Normal label, no special indicator

**Pending (no tracking entry):**
- Rendered as today (backward compatible) — single marker at milestone date

### Tooltip on hover

Show tracking details in floating card:
```
Type: Req. Spec Sign off
Original: 2026-06-15
Current:  2026-07-15
Actual:   -
Status:   delayed
Delays:
  #1: 06-15 → 07-01 (需求方延期)
  #2: 07-01 → 07-15 (资源不足)
```

### generate_html.py changes

- Parse `#### Tracking` section from markdown
- Attach tracking data to each milestone in `MILESTONE_DATA` JSON
- New JS fields per milestone: `tracking: { status, original, current, actual, delays: [...] }` or `null`
- JS rendering logic: read tracking data, conditionally render ghost marker + connector + colored markers

### CSS additions

```css
.milestone-marker.ghost { opacity: 0.3; }
.milestone-marker.on-time { color: #2E7D32; }
.milestone-marker.delayed { color: var(--accent-pink); }
.delay-connector {
    position: absolute;
    border-top: 1.5px dashed var(--accent-pink);
    /* positioned between original and current markers */
}
```

## Backward Compatibility

- Projects without `#### Tracking` section render as before (no visual change)
- Milestones without tracking entries in a project that has Tracking: treated as pending, render normally
- `#### Status` section unchanged
