# Cockpit Gantt: Adopt milestone.html Design — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the simplified Gantt timeline in `project-cockpit.html` with the full-featured design from `milestone.html` — emoji markers, dynamic months, category grouping, today line, and hover cards.

**Architecture:** Single-file HTML modification. The Gantt section (lines 1240-1344) is replaced with a dynamic container rendered by JavaScript from `MILESTONE_DATA`. CSS additions style the new components (category headers, task rows, milestone markers, hover cards, today line). The project cards above remain unchanged.

**Tech Stack:** Vanilla HTML/CSS/JS — no frameworks, no build step.

---

### Task 1: Add CSS styles for the new Gantt components

**Files:**
- Modify: `project-cockpit.html:185` (insert before `</style>`)

- [ ] **Step 1: Add new CSS rules**

Insert the following CSS before the closing `</style>` tag at line 186. These styles are taken directly from `milestone.html` lines 58-131:

```css
        .gantt-wrapper { background: var(--bg-card); border: 1px solid var(--border-default); border-radius: var(--radius-lg); box-shadow: var(--shadow-md); overflow: hidden; position: relative; }

        .timeline-header { display: grid; grid-template-columns: 240px 1fr; padding: 12px 24px; background: var(--bg-muted); border-bottom: 1px solid var(--border-default); position: sticky; top: 0; z-index: 10; }
        .timeline-header .col-label { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; color: var(--text-muted); }
        .timeline-months { display: flex; position: relative; }
        .month { flex: 1; text-align: center; font-size: 12px; font-weight: 500; color: var(--text-secondary); padding: 4px 0; border-left: 1px solid var(--border-muted); }
        .month:first-child { border-left: none; }

        .category-section { border-bottom: 1px solid var(--border-muted); }
        .category-section:last-child { border-bottom: none; }
        .category-header { padding: 14px 24px; display: flex; justify-content: space-between; align-items: center; cursor: pointer; transition: background 0.15s ease; }
        .category-header:hover { background: var(--bg-muted); }
        .category-name { font-size: 14px; font-weight: 600; display: flex; align-items: center; gap: 10px; }
        .category-badge { font-size: 11px; font-weight: 500; padding: 2px 8px; border-radius: 10px; background: var(--bg-muted); color: var(--text-muted); }
        .category-toggle { font-size: 18px; color: var(--text-muted); transition: transform 0.2s ease; }
        .category-section.collapsed .category-toggle { transform: rotate(-90deg); }
        .category-section.collapsed .task-row { display: none; }

        .gantt-today-line { position: absolute; top: 0; bottom: 0; width: 2px; background: var(--red); z-index: 15; pointer-events: none; }
        .gantt-today-label { position: absolute; top: 0; transform: translateX(-50%); font-size: 10px; font-weight: 600; color: var(--red); background: var(--bg-card); padding: 2px 6px; border-radius: 4px; border: 1px solid var(--red); white-space: nowrap; z-index: 16; }

        .task-row { display: grid; grid-template-columns: 240px 1fr; padding: 10px 24px; border-top: 1px solid var(--border-muted); align-items: start; transition: background 0.15s ease; }
        .task-row:hover { background: var(--bg-muted); }
        .task-row[data-assignee]::after { content: attr(data-assignee); position: absolute; right: 80px; font-size: 11px; color: var(--text-muted); background: var(--bg-card); padding: 4px 10px; border-radius: 6px; border: 1px solid var(--border-default); box-shadow: var(--shadow-sm); opacity: 0; transition: opacity 0.15s ease; pointer-events: none; white-space: pre-line; }
        .task-row[data-assignee]:hover::after { opacity: 1; }

        .task-name { font-size: 13px; color: var(--text-primary); padding-right: 16px; display: flex; align-items: flex-start; gap: 6px; flex-wrap: wrap; }

        .task-timeline { position: relative; min-height: 28px; overflow: hidden; }

        .milestone-marker { position: absolute; font-size: 18px; cursor: pointer; transition: all 0.2s ease; line-height: 1; }
        .milestone-marker::before { content: attr(data-icon); }
        .milestone-marker:hover { transform: scale(1.2); }

        .milestone-card { position: fixed; display: none; background: var(--bg-card); border: 1px solid var(--border-default); border-radius: var(--radius-md); box-shadow: var(--shadow-md); padding: 10px 14px; font-size: 12px; line-height: 1.5; color: var(--text-primary); pointer-events: none; z-index: 1000; max-width: 280px; white-space: nowrap; }
        .milestone-card .card-icon { font-size: 16px; margin-right: 4px; }
        .milestone-card .card-type { font-weight: 600; }
        .milestone-card .card-date { color: var(--text-muted); font-family: 'JetBrains Mono', monospace; font-size: 11px; }
        .milestone-card .card-title { color: var(--text-secondary); margin-top: 2px; }

        .cat-ssot .category-header { border-left: 3px solid var(--blue); }
        .cat-ontology .category-header { border-left: 3px solid var(--green); }
        .cat-ka .category-header { border-left: 3px solid #BC4C00; }
        .cat-eval .category-header { border-left: 3px solid var(--purple); }
```

