#!/usr/bin/env python3
"""Unit tests for Completion section parsing in generate_html.py."""

import sys
import os
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / '.claude' / 'skills' / 'timeline-render' / 'scripts'))
from generate_html import parse_markdown, build_milestone_data_js


def write_temp_md(content):
    fd, path = tempfile.mkstemp(suffix='.md')
    os.write(fd, content.encode('utf-8'))
    os.close(fd)
    return path


def test_parse_completion_completed():
    """Milestone with completion entry should have completion data."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [Req. lock] 2026-06-15: Req. lock

#### Status
- status: Green

#### Completion
- [Req. lock] status: completed | date: 2026-06-14 | on_time: true | late_days: -
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    assert len(cats) == 1
    proj = cats[0]['projects'][0]
    ms = proj['milestones'][0]
    assert ms['type'] == 'Req. lock'

    js = build_milestone_data_js(cats)
    assert '"status": "completed"' in js
    assert '"date": "2026-06-14"' in js
    assert '"on_time": true' in js
    print("PASS: test_parse_completion_completed")


def test_parse_completion_overdue():
    """Overdue milestone should have completion status=overdue."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [Req. Spec Sign off] 2026-06-30: Req. Spec Sign off

#### Status
- status: Green

#### Completion
- [Req. Spec Sign off] status: overdue | date: - | on_time: - | late_days: -
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    assert '"status": "overdue"' in js
    print("PASS: test_parse_completion_overdue")


def test_parse_completion_not_started():
    """Not started milestone should have completion status=not_started."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [Go live] 2026-10-12: Go live

#### Status
- status: Green

#### Completion
- [Go live] status: not_started | date: - | on_time: - | late_days: -
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    assert '"status": "not_started"' in js
    print("PASS: test_parse_completion_not_started")


def test_no_completion_section():
    """Project without Completion section should have null completion on milestones."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [Go live] 2026-06-30: Go live

#### Status
- status: Green
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    # completion key should not appear in the JSON for this milestone
    assert '"completion"' not in js
    print("PASS: test_no_completion_section")


def test_duplicate_milestone_types_completion():
    """Multiple same-type milestones match completion entries by position."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [Go live] 2026-06-30: Phase 1
- [Go live] 2026-09-30: Phase 2

#### Status
- status: Green

#### Completion
- [Go live] status: completed | date: 2026-06-30 | on_time: true | late_days: -
- [Go live] status: not_started | date: - | on_time: - | late_days: -
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    # First Go live should have completed, second should have not_started
    # Both status values must appear in the JS
    assert '"status": "completed"' in js
    assert '"status": "not_started"' in js
    print("PASS: test_duplicate_milestone_types_completion")


def test_completion_with_condition_field():
    """Completion entry with future condition field should parse correctly."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [SIT] 2026-09-01: SIT

#### Status
- status: Green

#### Completion
- [SIT] status: not_started | date: - | on_time: - | late_days: - | condition: all_subtasks_done
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    assert '"status": "not_started"' in js
    assert 'all_subtasks_done' in js
    print("PASS: test_completion_with_condition_field")


def test_completion_completed_late():
    """Completed late should have on_time=false and late_days set."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [UAT] 2026-09-16: UAT

#### Status
- status: Green

#### Completion
- [UAT] status: completed | date: 2026-09-25 | on_time: false | late_days: 9
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    assert '"status": "completed"' in js
    assert '"on_time": false' in js
    assert '"late_days": 9' in js
    print("PASS: test_completion_completed_late")


if __name__ == '__main__':
    test_parse_completion_completed()
    test_parse_completion_overdue()
    test_parse_completion_not_started()
    test_no_completion_section()
    test_duplicate_milestone_types_completion()
    test_completion_with_condition_field()
    test_completion_completed_late()
    print("\nAll tests passed!")
