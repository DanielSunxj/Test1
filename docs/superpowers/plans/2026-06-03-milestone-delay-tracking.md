# Milestone On-Time/Delay Tracking Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add on-time/delay tracking to milestones with auto-detection in milestone-update skill and dual-marker visualization in timeline-render Gantt chart.

**Architecture:** Parse new `#### Tracking` section from markdown in generate_html.py, attach tracking data to each milestone in MILESTONE_DATA JSON. JS rendering reads tracking data to render ghost markers (original date), delayed markers (current date), connector lines, and status labels. milestone-update SKILL.md documents auto-detection flow and new operations.

**Tech Stack:** Python 3 (markdown parsing, JSON generation), vanilla JS (DOM rendering), CSS (dual-marker visualization)

---

## File Map

| File | Action | Responsibility |
|------|--------|----------------|
| `.claude/skills/timeline-render/scripts/generate_html.py` | Modify | Parse `#### Tracking` section, attach tracking to milestone data |
| `.claude/skills/timeline-render/templates/milestone_template.html` | Modify | CSS styles for ghost/delayed/on-time markers + JS rendering logic + tooltip updates |
| `.claude/skills/milestone-update/SKILL.md` | Modify | Document tracking auto-detection flow and new operations |
| `README.md` | Modify | Update data model description and milestone-update skill capabilities |
| `tests/test_tracking_parser.py` | Create | Unit tests for tracking section parsing |

---

### Task 1: Parse Tracking section in generate_html.py

**Files:**
- Modify: `.claude/skills/timeline-render/scripts/generate_html.py`

- [ ] **Step 1: Add `#### Tracking` section detection in parse_markdown**

In `parse_markdown()`, after the `#### Status` detection (line 77-79), add tracking section handling. Also add a `current_project` tracker so we know which project we're parsing milestones/tracking for.

Change the main loop in `parse_markdown()` to track `current_section` values including `'tracking'`:

```python
if stripped.startswith('#### Status'):
    current_section = 'status'
    continue

if stripped.startswith('#### Tracking'):
    current_section = 'tracking'
    continue
```

- [ ] **Step 2: Parse tracking entries and delay sub-entries**

Add parsing logic after the milestone parsing block (after line 94). When `current_section == 'tracking'`, parse tracking lines:

```python
# Parse tracking entries under #### Tracking section
if current_section == 'tracking' and current_category and current_category['projects']:
    project = current_category['projects'][-1]
    if 'tracking_entries' not in project:
        project['tracking_entries'] = []

    # Main tracking entry: - [Type] status: X | original: YYYY-MM-DD | current: YYYY-MM-DD | actual: Z
    m = re.match(r'^-\s*\[(.+?)\]\s*status:\s*(\S+)\s*\|\s*original:\s*(\S+)\s*\|\s*current:\s*(\S+)\s*\|\s*actual:\s*(\S+)$', stripped)
    if m:
        entry = {
            'type': m.group(1),
            'status': m.group(2),
            'original': m.group(3),
            'current': m.group(4),
            'actual': m.group(5) if m.group(5) != '-' else None,
            'delays': []
        }
        project['tracking_entries'].append(entry)
        continue

    # Delay sub-entry:   - delay#N: record_date | old_date → new_date | reason
    m = re.match(r'^\s*-\s*delay#(\d+):\s*(\S+)\s*\|\s*(\S+)\s*→\s*(\S+)\s*\|\s*(.*)$', stripped)
    if m and project['tracking_entries']:
        delay = {
            'num': int(m.group(1)),
            'recordDate': m.group(2),
            'oldDate': m.group(3),
            'newDate': m.group(4),
            'reason': m.group(5).strip() if m.group(5).strip() else ''
        }
        project['tracking_entries'][-1]['delays'].append(delay)
```

- [ ] **Step 3: Attach tracking data to milestones in build_milestone_data_js**

In `build_milestone_data_js()`, after building `js_milestones`, match tracking entries to milestones by type + positional order. Add this before building `js_projects`:

