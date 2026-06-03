# Milestone Completion Tracking System — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a completion tracking system that identifies which milestones are completed/overdue/not-started, with a dedicated `#### Completion` data layer, a new `milestone-completion` skill, and enhanced Gantt + staff-call visualizations.

**Architecture:** Add a `#### Completion` section to the markdown SSOT (parallel to `#### Tracking`), parse it in both `generate_html.py` and `generate_staff_call.py`, render badge overlays on Gantt markers and completion bars on staff-call cards. A new `milestone-completion` skill handles mark/scan/report commands.

**Tech Stack:** Python 3 (markdown parsing, HTML generation), vanilla JS (DOM rendering), existing skill architecture (SKILL.md + scripts)

---

### Task 1: Completion Parsing — Tests

**Files:**
- Create: `tests/test_completion_parser.py`

- [ ] **Step 1: Write tests for Completion section parsing**

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python tests/test_completion_parser.py`
Expected: FAIL — imports still work but assertions fail because build_milestone_data_js doesn't attach completion data yet.

- [ ] **Step 3: Commit**

```bash
git add tests/test_completion_parser.py
git commit -m "test: add Completion section parsing tests"
```

---

### Task 2: Parse Completion in generate_html.py

**Files:**
- Modify: `.claude/skills/timeline-render/scripts/generate_html.py`

- [ ] **Step 1: Add Completion section detection in parse_markdown()**

In `parse_markdown()`, after the existing `#### Tracking` section detection block (around line 81), add:

```python
        if stripped.startswith('#### Completion'):
            current_section = 'completion'
            continue
```

- [ ] **Step 2: Parse Completion entries**

After the existing tracking entry parsing block (around line 131), add:

```python
        # Parse completion entries under #### Completion section
        if current_section == 'completion' and current_category and current_category['projects']:
            project = current_category['projects'][-1]
            if 'completion_entries' not in project:
                project['completion_entries'] = []

            # Main format: - [Type] status: X | date: YYYY-MM-DD | on_time: true/false | late_days: N
            # Extended format (future): ... | condition: value
            m = re.match(
                r'^-\s*\[(.+?)\]\s*status:\s*(\S+)\s*\|\s*date:\s*(\S+)\s*\|\s*on_time:\s*(\S+)\s*\|\s*late_days:\s*(\S+)'
                r'(?:\s*\|\s*condition:\s*(.*))?$',
                stripped
            )
            if m:
                entry = {
                    'type': m.group(1),
                    'status': m.group(2),
                    'date': m.group(3) if m.group(3) != '-' else None,
                    'on_time': True if m.group(4) == 'true' else (False if m.group(4) == 'false' else None),
                    'late_days': int(m.group(5)) if m.group(5) not in ('-', '') else None,
                }
                condition = (m.group(6) or '').strip()
                if condition:
                    entry['condition'] = condition
                project['completion_entries'].append(entry)
```

- [ ] **Step 3: Inject completion data into MILESTONE_DATA in build_milestone_data_js()**

In `build_milestone_data_js()`, inside the milestone loop, after the tracking matching block (around line 166), add:

```python
                # Attach completion data
                completion_entries = proj.get('completion_entries', [])
                c_pos = type_counts[t] - 1
                matching_completions = [e for e in completion_entries if e['type'] == t]
                if c_pos < len(matching_completions):
                    ce = matching_completions[c_pos]
                    comp = {
                        'status': ce['status'],
                        'date': ce.get('date'),
                        'on_time': ce.get('on_time'),
                        'late_days': ce.get('late_days'),
                    }
                    if ce.get('condition'):
                        comp['condition'] = ce['condition']
                    ms_copy['completion'] = comp
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python tests/test_completion_parser.py`
Expected: All 7 tests PASS

- [ ] **Step 5: Run existing tests to verify no regressions**

Run: `python tests/test_tracking_parser.py`
Expected: All 6 tests PASS

- [ ] **Step 6: Commit**

```bash
git add .claude/skills/timeline-render/scripts/generate_html.py
git commit -m "feat: parse Completion section and attach to MILESTONE_DATA"
```

---

### Task 3: Badge Overlay + Overdue Styling — CSS

