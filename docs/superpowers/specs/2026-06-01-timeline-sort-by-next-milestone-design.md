# Design: Timeline Sort by Next Milestone Date

## Summary

Sort timeline project rows within each category by their next upcoming milestone date (ascending). Projects with no upcoming milestone go to the end.

## Motivation

The Roadmap Timeline section in `weekly-staff-call.html` currently displays projects in the order they appear in `key milestone.md`. Sorting by next milestone date gives readers a natural priority view: projects with the nearest deadlines appear first.

## Design

### Sorting Scope

- **Within each category**, not globally. Categories maintain their existing order.
- Projects in SSOT sort among SSOT projects, Ontology among Ontology, etc.

### Sort Key: Next Milestone Date

For each project, compute the earliest milestone date >= today:

```
today = 2026-06-01
Project A milestones: [2026-05-15, 2026-07-20, 2026-09-01]
  → next = 2026-07-20

Project B milestones: [2026-04-01, 2026-05-10]
  → next = "9999" (sentinel, all in past)

Project C milestones: [TBD]
  → next = "9999" (sentinel, no date)
```

### Sentinels

| Case | Sort key | Position |
|------|----------|----------|
| Has upcoming milestone | date string (e.g. `"2026-07-20"`) | Chronological among dated projects |
| All milestones in the past | `"9999"` | End of category |
| All milestones are TBD | `"9999"` | End of category |
| No milestones at all | `"9999"` | End of category |

### Tie-breaking

When multiple projects share the same next milestone date, their relative order from `key milestone.md` is preserved (Python's `sort()` is stable).

### Implementation Location

**Single file change:** `scripts/generate_staff_call.py`

Add a `get_next_milestone_date()` helper and sort `cat["projects"]` before `parse_milestone_md()` returns.

### What Does NOT Change

- `templates/staff-call-template.html` — no changes
- `.claude/skills/weekly-summary/SKILL.md` — no changes
- `key milestone.md` — no changes
- Other sorting logic (Top3 priorities, milestoneGap progress bar) — unaffected

## Pseudo-code

```python
from datetime import date

def get_next_milestone_date(proj):
    """Return sort key: next milestone date >= today, or '9999' if none."""
    today = date.today().isoformat()
    best = "9999"
    for m in proj["milestones"]:
        d = m["date"]
        if d == "TBD":
            continue
        if d >= today and d < best:
            best = d
    return best

# In parse_milestone_md(), before return:
for cat in categories:
    cat["projects"].sort(key=get_next_milestone_date)
```

## Verification

After running `python3 scripts/generate_staff_call.py "key milestone.md" weekly-staff-call.html`:

1. Open `weekly-staff-call.html` in browser
2. In each category's Timeline section, verify projects are ordered by next milestone date ascending
3. Verify projects with no upcoming milestone appear at the end
4. Verify the Top3 Priorities table still works correctly