```python
for proj in cat['projects']:
    js_milestones = []
    # Build type counter for positional matching
    type_counts = {}
    for ms in proj['milestones']:
        t = ms['type']
        type_counts[t] = type_counts.get(t, 0) + 1
        ms_copy = {
            'date': ms['date'],
            'icon': ms['icon'],
            'type': ms['type'],
            'title': ms['title']
        }
        # Match tracking entry by type + position
        tracking_entries = proj.get('tracking_entries', [])
        pos = type_counts[t] - 1  # 0-indexed position among same-type milestones
        matching_entries = [e for e in tracking_entries if e['type'] == t]
        if pos < len(matching_entries):
            te = matching_entries[pos]
            ms_copy['tracking'] = {
                'status': te['status'],
                'original': te['original'],
                'current': te['current'],
                'actual': te['actual'],
                'delays': te['delays']
            }
        js_milestones.append(ms_copy)
    js_projects.append({
        'name': proj['name'],
        'assignee': proj['assignee'],
        'milestones': js_milestones
    })
```

- [ ] **Step 4: Test parsing with a sample markdown snippet**

Run a manual test:

```bash
cd /home/gaoby3/project/ukm-tracking && python -c "
from pathlib import Path
import sys
sys.path.insert(0, '.claude/skills/timeline-render/scripts')
from generate_html import parse_markdown, build_milestone_data_js
import json

# Create a minimal test markdown
test_md = '''# Key Milestones

## Test Cat

### Test Project (Dev)

#### Milestones
- [Req. lock] 2026-07-01: Req. lock
- [Go live] 2026-10-12: Go live

#### Status
- status: Green

#### Tracking
- [Req. lock] status: delayed | original: 2026-06-15 | current: 2026-07-01 | actual: -
  - delay#1: 2026-06-20 | 2026-06-15 → 2026-07-01 | 需求方延期
- [Go live] status: pending | original: 2026-10-12 | current: 2026-10-12 | actual: -
'''

with open('/tmp/test_tracking.md', 'w') as f:
    f.write(test_md)

cats = parse_markdown('/tmp/test_tracking.md')
js = build_milestone_data_js(cats)
print(js)
"
```

Expected output: MILESTONE_DATA JSON where `Req. lock` has `tracking.status: "delayed"` with one delay, and `Go live` has `tracking.status: "pending"` with no delays.

- [ ] **Step 5: Commit**

```bash
git add .claude/skills/timeline-render/scripts/generate_html.py
git commit -m "feat: parse Tracking section and attach tracking data to milestone JSON"
```

---

### Task 2: Add CSS for tracking visualization in template

**Files:**
- Modify: `.claude/skills/timeline-render/templates/milestone_template.html`

- [ ] **Step 1: Add CSS after the `.milestone-marker:hover` block (around line 365)**

Find the `}` closing `.milestone-marker:hover` block and add the following CSS:

```css
/* Tracking marker states */
.milestone-marker.ghost {
    opacity: 0.3;
    pointer-events: none;
}
.milestone-marker.on-time {
    color: #2E7D32;
}
.milestone-marker.delayed {
    color: var(--accent-pink);
}

/* Delay connector line */
.delay-connector {
    position: absolute;
    height: 0;
    border-top: 1.5px dashed var(--accent-pink);
    pointer-events: none;
    z-index: 2;
}

/* Tracking label below marker */
.tracking-label {
    position: absolute;
    font-size: 6px;
    white-space: nowrap;
    transform: translateX(-50%);
    pointer-events: none;
    z-index: 3;
    font-family: var(--font-body);
}
.tracking-label.on-time {
    color: #2E7D32;
}
.tracking-label.delayed {
    color: var(--accent-pink);
}
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/timeline-render/templates/milestone_template.html
git commit -m "feat: add CSS for ghost/delayed/on-time markers and delay connectors"
```

---

### Task 3: Update JS rendering for dual markers and connectors

**Files:**
- Modify: `.claude/skills/timeline-render/templates/milestone_template.html`

- [ ] **Step 1: Update renderSlides to include tracking data in data-milestones**

The `JSON.stringify(proj.milestones || [])` in `renderSlides` (line 782) already includes tracking data since the Python script now attaches it. No code change needed here — verify by checking the data flow.

- [ ] **Step 2: Rewrite renderAllMarkers to handle tracking status**

Replace the existing `renderAllMarkers` function (lines 802-842) with the new version:

```javascript
function renderAllMarkers() {
    document.querySelectorAll('.project-timeline').forEach(function(tl) {
        var raw = tl.getAttribute('data-milestones');
        if (!raw) return;
        var milestones = JSON.parse(raw);
        var validMarkers = milestones.filter(function(m) { return isValidMilestoneDate(m.date); });
        var projectName = tl.getAttribute('data-project-name') || '';
        var assignee = tl.getAttribute('data-assignee') || '';
        var project = { name: projectName, assignee: assignee };

        // Row stacking for same-date markers (only for primary markers, not ghosts)
        var dateSlots = {};
        validMarkers.forEach(function(m) {
            var displayDate = (m.tracking && m.tracking.status === 'delayed') ? m.tracking.current : m.date;
            if (!dateSlots[displayDate]) dateSlots[displayDate] = 0;
            m._row = dateSlots[displayDate];
            dateSlots[displayDate]++;
        });

        var maxRows = 1;
        Object.keys(dateSlots).forEach(function(k) { if (dateSlots[k] > maxRows) maxRows = dateSlots[k]; });
        var neededHeight = (6 + maxRows * 20);
        tl.style.minHeight = neededHeight + 'px';
        tl.parentElement.style.minHeight = neededHeight + 'px';

        validMarkers.forEach(function(m) {
            var tracking = m.tracking;

            if (tracking && tracking.status === 'delayed') {
                // --- Delayed: ghost at original + solid at current + connector ---
                var ghostPct = dateToPercent(tracking.original);
                var currentPct = dateToPercent(tracking.current);

                if (ghostPct !== null) {
                    // Ghost marker
                    var ghost = document.createElement('div');
                    ghost.className = 'milestone-marker ghost';
                    ghost.textContent = m.icon;
                    ghost.style.left = ghostPct + '%';
                    ghost.style.top = (4 + m._row * 20) + 'px';
                    tl.appendChild(ghost);

                    // Connector line
                    if (currentPct !== null && currentPct !== ghostPct) {
                        var connector = document.createElement('div');
                        connector.className = 'delay-connector';
                        var connLeft = Math.min(ghostPct, currentPct);
                        var connWidth = Math.abs(currentPct - ghostPct);
                        connector.style.left = connLeft + '%';
                        connector.style.width = connWidth + '%';
                        connector.style.top = (13 + m._row * 20) + 'px';
                        tl.appendChild(connector);
                    }
                }

                if (currentPct !== null) {
                    // Delayed marker (solid, red)
                    var marker = document.createElement('div');
                    marker.className = 'milestone-marker delayed';
                    marker.textContent = m.icon;
                    marker.style.left = currentPct + '%';
                    marker.style.top = (4 + m._row * 20) + 'px';
                    marker.addEventListener('mouseenter', function() { showTooltip(marker, m, project); });
                    marker.addEventListener('mouseleave', hideTooltip);
                    tl.appendChild(marker);

                    // Tracking label
                    var label = document.createElement('div');
                    label.className = 'tracking-label delayed';
                    label.textContent = 'delayed';
                    label.style.left = currentPct + '%';
                    label.style.top = (24 + m._row * 20) + 'px';
                    tl.appendChild(label);
                }
            } else if (tracking && tracking.status === 'on_time') {
                // --- On-time: solid green marker ---
                var pct = dateToPercent(tracking.actual || m.date);
                if (pct !== null) {
                    var marker = document.createElement('div');
                    marker.className = 'milestone-marker on-time';
                    marker.textContent = m.icon;
                    marker.style.left = pct + '%';
                    marker.style.top = (4 + m._row * 20) + 'px';
                    marker.addEventListener('mouseenter', function() { showTooltip(marker, m, project); });
                    marker.addEventListener('mouseleave', hideTooltip);
                    tl.appendChild(marker);

                    var label = document.createElement('div');
                    label.className = 'tracking-label on-time';
                    label.textContent = 'on time';
                    label.style.left = pct + '%';
                    label.style.top = (24 + m._row * 20) + 'px';
                    tl.appendChild(label);
                }
            } else {
                // --- Pending or no tracking: normal marker ---
                var pct = dateToPercent(m.date);
                if (pct !== null) {
                    var marker = document.createElement('div');
                    marker.className = 'milestone-marker';
                    marker.textContent = m.icon;
                    marker.style.left = pct + '%';
                    marker.style.top = (4 + m._row * 20) + 'px';
                    marker.addEventListener('mouseenter', function() { showTooltip(marker, m, project); });
                    marker.addEventListener('mouseleave', hideTooltip);
                    tl.appendChild(marker);
                }
            }
        });
    });
}
```

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/timeline-render/templates/milestone_template.html
git commit -m "feat: render dual markers, connectors, and status labels for tracked milestones"
```

---

### Task 4: Update tooltip to show tracking details

**Files:**
- Modify: `.claude/skills/timeline-render/templates/milestone_template.html`

- [ ] **Step 1: Update showTooltip function to include tracking info**

Replace the existing `showTooltip` function (lines 724-741) with:

```javascript
function showTooltip(marker, m, project) {
    var tracking = m.tracking;
    var html = '<span class="tt-icon">' + m.icon + '</span> <span class="tt-type">' + escapeHtml(m.type) + '</span>';
    html += '<div class="tt-date">' + m.date + '</div>';
    html += '<div class="tt-title">' + escapeHtml(m.title) + '</div>';

    if (tracking) {
        html += '<div style="margin-top:6px;padding-top:6px;border-top:1px solid #E0D8E0;font-size:10px;line-height:1.5;">';
        html += '<div>original: ' + tracking.original + '</div>';
        html += '<div>current: ' + tracking.current + '</div>';
        html += '<div>actual: ' + (tracking.actual || '-') + '</div>';
        var statusColor = tracking.status === 'on_time' ? '#2E7D32' : (tracking.status === 'delayed' ? '#E1251B' : '#666');
        html += '<div>status: <span style="color:' + statusColor + ';font-weight:600;">' + tracking.status + '</span></div>';
        if (tracking.delays && tracking.delays.length > 0) {
            html += '<div style="margin-top:4px;color:var(--accent-pink);">Delays:</div>';
            tracking.delays.forEach(function(d) {
                html += '<div style="font-size:9px;color:var(--text-muted);">  #' + d.num + ': ' + d.oldDate + ' → ' + d.newDate + (d.reason ? ' (' + escapeHtml(d.reason) + ')' : '') + '</div>';
            });
        }
        html += '</div>';
    }

    tooltip.innerHTML = html;
    tooltip.style.display = 'block';

    var rect = marker.getBoundingClientRect();
    var left = rect.left;
    var top = rect.bottom + 8;

    if (left + 300 > window.innerWidth - 12) left = rect.right - 300;
    if (top + 160 > window.innerHeight - 12) top = rect.top - 166;
    if (left < 12) left = 12;

    tooltip.style.left = left + 'px';
    tooltip.style.top = top + 'px';
}
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/timeline-render/templates/milestone_template.html
git commit -m "feat: show tracking details (delays, status) in milestone tooltip"
```

---

### Task 5: Write tests for tracking parsing

**Files:**
- Create: `tests/test_tracking_parser.py`

- [ ] **Step 1: Write unit tests**

```python
#!/usr/bin/env python3
"""Unit tests for Tracking section parsing in generate_html.py."""