**Files:**
- Modify: `.claude/skills/timeline-render/templates/milestone_template.html`

- [ ] **Step 1: Add completion CSS styles**

After the existing `.tracking-label.delayed` block (around line 403), add:

```css
/* Completion badge overlay */
.completion-badge {
    position: absolute;
    width: 11px; height: 11px;
    border-radius: 50%;
    border: 1.5px solid #fff;
    font-size: 6px;
    display: flex; align-items: center; justify-content: center;
    font-weight: bold;
    color: #fff;
    z-index: 12;
    pointer-events: none;
}
.completion-badge.on-time { background: #2E7D32; }
.completion-badge.late    { background: #E67E22; }

/* Overdue marker styling */
.milestone-marker.overdue {
    background: transparent !important;
    border: 2px dashed #E1251B;
    color: #E1251B;
    width: auto; height: auto;
    padding: 2px;
    border-radius: 50%;
}
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/timeline-render/templates/milestone_template.html
git commit -m "style: add completion badge and overdue marker CSS"
```

---

### Task 4: Badge Overlay + Overdue — JS Rendering

**Files:**
- Modify: `.claude/skills/timeline-render/templates/milestone_template.html`

- [ ] **Step 1: Add completion data to tooltip**

In the `showTooltip()` function, after the tracking block (around line 781), add:

```javascript
    var completion = m.completion;
    if (completion) {
        html += '<div style="margin-top:6px;padding-top:6px;border-top:1px solid #E0D8E0;font-size:10px;line-height:1.5;">';
        html += '<div>completion: <span style="font-weight:600;">' + completion.status + '</span></div>';
        if (completion.date) {
            html += '<div>completed: ' + completion.date + '</div>';
        }
        if (completion.on_time === true) {
            html += '<div style="color:#2E7D32;">on time</div>';
        } else if (completion.on_time === false) {
            html += '<div style="color:#E67E22;">late by ' + (completion.late_days || '?') + ' days</div>';
        }
        html += '</div>';
    }
```

- [ ] **Step 2: Add completion badge rendering in renderAllMarkers()**

In the `renderAllMarkers()` function, inside `validMarkers.forEach(function(m) { ... })`, after the marker is created and appended to `tl`, add completion overlay logic. Insert right after each marker creation block (after `tl.appendChild(marker)` in each case).

For the **delayed tracking path** (after `tl.appendChild(label)` around line 926), add:

```javascript
                // Completion badge overlay
                if (m.completion && m.completion.status === 'completed') {
                    var badge = document.createElement('div');
                    badge.className = 'completion-badge ' + (m.completion.on_time ? 'on-time' : 'late');
                    badge.textContent = '✓';
                    badge.style.left = (currentPct + 1.2) + '%';
                    badge.style.top = (2 + m._row * 20) + 'px';
                    tl.appendChild(badge);
                } else if (m.completion && m.completion.status === 'overdue') {
                    marker.classList.add('overdue');
                    marker.textContent = '!';
                }
```

For the **on_time tracking path** (after `tl.appendChild(label)` around line 945), add:

```javascript
                // Completion badge overlay
                if (m.completion && m.completion.status === 'completed') {
                    var badge = document.createElement('div');
                    badge.className = 'completion-badge ' + (m.completion.on_time ? 'on-time' : 'late');
                    badge.textContent = '✓';
                    badge.style.left = (pct + 1.2) + '%';
                    badge.style.top = (2 + m._row * 20) + 'px';
                    tl.appendChild(badge);
                } else if (m.completion && m.completion.status === 'overdue') {
                    marker.classList.add('overdue');
                    marker.textContent = '!';
                }
```

For the **default/no-tracking path** (after `tl.appendChild(marker)` around line 957), add:

```javascript
                // Completion badge overlay
                if (m.completion && m.completion.status === 'completed') {
                    var badge = document.createElement('div');
                    badge.className = 'completion-badge ' + (m.completion.on_time ? 'on-time' : 'late');
                    badge.textContent = '✓';
                    badge.style.left = (pct + 1.2) + '%';
                    badge.style.top = (2 + m._row * 20) + 'px';
                    tl.appendChild(badge);
                } else if (m.completion && m.completion.status === 'overdue') {
                    marker.classList.add('overdue');
                    marker.textContent = '!';
                }
```

