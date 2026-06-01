#!/usr/bin/env python3
"""Tests for next-milestone-date sorting in generate_staff_call."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".claude", "skills", "weekly-summary", "scripts"))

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

    assert projects[0]["name"] == "A"
    assert projects[1]["name"] == "B"
    assert projects[2]["name"] == "C"