import sys
import os
import tempfile
from pathlib import Path

# Add scripts dir to path
sys.path.insert(0, str(Path(__file__).parent.parent / '.claude' / 'skills' / 'timeline-render' / 'scripts'))
from generate_html import parse_markdown, build_milestone_data_js


def write_temp_md(content):
    """Write content to a temp markdown file, return path."""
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

    # Build JS data to verify tracking attachment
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
    # First Go live should be on_time
    assert '"status": "on_time"' in js
    # Second Go live should be delayed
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
    assert 'delay#1' not in js  # num field, not the raw text
    print("PASS: test_multiple_delays")


if __name__ == '__main__':
    test_parse_tracking_delayed()
    test_parse_tracking_on_time()
    test_parse_tracking_pending_no_delay()
    test_no_tracking_section()
    test_duplicate_milestone_types_match_positionally()
    test_multiple_delays()
    print("\nAll tests passed!")
```

- [ ] **Step 2: Run tests**

```bash
python tests/test_tracking_parser.py
```

Expected: All tests pass with "All tests passed!"

- [ ] **Step 3: Commit**

```bash
git add tests/test_tracking_parser.py
git commit -m "test: add unit tests for Tracking section parsing"
```

---

### Task 6: Update milestone-update SKILL.md — format docs and new operations

**Files:**
- Modify: `.claude/skills/milestone-update/SKILL.md`

- [ ] **Step 1: Add Tracking section format to the 格式规范 section**

After the "Status 字段格式" block, insert:

````markdown
### Tracking 字段格式

在 `#### Tracking` 下，每条里程碑追踪格式为：

```
#### Tracking
- [Type] status: pending | original: YYYY-MM-DD | current: YYYY-MM-DD | actual: -
- [Type] status: delayed | original: YYYY-MM-DD | current: YYYY-MM-DD | actual: -
  - delay#N: record_date | old_date → new_date | reason
```