- [ ] **Step 3: Add completion items to legend**

In the `renderLegend()` function (around line 1024), add completion status legend items after the milestone type items:

```javascript
    // Completion status legend items
    var completionItems = [
        { cls: 'completion-badge on-time', symbol: '✓', label: 'completed on time' },
        { cls: 'completion-badge late', symbol: '✓', label: 'completed late' },
        { cls: 'milestone-marker overdue', symbol: '!', label: 'overdue' },
    ];
```

Update the legend rendering to include these items:

```javascript
    var milestoneItems = [
        { icon: '🔑', label: 'Req. lock' },
        { icon: '✍️', label: 'Spec Sign off' },
        { icon: '🎯', label: 'MVP Design' },
        { icon: '🏆', label: 'MVP Finish' },
        { icon: '🧪', label: 'SIT' },
        { icon: '✅', label: 'UAT' },
        { icon: '🚀', label: 'Go live' }
    ];
    var html = '';
    // Milestone types
    milestoneItems.forEach(function(i) {
        html += '<span class="legend-item">' + i.icon + ' ' + i.label + '</span>';
    });
    // Separator
    html += '<span class="legend-item" style="margin:0 4px;">|</span>';
    // Completion statuses
    completionItems.forEach(function(i) {
        if (i.cls.indexOf('completion-badge') >= 0) {
            html += '<span class="legend-item"><span class="' + i.cls + '" style="display:inline-flex;align-items:center;justify-content:center;position:static;">' + i.symbol + '</span> ' + i.label + '</span>';
        } else {
            html += '<span class="legend-item"><span class="' + i.cls + '" style="display:inline-block;width:11px;height:11px;border:2px dashed #E1251B;border-radius:50%;text-align:center;line-height:8px;font-size:6px;color:#E1251B;font-weight:bold;position:static;">' + i.symbol + '</span> ' + i.label + '</span>';
        }
    });
    legend.innerHTML = html;
```

- [ ] **Step 4: Regenerate HTML and verify**

Run: `python .claude/skills/timeline-render/scripts/generate_html.py "key milestone.md" "milestone.html"`
Expected: "Verification passed: all project names match!"

- [ ] **Step 5: Commit**

```bash
git add .claude/skills/timeline-render/templates/milestone_template.html milestone.html
git commit -m "feat: render completion badge overlay and overdue marker on Gantt chart"
```

---

### Task 5: Parse Completion in generate_staff_call.py

**Files:**
- Modify: `.claude/skills/weekly-summary/scripts/generate_staff_call.py`

- [ ] **Step 1: Add Completion section detection in parse_milestone_md()**

After the `#### Status` detection block (around line 98), add:

```python
        # Completion section
        elif stripped == "#### Completion":
            in_milestones = False
            in_status = False
            in_completion = True
```

Also add `in_completion = False` to the variable initialization block (around line 49):

```python
    in_milestones = False
    in_status = False
    in_completion = False
```

- [ ] **Step 2: Reset in_completion on section boundaries**

In the category and project header parsing blocks, add `in_completion = False`:

After `current_proj = None` and `in_status = False` in the category header block (around line 65), add:
```python
            in_completion = False
```

After `in_status = False` in the project header block (around line 88), add:
```python
            in_completion = False
```

In the `#### Milestones` block (around line 92):
```python
            in_milestones = True
            in_status = False
            in_completion = False
```

In the `#### Status` block (around line 97):
```python
            in_milestones = False
            in_status = True
            in_completion = False
```

- [ ] **Step 3: Parse Completion entries**

After the status field parsing block (around line 122), add:

