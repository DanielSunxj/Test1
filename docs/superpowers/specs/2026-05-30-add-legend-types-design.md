# Design: Add New Legend Types to Gantt Chart

## Goal

Add 3 new milestone types (Req. lock, Req. Spec Sign off, MVP Finish) to the Gantt chart legend, remove the redundant MVP Solution Finish type, and ensure the legend always shows all defined types regardless of whether data exists.

## Changes

### 1. `generate_html.py` - Type Definitions

**Remove:**
- `MVP solution finish` from `MILESTONE_ICONS`
- `MVP solution finish` → `MVP Solution Finish` mapping from `MILESTONE_DISPLAY_NAMES`

**Add to `MILESTONE_ICONS`:**
- `Req. lock`: `🔑`
- `Req. Spec Sign off`: `✍️`
- `MVP Finish`: `🏆`

### 2. `generate_html.py` - Legend Generation

Modify `build_html_data()` to show all defined types in the legend, not just types found in data.

**Current logic (line 142-150):**
```python
for ms_type in ['Go live', 'MVP Design', ...]:
    if ms_type in milestone_types_used:  # <-- only shows used types
        ...
```

**New logic:**
```python
LEGEND_ORDER = ['Req. lock', 'Req. Spec Sign off', 'MVP Design', 'MVP Finish', 'SIT', 'UAT', 'Go live']
for ms_type in LEGEND_ORDER:
    display_name = MILESTONE_DISPLAY_NAMES.get(ms_type, ms_type)
    legend_items.append({
        'icon': MILESTONE_ICONS[ms_type],
        'type': display_name
    })
```

### 3. `key milestone.md` - Update Existing Data

Change 3 occurrences of `MVP solution finish` to `MVP Finish` (lines 60, 67, 74).

## Final Legend Order (7 types)

| # | Type | Icon |
|---|------|------|
| 1 | Req. lock | 🔑 |
| 2 | Req. Spec Sign off | ✍️ |
| 3 | MVP Design | 🎯 |
| 4 | MVP Finish | 🏆 |
| 5 | SIT | 🧪 |
| 6 | UAT | ✅ |
| 7 | Go live | 🚀 |

## Files Modified

1. `/home/gaoby3/project/ukm-tracking/.claude/skills/html-update/scripts/generate_html.py`
2. `/home/gaoby3/project/ukm-tracking/key milestone.md`