- `status`: `pending`（未到截止日）/ `on_time`（按时完成）/ `delayed`（已延期）
- `original`: 最初计划日期
- `current`: 当前预计日期
- `actual`: 实际完成日期，`-` 表示未完成
- delay 子条目仅在 delay 时存在，记录每次日期变动的详细信息
- 里程碑类型（`[Type]`）用于匹配 `#### Milestones` 中的条目；同类型里程碑按出现顺序匹配
````

- [ ] **Step 2: Add new operation type "8. 追踪管理"**

After "### 7. 更新 Status 字段" block, insert:

````markdown
### 8. 追踪管理（Tracking）

当用户修改里程碑日期、记录实际完成时间、或补充 delay 原因时触发。

#### 新增操作

| 用户指令 | 行为 |
|---------|------|
| "record actual [type] [date]" | 设置 `actual` 字段，根据 actual vs original 自动判定 `on_time` 或 `delayed` |
| "explain delay [type] [delay#N] [原因]" | 更新对应 delay 子条目的原因字段 |
| "mark on_time [type] [日期]" | 手动标记按时完成，设置 actual=日期, status=on_time |

#### 注意事项

- 当删除里程碑时，同时删除对应的 tracking 条目
- 当新增里程碑时，可选择是否同时创建 pending 状态的 tracking 条目（默认不创建）
- Tracking 条目按里程碑类型匹配，同类型按出现顺序对应
- `#### Tracking` 区域是可选的，没有 tracking 数据的项目不影响正常使用
````

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/milestone-update/SKILL.md
git commit -m "docs: add tracking format and operations to milestone-update skill"
```

---

### Task 7: Update milestone-update SKILL.md — modify existing execution flow for auto-detection

**Files:**
- Modify: `.claude/skills/milestone-update/SKILL.md`

- [ ] **Step 1: Modify "### 3. 修改里程碑" to include tracking auto-detection**

Replace the current "### 3. 修改里程碑" section:

Old:
```
### 3. 修改里程碑

用户说"修改 XX"时：

1. 模糊匹配找到目标里程碑（支持按任务名、负责人、日期搜索）
2. 确认要修改的字段
3. 原地修改，保持格式不变
```

New:
````markdown
### 3. 修改里程碑

用户说"修改 XX"时：

1. 模糊匹配找到目标里程碑（支持按任务名、负责人、日期搜索）
2. 确认要修改的字段
3. **如果是修改日期，先记录旧日期**，再原地修改为新日期
4. **日期变更后自动检测 delay**：
   - 新日期 > 旧日期（延期）：
     a. 检查项目下是否存在 `#### Tracking` 区域，不存在则在 `#### Status` 之后创建
     b. 按里程碑类型 + 出现顺序匹配 tracking 条目
     c. 已有条目：更新 `current` 为新日期，追加 `delay#N` 子条目
     d. 无条目：新建 tracking 条目（status: delayed, original=旧日期, current=新日期, actual=-），追加 `delay#1` 子条目
     e. 用 AskUserQuestion 询问用户是否现在补充 delay 原因（可跳过）
   - 新日期 ≤ 旧日期（提前或不变）：
     a. 如果有 tracking 条目，同步更新 `current` 字段
     b. 不触发 delay 记录
````

- [ ] **Step 2: Modify "### 4. 删除里程碑" to include tracking cleanup**

Replace the current "### 4. 删除里程碑" section:

Old:
```
### 4. 删除里程碑

用户说"删除 XX"时：

1. 模糊匹配找到目标里程碑
2. 确认删除（显示将要删除的完整行）
3. 删除该行
```

New:
````markdown
### 4. 删除里程碑

用户说"删除 XX"时：

1. 模糊匹配找到目标里程碑
2. 确认删除（显示将要删除的完整行，如存在对应的 tracking 条目也一并展示）
3. 删除该里程碑行
4. 如果存在对应的 tracking 条目，同步删除（含 delay 子条目）；如果删除后 Tracking 区域为空，可选择是否移除整个 `#### Tracking` 区域
````

- [ ] **Step 3: Update Step 4 (执行变更) in the execution flow to mention tracking**

In the "## 执行步骤" section, find "### Step 4: 执行变更" and append tracking-related instructions.

After the line "使用 Edit 工具精确修改文件", add:

````markdown
   - **如果本次修改涉及日期变更且新日期 > 旧日期**，紧跟着执行 tracking 更新：
     1. 读取目标项目区域的 `#### Tracking` 是否存在
     2. 不存在 → 在 `#### Status` 之后创建 `#### Tracking` 区域
     3. 按类型+位置匹配 tracking 条目
     4. 创建/更新 tracking 条目 + delay 子条目
     5. 用 AskUserQuestion 询问 delay 原因（提供"跳过"选项）
````

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/milestone-update/SKILL.md
git commit -m "feat: add tracking auto-detection to milestone-update execution flow"
```

---

### Task 8: Integration test — full round-trip

**Files:**
- Create: (temporary, no new file)

- [ ] **Step 1: Create a test markdown with tracking data and generate HTML**

```bash
cd /home/gaoby3/project/ukm-tracking && python -c "
from pathlib import Path

test_md = '''# Key Milestones

## SSOT

### Test Project (Dev)

#### Milestones
- [Req. lock] 2026-07-01: Req. lock (delayed)
- [Req. Spec Sign off] 2026-06-30: Spec Sign off (on time)
- [Go live] 2026-10-12: Go live (pending)

#### Status
- status: Green

#### Tracking
- [Req. lock] status: delayed | original: 2026-06-15 | current: 2026-07-01 | actual: -
  - delay#1: 2026-06-20 | 2026-06-15 → 2026-07-01 | 需求方延期
- [Req. Spec Sign off] status: on_time | original: 2026-06-30 | current: 2026-06-30 | actual: 2026-06-30
- [Go live] status: pending | original: 2026-10-12 | current: 2026-10-12 | actual: -
'''

with open('/tmp/test_tracking_milestone.md', 'w') as f:
    f.write(test_md)

print('Test markdown written to /tmp/test_tracking_milestone.md')
"
```

- [ ] **Step 2: Run generate_html.py on the test markdown**

```bash
cd /home/gaoby3/project/ukm-tracking && python .claude/skills/timeline-render/scripts/generate_html.py /tmp/test_tracking_milestone.md /tmp/test_tracking_output.html
```

Expected: Script runs successfully, verification passes (1 project).

- [ ] **Step 3: Verify tracking data in generated HTML**

```bash
grep -c '"tracking"' /tmp/test_tracking_output.html
```

Expected: `3` (one per milestone)

```bash
grep -c '"status": "delayed"' /tmp/test_tracking_output.html
```

Expected: `1`

```bash
grep -c '"status": "on_time"' /tmp/test_tracking_output.html
```

Expected: `1`

```bash
grep -c '需求方延期' /tmp/test_tracking_output.html
```

Expected: `1`

- [ ] **Step 4: Verify backward compatibility — markdown without Tracking section**

Use the real `key milestone.md` (which has no `#### Tracking` yet) and verify HTML generates correctly:

```bash
cd /home/gaoby3/project/ukm-tracking && python .claude/skills/timeline-render/scripts/generate_html.py "key milestone.md" /tmp/test_no_tracking_output.html
```

Expected: Verification passes, no errors. Check that `tracking` is NOT in the output:

```bash
grep -c '"tracking"' /tmp/test_no_tracking_output.html || echo "0 (expected — no tracking data)"
```

Expected: `0` or grep returns nothing.

- [ ] **Step 5: Commit (no new files, just verification)**

No commit needed — this task is verification-only. If any issues found, fix the relevant code in earlier tasks.

---

### Task 9: Update README.md with tracking feature

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Update key milestone.md section to mention Tracking area**

After the `key milestone.md` format example (around line 50), add the Tracking section description:

```markdown
每个项目下可选的 `#### Tracking` 区域记录里程碑的 on-time/delay 状态：

```markdown
#### Tracking
- [Go live] status: delayed | original: 2026-06-15 | current: 2026-07-01 | actual: -
  - delay#1: 2026-06-20 | 2026-06-15 → 2026-07-01 | 需求方延期
```
```

Use Edit to insert after the code block ending with `- [里程碑][Type] YYYY-MM-DD: Title` (after line 51).

- [ ] **Step 2: Update milestone-update skill description in Skills table**

In the milestone-update row (around line 68), extend the trigger words and functionality to include tracking:

Original:
```
| `milestone-update` | "加一个里程碑"、"修改 milestone" | 在 key milestone.md 中增删改查里程碑 |
```

Replace with:
```
| `milestone-update` | "加一个里程碑"、"修改 milestone"、"record actual" | 在 key milestone.md 中增删改查里程碑，自动追踪 delay/on-time |
```

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: update README with tracking feature description"
```