```python
        # Completion entry
        elif in_completion and stripped.startswith("- [") and current_proj:
            m = re.match(
                r"^-\s*\[(.+?)\]\s*status:\s*(\S+)\s*\|\s*date:\s*(\S+)\s*\|\s*on_time:\s*(\S+)\s*\|\s*late_days:\s*(\S+)"
                r"(?:\s*\|\s*condition:\s*(.*))?$",
                stripped
            )
            if m:
                if "completion_entries" not in current_proj:
                    current_proj["completion_entries"] = []
                current_proj["completion_entries"].append({
                    "type": m.group(1).strip(),
                    "status": m.group(2).strip(),
                    "date": m.group(3).strip() if m.group(3).strip() != "-" else None,
                    "on_time": True if m.group(4).strip() == "true" else (False if m.group(4).strip() == "false" else None),
                    "late_days": int(m.group(5).strip()) if m.group(5).strip() not in ("-", "") else None,
                })
```

- [ ] **Step 4: Compute completion_stats per project in the main() function**

In `main()`, after parsing categories but before calling `generate()`, add:

```python
    # Compute completion stats per project
    for cat in categories:
        for proj in cat["projects"]:
            entries = proj.get("completion_entries", [])
            total = len(proj.get("milestones", []))
            completed = sum(1 for e in entries if e["status"] == "completed")
            overdue = sum(1 for e in entries if e["status"] == "overdue")
            proj["completion_stats"] = {
                "total": total,
                "completed": completed,
                "overdue": overdue,
                "completion_pct": round(completed / total * 100) if total > 0 else 0,
            }
```

- [ ] **Step 5: Verify parsing works**

Run: `python .claude/skills/weekly-summary/scripts/generate_staff_call.py "key milestone.md" "weekly-staff-call.html"`
Expected: Output shows project counts and stats. Check the generated HTML for `"completion_stats"` in the JSON data.

- [ ] **Step 6: Commit**

```bash
git add .claude/skills/weekly-summary/scripts/generate_staff_call.py
git commit -m "feat: parse Completion section and inject completion_stats in staff call"
```

---

### Task 6: Completion Bar in weekly-staff-call.html

**Files:**
- Modify: `.claude/skills/weekly-summary/templates/staff-call-template.html`

- [ ] **Step 1: Add completion bar CSS**

After the `.tl-range` block (around line 213), add:

```css
  /* === COMPLETION BAR === */
  .completion-bar-wrap {
    padding: 0 10px 6px;
    flex-shrink: 0;
  }
  .completion-bar-header {
    display: flex; justify-content: space-between; align-items: center;
    font-size: 8px; color: var(--text-muted); margin-bottom: 2px;
  }
  .completion-bar-track {
    height: 4px; background: var(--timeline-track); border-radius: 2px;
    position: relative; overflow: hidden;
  }
  .completion-bar-segment {
    height: 100%; position: absolute; top: 0; left: 0;
  }
  .completion-bar-segment.completed { background: var(--status-green); }
  .completion-bar-segment.overdue  { background: var(--status-red); }
  .completion-stats {
    display: flex; justify-content: space-between; font-size: 8px; margin-top: 2px;
  }
  .completion-stats .done { color: var(--status-green); }
  .completion-stats .late { color: var(--status-red); }

  /* === HEADER SUMMARY BAR === */
  .header-summary {
    padding: 8px 36px 0; flex-shrink: 0;
    display: flex; align-items: center; gap: 16px; font-size: 10px;
  }
  .header-summary .stat { display: flex; align-items: center; gap: 4px; }
  .header-summary .dot {
    width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0;
  }
  .header-summary .dot.done { background: var(--status-green); }
  .header-summary .dot.overdue { border: 2px dashed var(--status-red); background: transparent; }
  .header-summary .dot.pending { background: var(--accent); }
  .header-summary .pct-bar {
    flex: 1; max-width: 160px; height: 5px; background: var(--timeline-track);
    border-radius: 3px; overflow: hidden;
  }
  .header-summary .pct-fill { height: 100%; background: var(--status-green); border-radius: 3px; }
```

- [ ] **Step 2: Add header summary bar rendering in JS**

In the JS section, after the `updateLabel` line (around line 317), add:

```javascript
// === RENDER HEADER SUMMARY ===
(function() {
  var totalMs = 0, totalCompleted = 0, totalOverdue = 0;
  CATEGORIES.forEach(function(cat) {
    cat.projects.forEach(function(proj) {
      var stats = proj.completion_stats;
      if (stats) {
        totalMs += stats.total;
        totalCompleted += stats.completed;
        totalOverdue += stats.overdue;
      }
    });
  });
  var pct = totalMs > 0 ? Math.round(totalCompleted / totalMs * 100) : 0;

  var summary = document.createElement('div');
  summary.className = 'header-summary';
  summary.innerHTML =
    '<span style="font-weight:600;color:var(--text-muted);text-transform:uppercase;letter-spacing:0.3px;">Milestone Completion</span>' +
    '<span class="stat"><span class="dot done"></span> ' + totalCompleted + ' Done</span>' +
    '<span class="stat"><span class="dot overdue"></span> ' + totalOverdue + ' Overdue</span>' +
    '<span class="stat"><span class="dot pending"></span> ' + (totalMs - totalCompleted) + ' Pending</span>' +
    '<span class="stat" style="margin-left:auto;">' +
      '<span class="pct-bar"><span class="pct-fill" style="width:' + pct + '%"></span></span>' +
      '<span style="font-size:11px;font-weight:600;">' + pct + '%</span>' +
    '</span>';

  var header = document.querySelector('.slide-header');
  header.parentNode.insertBefore(summary, header.nextSibling);
})();
```

- [ ] **Step 3: Add completion bar to each column card**

After the timeline area is appended to `col` (after `col.appendChild(tlw)` around line 450), add:

```javascript
  // === COMPLETION BAR ===
  (function() {
    var totalMs = 0, totalCompleted = 0, totalOverdue = 0;
    cat.projects.forEach(function(proj) {
      var stats = proj.completion_stats;
      if (stats) {
        totalMs += stats.total;
        totalCompleted += stats.completed;
        totalOverdue += stats.overdue;
      }
    });

    if (totalMs > 0) {
      var pct = Math.round(totalCompleted / totalMs * 100);
      var overduePct = Math.round(totalOverdue / totalMs * 100);

      var bar = document.createElement('div');
      bar.className = 'completion-bar-wrap';
      bar.innerHTML =
        '<div class="completion-bar-header">' +
          '<span>Milestones: ' + totalCompleted + '/' + totalMs + ' done</span>' +
        '</div>' +
        '<div class="completion-bar-track">' +
          '<div class="completion-bar-segment completed" style="width:' + pct + '%"></div>' +
          '<div class="completion-bar-segment overdue" style="width:' + overduePct + '%;left:' + pct + '%"></div>' +
        '</div>' +
        '<div class="completion-stats">' +
          '<span class="done">✓ ' + totalCompleted + ' completed</span>' +
          '<span class="late">⚠ ' + totalOverdue + ' overdue</span>' +
        '</div>';
      col.appendChild(bar);
    }
  })();
```

- [ ] **Step 4: Regenerate and verify**

Run: `python .claude/skills/weekly-summary/scripts/generate_staff_call.py "key milestone.md" "weekly-staff-call.html"`
Expected: Output shows correct project counts. Open HTML in browser to verify header summary and per-category completion bars render correctly (note: bars will be empty until Completion data is actually added to key milestone.md).

- [ ] **Step 5: Commit**

```bash
git add .claude/skills/weekly-summary/templates/staff-call-template.html weekly-staff-call.html
git commit -m "feat: add completion bar and header summary to weekly staff call"
```

---

### Task 7: New Skill — milestone-completion SKILL.md

**Files:**
- Create: `.claude/skills/milestone-completion/SKILL.md`

- [ ] **Step 1: Write the skill definition**

```markdown
---
name: milestone-completion
description: >
  管理 key milestone.md 中里程碑的完成状态。支持标记完成/未完成、扫描逾期、查看完成报告。
  当用户提到以下场景时触发此 skill：
  - "mark done"、"标记完成"、"完成了"、"搞定了"
  - "mark undone"、"取消完成"、"还没完成"、"没做完"
  - "scan"、"扫描逾期"、"检查完成状态"、"看看哪些过期了"
  - "list overdue"、"逾期列表"、"哪些没完成"、"过期任务"
  - "list completed"、"已完成列表"、"做完了哪些"
  - "completion report"、"完成度报告"、"完成率"
  - "这个 milestone 完成了吗"、"XX 项目进度怎么样"
---

# Milestone Completion — 完成状态管理

管理 `key milestone.md` 中各里程碑的完成状态（`#### Completion` 区域），支持标记完成/未完成、自动扫描逾期、生成完成度报告。