- [ ] **Step 2: Remove old Gantt CSS (lines 114-176)**

Delete the old timeline-related CSS rules that are being replaced:
- `.timeline-section` and `.timeline-section-header` (lines 114-128)
- `.tl-header-row`, `.tl-months` (lines 130-145)
- `.tl-row`, `.tl-project-name`, `.tl-timeline-area` (lines 147-161)
- `.tl-marker` and all its variants (lines 162-176)

Keep everything else in `<style>` intact.

- [ ] **Step 3: Add legend CSS**

Add this CSS for the legend component:

```css
        .legend { display: flex; gap: 20px; margin-bottom: 24px; flex-wrap: wrap; }
        .legend-item { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); }
```

- [ ] **Step 4: Verify in browser**

Open `project-cockpit.html` in a browser. The old Gantt section will be broken (CSS removed, HTML still references old classes) — this is expected. The cards above should still render correctly.

---

### Task 2: Replace static Gantt HTML with dynamic container + legend + data

**Files:**
- Modify: `project-cockpit.html:1240-1344` (replace the entire `.timeline-section` div)
- Modify: `project-cockpit.html:1238` (insert legend HTML before the new Gantt container)

- [ ] **Step 1: Insert legend HTML after the card list**

After the closing `</div>` of `.card-list` (line 1238), insert:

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

- [ ] **Step 2: Replace the old `.timeline-section` with the new Gantt container**

Replace lines 1240-1344 (the entire `<div class="timeline-section">...</div>`) with:

```html
    <div class="gantt-wrapper">
        <div class="gantt-today-line" id="todayLine"></div>
        <div class="gantt-today-label" id="todayLabel">Today</div>

        <div class="timeline-header">
            <div class="col-label">Project Name</div>
            <div class="timeline-months" id="timelineMonths"></div>
        </div>

        <div id="ganttContent"></div>
    </div>
```

- [ ] **Step 3: Insert `MILESTONE_DATA` before `</body>`**

Before the closing `</body>` tag (currently near the end of the file), insert the data array. Copy the `MILESTONE_DATA` from `milestone.html` lines 167-390 verbatim:

```html
    <script>
        var MILESTONE_DATA = [
            {
                id: 'ssot',
                name: 'SSOT',
                className: 'cat-ssot',
                projects: [
                    {
                        name: 'modular PD support downstream',
                        assignee: 'Jinrui',
                        milestones: [
                            { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: '90% of MBG Onboarding',
                        assignee: 'Theo+Jiayuan',
                        milestones: [
                            { date: '2026-07-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'ukm chatbot',
                        assignee: 'Jiayuan',
                        milestones: [
                            { date: '2026-07-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'KMP Migration: Feature & Knowledge',
                        assignee: 'David',
                        milestones: [
                            { date: '2026-06-15', icon: '🔑', type: 'Req. lock', title: 'Req. lock' },
                            { date: '2026-06-30', icon: '✍️', type: 'Req. Spec Sign off', title: 'Req. Spec Sign off' },
                            { date: '2026-10-12', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'KMP Migration - Ops Feature',
                        assignee: 'Alex',
                        milestones: [
                            { date: '2026-06-15', icon: '🔑', type: 'Req. lock', title: 'Req. lock' },
                            { date: '2026-06-30', icon: '✍️', type: 'Req. Spec Sign off', title: 'Req. Spec Sign off' },
                            { date: '2026-10-12', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'isg onboarding',
                        assignee: 'Cary',
                        milestones: [
                            { date: '2026-08-30', icon: '🔑', type: 'Req. lock', title: 'Req. lock' },
                            { date: '2026-09-30', icon: '✍️', type: 'Req. Spec Sign off', title: 'Req. Spec Sign off' },
                            { date: '2027-01-15', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'ISG Knowledge Governence',
                        assignee: 'Cary',
                        milestones: [
                            { date: '2026-08-30', icon: '🔑', type: 'Req. lock', title: 'Req. lock' },
                            { date: '2026-09-30', icon: '✍️', type: 'Req. Spec Sign off', title: 'Req. Spec Sign off' },
                            { date: '2027-01-15', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'ESS sunset',
                        assignee: 'Alex,GL',
                        milestones: [
                            { date: '2026-07-15', icon: '🔑', type: 'Req. lock', title: 'Req. lock' },
                            { date: '2026-07-30', icon: '✍️', type: 'Req. Spec Sign off', title: 'Req. Spec Sign off' },
                            { date: '2027-01-15', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'AI Editor',
                        assignee: 'Jiayuan',
                        milestones: [
                            { date: '2026-09-30', icon: '🔑', type: 'Req. lock', title: 'Req. lock' },
                            { date: '2026-10-30', icon: '✍️', type: 'Req. Spec Sign off', title: 'Req. Spec Sign off' },
                            { date: '2027-03-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    }
                ]
            },
            {
                id: 'ontology',
                name: 'Ontology',
                className: 'cat-ontology',
                projects: [
                    {
                        name: 'PC First Version Ontology, Ontology platform',
                        assignee: 'Alex,Jiayuan',
                        milestones: [
                            { date: '2026-10-12', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    }
                ]
            },
            {
                id: 'knowledge-agent',
                name: 'Knowledge Agent',
                className: 'cat-ka',
                projects: [
                    {
                        name: 'Lite Knowledge Agent Support superagent',
                        assignee: 'GL',
                        milestones: [
                            { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'Knowledge Quality: hotips;PD',
                        assignee: 'Jinrui',
                        milestones: [
                            { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'Knowledge Quality: How to',
                        assignee: 'Huanan',
                        milestones: [
                            { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'HCS Upgrade by Q',
                        assignee: 'Summer',
                        milestones: [
                            { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' },
                            { date: '2026-09-30', icon: '🚀', type: 'Go live', title: 'Go live' },
                            { date: '2026-12-30', icon: '🚀', type: 'Go live', title: 'Go live' },
                            { date: '2027-03-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'Knowledge Intent Taxonomy Build up',
                        assignee: 'Guanglun & Haodong',
                        milestones: [
                            { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'Ontology based KA Support Super Agent',
                        assignee: 'GL',
                        milestones: [
                            { date: '2026-06-15', icon: '🎯', type: 'MVP Design', title: 'MVP' },
                            { date: '2026-09-01', icon: '🧪', type: 'SIT', title: 'SIT' },
                            { date: '2026-09-16', icon: '✅', type: 'UAT', title: 'UAT' },
                            { date: '2026-10-12', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'Ontology based KA Support PD Guide',
                        assignee: 'Summer',
                        milestones: [
                            { date: '2026-06-15', icon: '🎯', type: 'MVP Design', title: 'MVP' },
                            { date: '2026-09-16', icon: '✅', type: 'UAT', title: 'UAT' },
                            { date: '2026-10-12', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'Ontology based KA Support Resolve App',
                        assignee: 'Boyuan',
                        milestones: [
                            { date: '2026-06-15', icon: '🔑', type: 'Req. lock', title: 'Req. lock' },
                            { date: '2026-06-01', icon: '✍️', type: 'Req. Spec Sign off', title: 'Req. Spec Sign off' },
                            { date: '2026-06-15', icon: '🎯', type: 'MVP Design', title: 'MVP' },
                            { date: '2026-09-01', icon: '🧪', type: 'SIT', title: 'SIT' },
                            { date: '2026-09-16', icon: '✅', type: 'UAT', title: 'UAT' },
                            { date: '2026-10-12', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'Ontology based KA Support LUPE',
                        assignee: 'Guanming/Linna',
                        milestones: [
                            { date: '2026-07-01', icon: '🔑', type: 'Req. lock', title: 'Req. lock' },
                            { date: '2026-07-15', icon: '✍️', type: 'Req. Spec Sign off', title: 'Req. Spec Sign off' },
                            { date: '2026-08-14', icon: '🎯', type: 'MVP Design', title: 'MVP' },
                            { date: '2027-01-15', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'Ontology based KA Support MBG Repair Bot',
                        assignee: 'Zhuyi',
                        milestones: [
                            { date: '2026-07-01', icon: '🔑', type: 'Req. lock', title: 'Req. lock' },
                            { date: '2026-07-15', icon: '✍️', type: 'Req. Spec Sign off', title: 'Req. Spec Sign off' },
                            { date: '2026-08-14', icon: '🎯', type: 'MVP Design', title: 'MVP' },
                            { date: '2027-01-15', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    }
                ]
            },
            {
                id: 'e2e-knowledge-eval',
                name: 'E2E Knowledge Eval',
                className: 'cat-eval',
                projects: [
                    {
                        name: 'KMAE Dashboard',
                        assignee: 'Team',
                        milestones: [
                            { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: '1st bad case verify',
                        assignee: 'Guanming+linna',
                        milestones: [
                            { date: '2026-09-01', icon: '🧪', type: 'SIT', title: 'SIT' },
                            { date: '2026-09-16', icon: '✅', type: 'UAT', title: 'UAT' },
                            { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    },
                    {
                        name: 'KMAE Datalake',
                        assignee: 'Mingliang',
                        milestones: [
                            { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' }
                        ]
                    }
                ]
            }
        ];
    </script>
```

