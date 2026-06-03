#!/usr/bin/env python3
"""Unit tests for Tracking section parsing in generate_html.py."""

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


def test_parse_tracking_delayed():
    """Milestone with delay should have tracking data with status=delayed."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [Req. lock] 2026-07-01: Req. lock

#### Status
- status: Green

#### Tracking
- [Req. lock] status: delayed | original: 2026-06-15 | current: 2026-07-01 | actual: -
  - delay#1: 2026-06-20 | 2026-06-15 → 2026-07-01 | reason here
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    assert len(cats) == 1
    proj = cats[0]['projects'][0]
    ms = proj['milestones'][0]
    assert ms['type'] == 'Req. lock'

    js = build_milestone_data_js(cats)
    assert 'delayed' in js
    assert 'original' in js
    print("PASS: test_parse_tracking_delayed")


def test_parse_tracking_on_time():
    """Completed milestone should have tracking with status=on_time and actual date."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [Go live] 2026-06-30: Go live

#### Status
- status: Green

#### Tracking
- [Go live] status: on_time | original: 2026-06-30 | current: 2026-06-30 | actual: 2026-06-30
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    assert 'on_time' in js
    assert 'actual' in js
    print("PASS: test_parse_tracking_on_time")


def test_parse_tracking_pending_no_delay():
    """Pending milestone with no delay should have tracking with status=pending."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [SIT] 2026-09-01: SIT

#### Status
- status: Green

#### Tracking
- [SIT] status: pending | original: 2026-09-01 | current: 2026-09-01 | actual: -
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    assert 'pending' in js
    print("PASS: test_parse_tracking_pending_no_delay")


def test_no_tracking_section():
    """Project without Tracking section should have no tracking data on milestones."""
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
    assert '"tracking"' not in js or js.count('"tracking"') == 0
    print("PASS: test_no_tracking_section")


def test_duplicate_milestone_types_match_positionally():
    """Projects with multiple same-type milestones match tracking by position."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [Go live] 2026-06-30: Phase 1
- [Go live] 2026-09-30: Phase 2

#### Status
- status: Green

#### Tracking
- [Go live] status: on_time | original: 2026-06-30 | current: 2026-06-30 | actual: 2026-06-30
- [Go live] status: delayed | original: 2026-09-30 | current: 2026-10-15 | actual: -
  - delay#1: 2026-09-01 | 2026-09-30 → 2026-10-15 | scope increased
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    assert '"status": "on_time"' in js
    assert '"status": "delayed"' in js
    assert 'scope increased' in js
    print("PASS: test_duplicate_milestone_types_match_positionally")


def test_multiple_delays():
    """A milestone delayed multiple times should have multiple delay sub-entries."""
    content = """# Key Milestones

## Test

### Test Project (Dev)

#### Milestones
- [Req. Spec Sign off] 2026-08-01: Spec

#### Status
- status: Green

#### Tracking
- [Req. Spec Sign off] status: delayed | original: 2026-06-30 | current: 2026-08-01 | actual: -
  - delay#1: 2026-06-20 | 2026-06-30 → 2026-07-15 | first delay
  - delay#2: 2026-07-10 | 2026-07-15 → 2026-08-01 | second delay
"""
    path = write_temp_md(content)
    cats = parse_markdown(path)
    os.unlink(path)

    js = build_milestone_data_js(cats)
    assert 'first delay' in js
    assert 'second delay' in js
    assert 'delay#1' not in js
    print("PASS: test_multiple_delays")


if __name__ == '__main__':
    test_parse_tracking_delayed()
    test_parse_tracking_on_time()
    test_parse_tracking_pending_no_delay()
    test_no_tracking_section()
    test_duplicate_milestone_types_match_positionally()
    test_multiple_delays()
    print("\nAll tests passed!")