## 目标文件

`key milestone.md` — 项目唯一的里程碑数据源（SSOT）。

## 数据格式

`#### Completion` 区域位于每个项目的 `#### Status`（或 `#### Tracking`）之后：

```markdown
#### Completion
- [Req. lock] status: completed | date: 2026-06-14 | on_time: true | late_days: -
- [Req. Spec Sign off] status: overdue | date: - | on_time: - | late_days: -
- [Go live] status: not_started | date: - | on_time: - | late_days: -
```

### 字段说明

| 字段 | 含义 | 取值 |
|------|------|------|
| `status` | 完成状态 | `not_started` / `completed` / `overdue` |
| `date` | 实际完成日期 | YYYY-MM-DD，未完成时为 `-` |
| `on_time` | 是否按时完成 | `true` / `false` / `-`（未完成） |
| `late_days` | 延迟天数 | 数字或 `-` |

### 与 Milestones 的匹配

- Completion 条目按里程碑类型（`[Type]`）匹配 `#### Milestones` 中的条目
- 同类型里程碑按出现顺序一一对应（与 Tracking 匹配规则相同）

## 操作类型

### 1. mark done — 标记完成

用户说 "mark done Req. lock 6月14号" 时：

1. 模糊匹配目标 milestone（按类型、项目名搜索）
2. 如果不确定目标项目，用 AskUserQuestion 让用户选择
3. 比较 actual date vs milestone date → 自动计算 `on_time` 和 `late_days`
4. 如果 `on_time: false`，检查 Tracking 区域是否有 delay 记录
   - 无 delay 记录 → 用 AskUserQuestion 询问是否需要补录 delay 历史（可跳过）
5. 创建或更新 Completion 条目
6. 展示变更 → 用户确认 → 执行 → git commit

**on_time 判定规则：**
- actual date ≤ milestone date → `on_time: true`，`late_days: -`
- actual date > milestone date → `on_time: false`，`late_days: (actual - milestone) 天数`

### 2. mark undone — 取消完成

用户说 "mark undone Req. lock" 时：

1. 模糊匹配 Completion 条目
2. 将 status 重置为 `not_started`，date/on_time/late_days 重置为 `-`
3. 展示变更 → 用户确认 → 执行 → git commit

### 3. scan — 扫描逾期

用户说 "scan" 时：

1. 解析所有项目的所有 milestone
2. 逐条检查：
   - 无 Completion 条目 + date < today → 创建 `status: overdue`
   - 无 Completion 条目 + date >= today → 创建 `status: not_started`
   - 已有条目 + status: not_started + date < today → 更新为 `overdue`
   - 已有条目 + status: completed → 跳过
3. 输出摘要：
   ```
   📋 Completion 扫描完成
   - 共扫描 X 个项目，Y 个 milestone
   - N 个 completed
   - M 个 overdue（其中 K 个新发现）
   - L 个 not_started
   ```
4. 展示所有变更的计划 → 用户确认 → 执行 → git commit

### 4. list overdue / list completed

用户说 "list overdue" 或 "list completed" 时：

1. 读取 `key milestone.md`
2. 解析 `#### Completion` 区域
3. 按项目分组列出匹配的条目
4. 输出表格，无需修改文件

**overdue 输出示例：**
```
⚠ Overdue Milestones (逾期未完成)

| Project | Milestone | Due Date | Days Overdue |
|---------|-----------|----------|-------------|
| KMP Migration | Req. Spec Sign off | 2026-06-30 | 5 |
| Super Agent | MVP Finish | TBD | — |
```

### 5. report — 完成度报告

用户说 "report" 或 "完成度报告" 时：

1. 读取所有项目，计算每个项目的 completion_stats
2. 按完成率从低到高排序
3. 输出表格，无需修改文件