- [ ] **Step 4: Verify in browser**

Open `project-cockpit.html`. The Gantt area will be empty (no JS rendering yet) but the legend and stats should show. Cards still render correctly.

---

### Task 3: Add JavaScript rendering functions

**Files:**
- Modify: `project-cockpit.html` (insert `<script>` block after the `MILESTONE_DATA` script)

- [ ] **Step 1: Add the rendering JavaScript**

Insert a new `<script>` block after the `MILESTONE_DATA` script (and before `</body>`). This is the full JS from `milestone.html` lines 392-717, adapted for this file:

```html
    <script>
        function parseMilestoneDate(dateStr) {
            if (!dateStr) return null;
            var value = String(dateStr).trim();
            if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return null;
            var parts = value.split('-');
            var year = parseInt(parts[0], 10);
            var month = parseInt(parts[1], 10);
            var day = parseInt(parts[2], 10);
            var date = new Date(year, month - 1, day);
            if (date.getFullYear() !== year || date.getMonth() !== month - 1 || date.getDate() !== day) return null;
            return date;
        }

        function isValidMilestoneDate(dateStr) {
            return parseMilestoneDate(dateStr) !== null;
        }

        function collectValidMilestones(categories) {
            var milestones = [];
            categories.forEach(function(category) {
                (category.projects || []).forEach(function(project) {
                    (project.milestones || []).forEach(function(milestone) {
                        if (!isValidMilestoneDate(milestone.date)) return;
                        milestones.push({
                            date: milestone.date,
                            dateObject: parseMilestoneDate(milestone.date),
                            icon: milestone.icon,
                            type: milestone.type,
                            title: milestone.title,
                            projectName: project.name,
                            categoryId: category.id
                        });
                    });
                });
            });
            milestones.sort(function(a, b) {
                return a.dateObject - b.dateObject;
            });
            return milestones;
        }

        function computeTimelineRange(validMilestones) {
            if (!validMilestones.length) {
                var today = new Date();
                return {
                    startDate: new Date(today.getFullYear(), today.getMonth() - 1, 1),
                    endDate: new Date(today.getFullYear(), today.getMonth() + 2, 0)
                };
            }
            var minDate = validMilestones[0].dateObject;
            var maxDate = validMilestones[0].dateObject;
            validMilestones.forEach(function(milestone) {
                if (milestone.dateObject < minDate) minDate = milestone.dateObject;
                if (milestone.dateObject > maxDate) maxDate = milestone.dateObject;
            });
            return {
                startDate: new Date(minDate.getFullYear(), minDate.getMonth() - 1, 1),
                endDate: new Date(maxDate.getFullYear(), maxDate.getMonth() + 2, 0)
            };
        }

        function formatYearMonth(date) {
            var year = date.getFullYear();
            var month = String(date.getMonth() + 1).padStart(2, '0');
            return year + '-' + month;
        }

        var VALID_MILESTONES = collectValidMilestones(MILESTONE_DATA);
        var TIMELINE_RANGE = computeTimelineRange(VALID_MILESTONES);
        var START_DATE = TIMELINE_RANGE.startDate;
        var END_DATE = TIMELINE_RANGE.endDate;
        var TOTAL_DAYS = (END_DATE - START_DATE) / (1000 * 60 * 60 * 24);
        var MARKER_BASE_TOP = 4;
        var MARKER_HEIGHT = 36;

        function renderTimelineMonths() {
            var monthsEl = document.getElementById('timelineMonths');
            if (!monthsEl) return;
            monthsEl.innerHTML = '';
            var current = new Date(START_DATE.getFullYear(), START_DATE.getMonth(), 1);
            var endMonth = new Date(END_DATE.getFullYear(), END_DATE.getMonth(), 1);
            while (current <= endMonth) {
                var monthEl = document.createElement('div');
                monthEl.className = 'month';
                monthEl.textContent = formatYearMonth(current);
                monthsEl.appendChild(monthEl);
                current = new Date(current.getFullYear(), current.getMonth() + 1, 1);
            }
        }

        function renderCategorySections() {
            var content = document.getElementById('ganttContent');
            if (!content) return;
            content.innerHTML = '';

            MILESTONE_DATA.forEach(function(category) {
                var projects = category.projects || [];
                if (!projects.length) return;

                var section = document.createElement('div');
                section.className = 'category-section ' + category.className;

                var header = document.createElement('div');
                header.className = 'category-header';
                header.setAttribute('onclick', 'toggleCategory(this)');

                var name = document.createElement('span');
                name.className = 'category-name';
                name.appendChild(document.createTextNode(category.name));

                var badge = document.createElement('span');
                badge.className = 'category-badge';
                badge.textContent = projects.length + ' project' + (projects.length === 1 ? '' : 's');
                name.appendChild(badge);

                var toggle = document.createElement('span');
                toggle.className = 'category-toggle';
                toggle.textContent = '▼';

                header.appendChild(name);
                header.appendChild(toggle);
                section.appendChild(header);

                projects.forEach(function(project) {
                    var row = document.createElement('div');
                    row.className = 'task-row';
                    row.setAttribute('data-assignee', project.assignee || '');

                    var taskName = document.createElement('div');
                    taskName.className = 'task-name';
                    taskName.textContent = project.name || '';

                    var timeline = document.createElement('div');
                    timeline.className = 'task-timeline';
                    timeline.setAttribute('data-milestones', JSON.stringify(project.milestones || []));

                    row.appendChild(taskName);
                    row.appendChild(timeline);
                    section.appendChild(row);
                });

                content.appendChild(section);
            });

            content.querySelectorAll('.task-timeline').forEach(renderTimeline);
        }

        function dateToPercent(dateStr) {
            var date = parseMilestoneDate(dateStr);
            if (!date) return null;
            var days = (date - START_DATE) / (1000 * 60 * 60 * 24);
            return (days / TOTAL_DAYS) * 100;
        }

        var milestoneCard = null;

        function initCard() {
            milestoneCard = document.createElement('div');
            milestoneCard.className = 'milestone-card';
            milestoneCard.innerHTML = '<span class="card-icon"></span> <span class="card-type"></span><div class="card-date"></div><div class="card-title"></div>';
            document.body.appendChild(milestoneCard);
        }

        function showCard(marker, m) {
            if (!milestoneCard) initCard();
            milestoneCard.querySelector('.card-icon').textContent = m.icon;
            milestoneCard.querySelector('.card-type').textContent = m.type;
            milestoneCard.querySelector('.card-date').textContent = m.date;
            milestoneCard.querySelector('.card-title').textContent = m.title;
            milestoneCard.style.display = 'block';

            var rect = marker.getBoundingClientRect();
            var cardRect = milestoneCard.getBoundingClientRect();

            var left = rect.left;
            var top = rect.bottom + 6;

            if (left + cardRect.width > window.innerWidth - 8) {
                left = rect.right - cardRect.width;
            }
            if (top + cardRect.height > window.innerHeight - 8) {
                top = rect.top - 6 - cardRect.height;
            }
            if (left < 8) left = 8;

            milestoneCard.style.left = left + 'px';
            milestoneCard.style.top = top + 'px';
        }

        function hideCard() {
            if (milestoneCard) milestoneCard.style.display = 'none';
        }

        function renderTimeline(timeline) {
            var raw = timeline.getAttribute('data-milestones');
            if (!raw) return;
            var milestones = JSON.parse(raw);
            if (!milestones.length) return;

            timeline.innerHTML = '';

            var dateSlots = {};
            milestones.forEach(function(m) {
                if (!dateSlots[m.date]) dateSlots[m.date] = 0;
                m._row = dateSlots[m.date];
                dateSlots[m.date]++;
            });

            var maxRows = 1;
            Object.keys(dateSlots).forEach(function(k) {
                if (dateSlots[k] > maxRows) maxRows = dateSlots[k];
            });

            timeline.style.minHeight = (MARKER_BASE_TOP + maxRows * MARKER_HEIGHT + 8) + 'px';

            milestones.forEach(function(m) {
                var pct = dateToPercent(m.date);
                if (pct === null) return;

                var marker = document.createElement('div');
                marker.className = 'milestone-marker';
                marker.setAttribute('data-date', m.date);
                marker.setAttribute('data-icon', m.icon);
                marker.setAttribute('data-type', m.type);
                marker.setAttribute('data-title', m.title);
                var markerTop = MARKER_BASE_TOP + m._row * MARKER_HEIGHT;
                marker.style.left = pct + '%';
                marker.style.top = markerTop + 'px';
                timeline.appendChild(marker);

                marker.addEventListener('mouseenter', function() {
                    showCard(marker, m);
                });
                marker.addEventListener('mouseleave', function() {
                    hideCard();
                });
            });
        }

        function toggleCategory(header) {
            header.parentElement.classList.toggle('collapsed');
        }

        function updateTodayLine() {
            var wrapper = document.querySelector('.gantt-wrapper');
            var monthsEl = document.getElementById('timelineMonths');
            var todayLine = document.getElementById('todayLine');
            var todayLabel = document.getElementById('todayLabel');
            if (!wrapper || !monthsEl || !todayLine || !todayLabel || !START_DATE || !END_DATE || !TOTAL_DAYS) return;

            var wrapperRect = wrapper.getBoundingClientRect();
            var monthsRect = monthsEl.getBoundingClientRect();

            var today = new Date();
            var yyyy = today.getFullYear();
            var mm = String(today.getMonth() + 1).padStart(2, '0');
            var dd = String(today.getDate()).padStart(2, '0');
            todayLabel.textContent = 'Today ' + yyyy + '-' + mm + '-' + dd;
            var days = (today - START_DATE) / (1000 * 60 * 60 * 24);
            var position = days / TOTAL_DAYS;
            var clampedPosition = Math.min(Math.max(position, 0), 1);

            var monthsAreaLeft = monthsRect.left - wrapperRect.left;
            var left = monthsAreaLeft + clampedPosition * monthsRect.width;

            todayLine.style.left = left + 'px';
            todayLabel.style.left = left + 'px';
            todayLabel.style.transform = position < 0 ? 'translateX(0)' : position > 1 ? 'translateX(-100%)' : 'translateX(-50%)';
        }

        renderTimelineMonths();
        renderCategorySections();
        updateTodayLine();
        window.addEventListener('resize', updateTodayLine);
    </script>
```

- [ ] **Step 2: Final browser verification**

Open `project-cockpit.html` in a browser and verify:
- Summary bar shows (Green 16, Yellow 6, Red 1, Review 7)
- Project cards render with status badges, risks, dependencies
- Legend shows milestone types with emoji
- Gantt has 4 category sections (SSOT, Ontology, Knowledge Agent, E2E Knowledge Eval)
- Each category is collapsible (click header to toggle)
- Milestone markers display as emoji at correct positions
- Hovering a marker shows a floating card with date/type/title
- "Today" red line appears at the correct position
- Today line updates on window resize

- [ ] **Step 3: Commit**

```bash
git add project-cockpit.html
git commit -m "feat: adopt milestone.html Gantt design in project-cockpit

Replace simplified diamond-marker Gantt with milestone.html's full design:
- Category-grouped rows (SSOT, Ontology, KA, E2E) with collapsible headers
- Emoji milestone markers (req lock, spec sign off, MVP, SIT, UAT, go live)
- Dynamic month headers computed from MILESTONE_DATA
- Today line with date label
- Interactive hover cards showing milestone details
- Legend for milestone types"
```
