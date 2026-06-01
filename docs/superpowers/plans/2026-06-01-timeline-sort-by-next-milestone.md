# Timeline Sort by Next Milestone Date — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Sort projects within each category of weekly-staff-call.html by next upcoming milestone date (ascending), with projects lacking upcoming milestones placed at the end.

**Architecture:** Add a `get_next_milestone_date()` helper function in `scripts/generate_staff_call.py` and call it as the sort key for `cat["projects"]` before `parse_milestone_md()` returns. No template or skill changes needed.

**Tech Stack:** Python 3 stdlib (`datetime.date`, `json`)

---

### Task 1: Write tests for get_next_milestone_date

**Files:**
- Create: `tests/test_staff_call_sort.py`

- [ ] **Step 1: Write test file with all sort-key scenarios**

```python
#!/usr/bin/env python3
"""Tests for next-milestone-date sorting in generate_staff_call."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

# We'll import after the function is created
# from generate_staff_call import get_next_milestone_date

from datetime import date


def test_get_next_milestone_date_returns_earliest_upcoming():
    """Picks the earliest milestone date >= today."""
    from generate_staff_call import get_next_milestone_date

    today = date.today().isoformat()
    future1 = "2099-01-15"
    future2 = "2099-03-20"
    past = "2020-01-01"

    proj = {
        "milestones": [
            {"date": past, "icon": ".", "type": "X", "title": "old"},
            {"date": future2, "icon": ".", "type": "X", "title": "later"},
            {"date": future1, "icon": ".", "type": "X", "title": "sooner"},
        ]
    }
    assert get_next_milestone_date(proj) == future1


def test_get_next_milestone_date_all_past_returns_sentinel():
    """Returns '9999' when all milestones are in the past."""
    from generate_staff_call import get_next_milestone_date

    proj = {
        "milestones": [
            {"date": "2020-01-01", "icon": ".", "type": "X", "title": "old"},
            {"date": "2020-06-15", "icon": ".", "type": "X", "title": "also old"},
        ]
    }
    assert get_next_milestone_date(proj) == "9999"


def test_get_next_milestone_date_all_tbd_returns_sentinel():
    """Returns '9999' when all milestones are TBD."""
    from generate_staff_call import get_next_milestone_date

    proj = {
        "milestones": [
            {"date": "TBD", "icon": ".", "type": "X", "title": "unknown"},
            {"date": "TBD", "icon": ".", "type": "X", "title": "also unknown"},
        ]
    }
    assert get_next_milestone_date(proj) == "9999"


def test_get_next_milestone_date_no_milestones_returns_sentinel():
    """Returns '9999' when project has no milestones at all."""
    from generate_staff_call import get_next_milestone_date

    proj = {"milestones": []}
    assert get_next_milestone_date(proj) == "9999"


def test_get_next_milestone_date_mixed_tbd_and_valid():
    """Skips TBD entries and picks the earliest valid upcoming date."""
    from generate_staff_call import get_next_milestone_date

    future = "2099-05-10"
    proj = {
        "milestones": [
            {"date": "TBD", "icon": ".", "type": "X", "title": "unknown"},
            {"date": future, "icon": ".", "type": "X", "title": "known"},
        ]
    }
    assert get_next_milestone_date(proj) == future


def test_get_next_milestone_date_today_counts_as_upcoming():
    """A milestone dated exactly today is treated as upcoming."""
    from generate_staff_call import get_next_milestone_date

    today = date.today().isoformat()
    proj = {
        "milestones": [
            {"date": today, "icon": ".", "type": "X", "title": "today"},
        ]
    }
    assert get_next_milestone_date(proj) == today


def test_sort_preserves_stable_order_for_same_date():
    """Projects with the same next-milestone date keep their original relative order."""
    from generate_staff_call import get_next_milestone_date

    future = "2099-07-01"
    proj_a = {
        "name": "A",
        "milestones": [{"date": future, "icon": ".", "type": "X", "title": "m"}],
    }
    proj_b = {
        "name": "B",
        "milestones": [{"date": future, "icon": ".", "type": "X", "title": "m"}],
    }
    proj_c = {
        "name": "C",
        "milestones": [],
    }
    projects = [proj_a, proj_b, proj_c]
    projects.sort(key=get_next_milestone_date)

    # A and B share the same date, so A stays before B (stable sort)
    assert projects[0]["name"] == "A"
    assert projects[1]["name"] == "B"
    # C has sentinel key, goes to end
    assert projects[2]["name"] == "C"
```

- [ ] **Step 2: Run tests to confirm they fail (function doesn't exist yet)**

Run: `python3 -m pytest tests/test_staff_call_sort.py -v`
Expected: FAIL with `ImportError` or `NameError` — `get_next_milestone_date` not defined

---

### Task 2: Implement get_next_milestone_date and sort

**Files:**
- Modify: `scripts/generate_staff_call.py` (add `get_next_milestone_date`, add sort call in `parse_milestone_md`)

- [ ] **Step 1: Add the import and helper function**

In `scripts/generate_staff_call.py`, add `from datetime import date` to the imports (after line 6), then add this function after the `ICON_MAP` block (before `parse_milestone_md`):

```python
def get_next_milestone_date(proj):
    """Return sort key: earliest milestone date >= today, or '9999' if none."""
    today = date.today().isoformat()
    best = "9999"
    for m in proj.get("milestones", []):
        d = m["date"]
        if d == "TBD":
            continue
        if d >= today and d < best:
            best = d
    return best
```

- [ ] **Step 2: Add sort call in parse_milestone_md**

After the `if current_cat: categories.append(current_cat)` line (line 109) and before `return categories` (line 111), insert:

```python
    # Sort projects within each category by next milestone date
    for cat in categories:
        cat["projects"].sort(key=get_next_milestone_date)
```

The end of `parse_milestone_md` should look like:

```python
    if current_cat:
        categories.append(current_cat)

    # Sort projects within each category by next milestone date
    for cat in categories:
        cat["projects"].sort(key=get_next_milestone_date)

    return categories
```

---

### Task 3: Run tests and verify

- [ ] **Step 1: Run the new unit tests**

Run: `python3 -m pytest tests/test_staff_call_sort.py -v`
Expected: 7 tests PASS

- [ ] **Step 2: Run the full test suite to check for regressions**

Run: `python3 -m pytest tests/ -v`
Expected: ALL tests PASS

- [ ] **Step 3: Generate the staff call HTML**

Run: `python3 scripts/generate_staff_call.py "key milestone.md" weekly-staff-call.html`
Expected: Script completes without errors, prints project/category stats

- [ ] **Step 4: Verify the generated HTML has sorted projects**

Run: `python3 -c "
import json, re
with open('weekly-staff-call.html') as f:
    content = f.read()
m = re.search(r'var CATEGORIES = (.+?);', content, re.DOTALL)
if m:
    cats = json.loads(m.group(1))
    for cat in cats:
        print(f\"Category: {cat['name']}\")
        for p in cat['projects']:
            ms_dates = [m['date'] for m in p.get('milestones', []) if m['date'] != 'TBD']
            print(f\"  {p['name']} — milestones: {ms_dates}\")
"`
Expected: Projects in each category appear in ascending next-milestone order, sentinel projects at the end

---

### Task 4: Commit

- [ ] **Step 1: Commit all changes**

```bash
git add tests/test_staff_call_sort.py scripts/generate_staff_call.py
git commit -m "feat: sort timeline projects by next milestone date ascending within each category"
```