```
📊 Milestone Completion Report

| Project | Total | Done | Overdue | Not Started | Rate |
|---------|-------|------|---------|-------------|------|
| KMP Migration | 3 | 1 | 1 | 1 | 33% |
| Super Agent | 5 | 2 | 0 | 3 | 40% |
...

Global: 15/68 completed (22%), 5 overdue
```

## 执行步骤

### Step 0: 创建 Todo List

```
TodoWrite([
  { content: "与用户澄清操作", status: "in_progress", activeForm: "与用户澄清操作" },
  { content: "读取 key milestone.md", status: "pending", activeForm: "读取 key milestone.md" },
  { content: "执行操作", status: "pending", activeForm: "执行操作" },
  { content: "验证结果", status: "pending", activeForm: "验证结果" },
  { content: "Git commit and push", status: "pending", activeForm: "Git commit and push" }
])
```

### Step 1: 读取并解析

读取 `key milestone.md`，解析目标项目和 milestone。

### Step 2: 展示变更计划

向用户展示将要执行的变更，等待确认。

### Step 3: 执行

使用 Edit 工具精确修改 `#### Completion` 区域：
- 如果项目没有 `#### Completion` 区域，在 `#### Status`（或 `#### Tracking`）之后创建
- 新增/修改/删除对应的 Completion 条目

### Step 4: 验证

读取修改后的内容，确认格式正确。

### Step 5: Git commit and push

```bash
git add "key milestone.md" && git commit -m "$(cat <<'EOF'
update milestone completion: <简述操作>
EOF
)" && git push
```

## 注意事项

- Completion 区域与 Tracking 区域独立维护，互不依赖
- mark done 时自动判断 on_time，无需用户手动指定
- scan 只创建/更新 Completion 条目，不修改 Milestones 日期
- 只读操作（list/report）不修改文件，不需要 commit
- 与 milestone-update 协作：新增/删除 milestone 时，同步管理 Completion 条目
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/milestone-completion/SKILL.md
git commit -m "feat: add milestone-completion skill definition"
```

---

### Task 8: Integration — milestone-update sync rules

**Files:**
- Modify: `.claude/skills/milestone-update/SKILL.md`

- [ ] **Step 1: Add Completion sync notes to milestone-update skill**

In the "新增里程碑" section (operation 2), after the insertion step, add:

```
4. 如果项目已有 `#### Completion` 区域，询问用户是否同步创建 `not_started` Completion 条目
   - 默认创建，用户可选择跳过
```

In the "删除里程碑" section (operation 4), after step 3, update step 4:

```
4. 如果存在对应的 Completion 条目，同步删除；如果删除后 Completion 区域为空，可选择是否移除整个 `#### Completion` 区域
```

In the "修改里程碑" section (operation 3), after the date modification step:

```
5. **日期变更后检查 Completion**：
   - 如果 Completion 条目存在且 status: not_started，且新日期 < today → 提示用户是否标记 overdue
   - 如果 Completion 条目存在且 status: completed，且新日期改变 → 提示 on_time 可能需要重新计算
```

In the "注意事项" section, add:

```
- **与 milestone-completion 协作**：新增/删除/修改 milestone 时，注意同步 Completion 区域。使用 milestone-completion skill 的格式规范
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/milestone-update/SKILL.md
git commit -m "docs: add Completion sync rules to milestone-update skill"
```

---

### Task 9: End-to-End Verification

- [ ] **Step 1: Run all tests**

```bash
python tests/test_completion_parser.py && python tests/test_tracking_parser.py
```
Expected: All tests PASS

- [ ] **Step 2: Regenerate HTML files with current data**

```bash
python .claude/skills/timeline-render/scripts/generate_html.py "key milestone.md" "milestone.html"
python .claude/skills/weekly-summary/scripts/generate_staff_call.py "key milestone.md" "weekly-staff-call.html"
```
Expected: Both generate successfully with verification passing.

- [ ] **Step 3: Verify no regressions**

Open `milestone.html` in browser and verify all existing Gantt chart features still work (today line, tooltips, tracking markers).

- [ ] **Step 4: Commit final state**

```bash
git add milestone.html weekly-staff-call.html
git commit -m "chore: regenerate HTML with completion infrastructure"
```
