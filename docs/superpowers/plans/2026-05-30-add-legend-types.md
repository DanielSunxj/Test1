# Add Legend Types Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add 3 new milestone types to the Gantt chart legend and remove the redundant MVP Solution Finish type.

**Architecture:** Modify the Python generator script to update type definitions and legend display logic, then update the markdown source data to replace deprecated type names.

**Tech Stack:** Python 3, HTML/CSS/JS (inlined in generated output)

---

### Task 1: Update Type Definitions in generate_html.py

**Files:**
- Modify: `/home/gaoby3/project/ukm-tracking/.claude/skills/html-update/scripts/generate_html.py:14-27`

- [ ] **Step 1: Remove MVP solution finish from MILESTONE_ICONS**

In `generate_html.py`, remove the line:
```python
'MVP solution finish': '🔬',
```

- [ ] **Step 2: Add new types to MILESTONE_ICONS**

Add these 3 entries to the `MILESTONE_ICONS` dictionary:
```python
MILESTONE_ICONS = {
    'Go live': '🚀',
    'MVP Design': '🎯',
    'MVP 设计方案': '🎯',
    'Req. lock': '🔑',
    'Req. Spec Sign off': '✍️',
    'MVP Finish': '🏆',
    'SIT': '🧪',
    'UAT': '✅',
}
```

- [ ] **Step 3: Remove MVP solution finish from MILESTONE_DISPLAY_NAMES**

In the `MILESTONE_DISPLAY_NAMES` dictionary, remove:
```python
'MVP solution finish': 'MVP Solution Finish',
```

The dictionary should now only contain:
```python
MILESTONE_DISPLAY_NAMES = {
    'MVP 设计方案': 'MVP Design',
}
```

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/html-update/scripts/generate_html.py
git commit -m "feat: update milestone type definitions - add Req. lock, Req. Spec Sign off, MVP Finish; remove MVP Solution Finish"
```

---

### Task 2: Update Legend Generation Logic

**Files:**
- Modify: `/home/gaoby3/project/ukm-tracking/.claude/skills/html-update/scripts/generate_html.py:142-150`

- [ ] **Step 1: Add LEGEND_ORDER constant**

Before the `build_html_data` function, add a constant defining the legend display order:
```python
# Legend display order (follows project flow)
LEGEND_ORDER = ['Req. lock', 'Req. Spec Sign off', 'MVP Design', 'MVP Finish', 'SIT', 'UAT', 'Go live']
```

- [ ] **Step 2: Replace legend generation logic**

Replace the current legend generation code (lines 142-150):
```python
    # 图例：只保留当前数据中存在的类型，使用英文显示名
    legend_items = []
    for ms_type in ['Go live', 'MVP Design', 'MVP 设计方案', 'MVP solution finish', 'SIT', 'UAT']:
        if ms_type in milestone_types_used:
            display_name = MILESTONE_DISPLAY_NAMES.get(ms_type, ms_type)
            legend_items.append({
                'icon': MILESTONE_ICONS[ms_type],
                'type': display_name
            })
```

With:
```python
    # 图例：显示所有已定义的类型，按流程顺序
    legend_items = []
    for ms_type in LEGEND_ORDER:
        display_name = MILESTONE_DISPLAY_NAMES.get(ms_type, ms_type)
        legend_items.append({
            'icon': MILESTONE_ICONS[ms_type],
            'type': display_name
        })
```

- [ ] **Step 3: Remove milestone_types_used set**

In the `build_html_data` function, remove the line that tracks used types:
```python
    milestone_types_used = set()
```

And remove the line inside the loop that adds to it:
```python
                milestone_types_used.add(ms['type'])
```

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/html-update/scripts/generate_html.py
git commit -m "feat: show all milestone types in legend regardless of data usage"
```

---

### Task 3: Update Markdown Source Data

**Files:**
- Modify: `/home/gaoby3/project/ukm-tracking/key milestone.md:60,67,74`

- [ ] **Step 1: Replace MVP solution finish with MVP Finish**

Change all 3 occurrences of `MVP solution finish` to `MVP Finish`:

Line 60:
```markdown
- [里程碑][MVP Finish] TBD: Ontology离线验证
```

Line 67:
```markdown
- [里程碑][MVP Finish] TBD: Ontology离线验证
```

Line 74:
```markdown
- [里程碑][MVP Finish] TBD: Ontology离线验证
```

- [ ] **Step 2: Commit**

```bash
git add "key milestone.md"
git commit -m "feat: update milestone types from MVP solution finish to MVP Finish"
```

---

### Task 4: Regenerate HTML and Verify

**Files:**
- Modify: `/home/gaoby3/project/ukm-tracking/milestone.html`

- [ ] **Step 1: Run the generator script**

```bash
cd /home/gaoby3/project/ukm-tracking
python .claude/skills/html-update/scripts/generate_html.py "key milestone.md" milestone.html
```

Expected output:
```
Parsing key milestone.md...
  Found 4 categories, 23 projects
Generating milestone.html...
Done! Open milestone.html in a browser

--- Verification ---
Markdown projects: 23
HTML projects:     23
Verification passed: all project names match!
```

- [ ] **Step 2: Verify legend in output HTML**

Check that the generated `milestone.html` contains all 7 legend items:
```html
<div class="legend">
    <div class="legend-item"><span>🔑</span><span>Req. lock</span></div>
    <div class="legend-item"><span>✍️</span><span>Req. Spec Sign off</span></div>
    <div class="legend-item"><span>🎯</span><span>MVP Design</span></div>
    <div class="legend-item"><span>🏆</span><span>MVP Finish</span></div>
    <div class="legend-item"><span>🧪</span><span>SIT</span></div>
    <div class="legend-item"><span>✅</span><span>UAT</span></div>
    <div class="legend-item"><span>🚀</span><span>Go live</span></div>
</div>
```

- [ ] **Step 3: Open in browser and visually verify**

Open `milestone.html` in a browser and confirm:
- All 7 legend items are visible in the correct order
- No "MVP Solution Finish" appears anywhere
- Existing milestones (Go live, MVP Design, UAT) still render correctly

- [ ] **Step 4: Commit generated HTML**

```bash
git add milestone.html
git commit -m "chore: regenerate milestone.html with updated legend types"
```
