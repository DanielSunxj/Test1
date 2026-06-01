# Dynamic Single-File Gantt Timeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make `milestone.html` a single-file data-driven gantt page that users can open directly in a browser while dynamically computing the timeline range, month header, summary stats, category sections, and task rows from one inlined JavaScript data source.

**Architecture:** Keep all data, rendering logic, and styling inside `milestone.html`. First introduce a single `MILESTONE_DATA` constant plus helpers that compute the date range, month labels, and summary stats from valid milestone dates with a one-month buffer on both sides. Then replace the hand-written category/task DOM with DOM generated from the same data source, and finally clamp the today indicator to the visible timeline edges while preserving the existing marker stacking, hover card, and collapse behavior.

**Tech Stack:** Static HTML + vanilla JavaScript + manual browser verification

---

## File Map

| File | Action | Purpose |
|------|--------|---------|
| `milestone.html` | Modify | Replace duplicated hard-coded shell content and hand-written rows with a single inlined data source and dynamic render flow |

---

### Task 1: Derive the page shell and timeline bounds from inline data

**Files:**
- Modify: `milestone.html:137-189`
- Modify: `milestone.html:315-453`
- Test: manual browser verification for `milestone.html`

- [ ] **Step 1: Reproduce the current fixed shell before editing**

Open `milestone.html` directly in a browser from the local filesystem.

Expected before any code change:
- Subtitle is fixed to `Project Milestones & Progress Tracking · 2026-05 to 2027-03`
- Summary cards are fixed at `23`, `4`, `0601`, and `~11 months`
- Month header is fixed from `2026-05` through `2027-03`
- The task rows still render from hand-written HTML instead of a shared data structure

- [ ] **Step 2: Replace the fixed subtitle, stats, and month header contents with dynamic containers**

In `milestone.html`, replace the existing shell block with this HTML:

```html
        <div class="page-header">
            <h1>UKM Milestones</h1>
            <p id="pageSubtitle"></p>
        </div>

        <div class="stats-bar" id="statsBar"></div>

        <div class="legend">
            <div class="legend-item"><span>🔑</span><span>Req. lock</span></div>
            <div class="legend-item"><span>✍️</span><span>Req. Spec Sign off</span></div>
            <div class="legend-item"><span>🎯</span><span>MVP Design</span></div>
            <div class="legend-item"><span>🏆</span><span>MVP Finish</span></div>
            <div class="legend-item"><span>🧪</span><span>SIT</span></div>
            <div class="legend-item"><span>✅</span><span>UAT</span></div>
            <div class="legend-item"><span>🚀</span><span>Go live</span></div>
        </div>

        <div class="gantt-wrapper">
            <div class="gantt-today-line" id="todayLine"></div>
            <div class="gantt-today-label" id="todayLabel">Today</div>

            <div class="timeline-header">
                <div class="col-label">Project Name</div>
                <div class="timeline-months" id="timelineMonths"></div>
            </div>
```

Do not remove the existing category sections yet; Task 2 will replace them after the dynamic shell is already working.

- [ ] **Step 3: Replace the fixed timeline constants with a single inlined dataset and computed bounds globals**

At the start of the `<script>` block, replace:

```javascript
        var START_DATE = new Date(2026, 4, 1);
        var END_DATE = new Date(2027, 2, 31);
        var TOTAL_DAYS = (END_DATE - START_DATE) / (1000 * 60 * 60 * 24);
        var MARKER_BASE_TOP = 4;
        var MARKER_HEIGHT = 36;
```

with:

```javascript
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
                id: 'ka',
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
                id: 'eval',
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

        var START_DATE;
        var END_DATE;
        var TOTAL_DAYS;
        var MARKER_BASE_TOP = 4;
        var MARKER_HEIGHT = 36;
```

- [ ] **Step 4: Add the dynamic date, stats, and month-header helpers**

Immediately after the constants above, insert these functions:

```javascript
        function parseMilestoneDate(dateStr) {
            if (!dateStr || dateStr === 'TBD') return null;
            var match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(dateStr);
            if (!match) return null;
            return new Date(parseInt(match[1], 10), parseInt(match[2], 10) - 1, parseInt(match[3], 10));
        }

        function getAllProjects() {
            var projects = [];
            MILESTONE_DATA.forEach(function(category) {
                (category.projects || []).forEach(function(project) {
                    projects.push(project);
                });
            });
            return projects;
        }

        function getValidMilestones() {
            var milestones = [];
            getAllProjects().forEach(function(project) {
                (project.milestones || []).forEach(function(milestone) {
                    var date = parseMilestoneDate(milestone.date);
                    if (!date) return;
                    milestones.push({
                        date: date,
                        rawDate: milestone.date,
                        icon: milestone.icon,
                        type: milestone.type,
                        title: milestone.title
                    });
                });
            });
            return milestones;
        }

        function computeTimelineBounds(validMilestones) {
            var today = new Date();

            if (!validMilestones.length) {
                START_DATE = new Date(today.getFullYear(), today.getMonth() - 1, 1);
                END_DATE = new Date(today.getFullYear(), today.getMonth() + 2, 0);
                TOTAL_DAYS = Math.max(1, (END_DATE - START_DATE) / (1000 * 60 * 60 * 24));
                return;
            }

            var earliest = validMilestones[0].date;
            var latest = validMilestones[0].date;

            validMilestones.forEach(function(milestone) {
                if (milestone.date < earliest) earliest = milestone.date;
                if (milestone.date > latest) latest = milestone.date;
            });

            START_DATE = new Date(earliest.getFullYear(), earliest.getMonth() - 1, 1);
            END_DATE = new Date(latest.getFullYear(), latest.getMonth() + 2, 0);
            TOTAL_DAYS = Math.max(1, (END_DATE - START_DATE) / (1000 * 60 * 60 * 24));
        }

        function formatMonthKey(date) {
            var mm = String(date.getMonth() + 1).padStart(2, '0');
            return date.getFullYear() + '-' + mm;
        }

        function formatShortDate(date) {
            var mm = String(date.getMonth() + 1).padStart(2, '0');
            var dd = String(date.getDate()).padStart(2, '0');
            return mm + dd;
        }

        function getNearestMilestoneLabel(validMilestones) {
            var today = new Date();
            var todayFloor = new Date(today.getFullYear(), today.getMonth(), today.getDate());
            var nearest = null;

            validMilestones.forEach(function(milestone) {
                if (milestone.date < todayFloor) return;
                if (!nearest || milestone.date < nearest.date) nearest = milestone;
            });

            return nearest ? formatShortDate(nearest.date) : 'N/A';
        }

        function getTimeSpanLabel() {
            var monthCount = (END_DATE.getFullYear() - START_DATE.getFullYear()) * 12 + (END_DATE.getMonth() - START_DATE.getMonth()) + 1;
            return '~' + monthCount + ' month' + (monthCount === 1 ? '' : 's');
        }

        function renderPageSubtitle() {
            document.getElementById('pageSubtitle').textContent = 'Project Milestones & Progress Tracking · ' + formatMonthKey(START_DATE) + ' to ' + formatMonthKey(END_DATE);
        }

        function renderStatsBar(validMilestones) {
            var stats = [
                { label: 'Total Projects', value: String(getAllProjects().length), className: 'blue' },
                { label: 'Categories', value: String(MILESTONE_DATA.length), className: 'green' },
                { label: 'Nearest Milestone', value: getNearestMilestoneLabel(validMilestones), className: 'orange' },
                { label: 'Time Span', value: getTimeSpanLabel(), className: 'purple' }
            ];

            document.getElementById('statsBar').innerHTML = stats.map(function(stat) {
                return '<div class="stat-card">' +
                    '<div class="label">' + stat.label + '</div>' +
                    '<div class="value ' + stat.className + '">' + stat.value + '</div>' +
                '</div>';
            }).join('');
        }

        function renderMonthHeader() {
            var monthsEl = document.getElementById('timelineMonths');
            monthsEl.innerHTML = '';

            var cursor = new Date(START_DATE.getFullYear(), START_DATE.getMonth(), 1);
            while (cursor <= END_DATE) {
                var monthEl = document.createElement('div');
                monthEl.className = 'month';
                monthEl.textContent = formatMonthKey(cursor);
                monthsEl.appendChild(monthEl);
                cursor = new Date(cursor.getFullYear(), cursor.getMonth() + 1, 1);
            }
        }

        function renderStaticShell() {
            var validMilestones = getValidMilestones();
            computeTimelineBounds(validMilestones);
            renderPageSubtitle();
            renderStatsBar(validMilestones);
            renderMonthHeader();
        }
```

Keep `dateToPercent()` and the existing marker/card logic below these helpers for now.

- [ ] **Step 5: Replace the old startup sequence so the shell renders from data before the existing rows are drawn**

At the bottom of the script, replace:

```javascript
        // Render all timelines
        document.querySelectorAll('.task-timeline').forEach(renderTimeline);
        updateTodayLine();
        window.addEventListener('resize', updateTodayLine);
```

with:

```javascript
        renderStaticShell();
        document.querySelectorAll('.task-timeline').forEach(renderTimeline);
        updateTodayLine();
        window.addEventListener('resize', updateTodayLine);
```

- [ ] **Step 6: Reload the file directly and verify the shell is now derived from data**

Refresh `milestone.html` in the browser.

Expected after Task 1:
- Subtitle range is computed from `MILESTONE_DATA`
- Summary card values are generated from `MILESTONE_DATA`
- Month header expands from dynamic `START_DATE` and `END_DATE`
- Existing hand-written task rows still render as before
- The page still works when opened directly from the filesystem

- [ ] **Step 7: Commit**

```bash
git add milestone.html
git commit -m "feat: derive gantt shell from inline milestone data"
```

---

### Task 2: Render category sections and task rows from the same data source

**Files:**
- Modify: `milestone.html:192-312`
- Modify: `milestone.html:372-453`
- Test: manual browser verification for `milestone.html`

- [ ] **Step 1: Replace the hand-written category markup with one container**

In `milestone.html`, replace everything from the first `<!-- SSOT -->` comment through the closing `</div>` for the final category section with:

```html
            <div id="categorySections"></div>
```

The `gantt-wrapper` and the rest of the page stay in place.

- [ ] **Step 2: Add the category and task-row renderer**

Insert these functions above `renderTimeline()`:

```javascript
        function formatProjectCount(count) {
            return count + ' project' + (count === 1 ? '' : 's');
        }

        function renderCategorySections() {
            var container = document.getElementById('categorySections');
            container.innerHTML = '';

            MILESTONE_DATA.forEach(function(category) {
                if (!category.projects || !category.projects.length) return;

                var section = document.createElement('div');
                section.className = 'category-section ' + (category.className || '');

                var header = document.createElement('div');
                header.className = 'category-header';
                header.onclick = function() {
                    toggleCategory(this);
                };

                var categoryName = document.createElement('span');
                categoryName.className = 'category-name';
                categoryName.appendChild(document.createTextNode(category.name));

                var badge = document.createElement('span');
                badge.className = 'category-badge';
                badge.textContent = formatProjectCount(category.projects.length);
                categoryName.appendChild(badge);

                var toggle = document.createElement('span');
                toggle.className = 'category-toggle';
                toggle.textContent = '▼';

                header.appendChild(categoryName);
                header.appendChild(toggle);
                section.appendChild(header);

                category.projects.forEach(function(project) {
                    var row = document.createElement('div');
                    row.className = 'task-row';
                    row.setAttribute('data-assignee', project.assignee);

                    var taskName = document.createElement('div');
                    taskName.className = 'task-name';
                    taskName.textContent = project.name;

                    var timeline = document.createElement('div');
                    timeline.className = 'task-timeline';
                    timeline.setAttribute('data-milestones', JSON.stringify(project.milestones || []));

                    row.appendChild(taskName);
                    row.appendChild(timeline);
                    section.appendChild(row);
                });

                container.appendChild(section);
            });
        }
```

- [ ] **Step 3: Replace the bootstrap so the full page renders from data before timelines are drawn**

Replace the current startup block with:

```javascript
        function renderPage() {
            var validMilestones = getValidMilestones();
            computeTimelineBounds(validMilestones);
            renderPageSubtitle();
            renderStatsBar(validMilestones);
            renderMonthHeader();
            renderCategorySections();
            document.querySelectorAll('.task-timeline').forEach(renderTimeline);
            updateTodayLine();
        }

        renderPage();
        window.addEventListener('resize', updateTodayLine);
```

Delete the earlier `renderStaticShell();` startup call once `renderPage()` is in place.

- [ ] **Step 4: Reload the file directly and verify the rows now come from `MILESTONE_DATA`**

Refresh `milestone.html` in the browser.

Expected after Task 2:
- There are 4 generated category sections
- Category badges read `9 projects`, `1 project`, `10 projects`, and `3 projects`
- There are 23 generated task rows total
- Marker hover cards still work
- Same-date markers still stack correctly
- Category collapse still works
- No hand-written task row HTML remains in the file

- [ ] **Step 5: Commit**

```bash
git add milestone.html
git commit -m "feat: render gantt rows from inline milestone data"
```

---

### Task 3: Clamp the today indicator and verify edge cases with direct-open HTML

**Files:**
- Modify: `milestone.html:427-447`
- Test: manual browser verification for `milestone.html`

- [ ] **Step 1: Update `updateTodayLine()` to clamp the visible indicator within the timeline range**

Replace the existing `updateTodayLine()` function with:

```javascript
        function updateTodayLine() {
            var wrapper = document.querySelector('.gantt-wrapper');
            var monthsEl = document.getElementById('timelineMonths');
            if (!wrapper || !monthsEl || !START_DATE || !END_DATE || !TOTAL_DAYS) return;

            var wrapperRect = wrapper.getBoundingClientRect();
            var monthsRect = monthsEl.getBoundingClientRect();

            var today = new Date();
            var yyyy = today.getFullYear();
            var mm = String(today.getMonth() + 1).padStart(2, '0');
            var dd = String(today.getDate()).padStart(2, '0');
            document.getElementById('todayLabel').textContent = 'Today ' + yyyy + '-' + mm + '-' + dd;

            var days = (today - START_DATE) / (1000 * 60 * 60 * 24);
            var position = days / TOTAL_DAYS;
            if (position < 0) position = 0;
            if (position > 1) position = 1;

            var monthsAreaLeft = monthsRect.left - wrapperRect.left;
            var left = monthsAreaLeft + position * monthsRect.width;

            document.getElementById('todayLine').style.left = left + 'px';
            document.getElementById('todayLabel').style.left = left + 'px';
        }
```

Do not add timers or midnight refresh logic.

- [ ] **Step 2: Verify the page still works when opened directly as `file://`**

Open `milestone.html` directly from the filesystem again.

Expected:
- The page loads with no server involved
- The subtitle, summary cards, months, categories, and rows all render
- The today label shows the current local date
- The today line is positioned correctly for the current range

- [ ] **Step 3: Verify the dynamic month-buffer rule by mutating the dataset in DevTools, then refreshing**

In the browser DevTools console, run:

```javascript
MILESTONE_DATA[0].projects[0].milestones[0].date = '2026-04-15';
MILESTONE_DATA[0].projects[8].milestones[2].date = '2027-05-10';
renderPage();
```

Expected:
- Earliest valid milestone becomes April 2026, so the rendered range starts at `2026-03`
- Latest valid milestone becomes May 2027, so the rendered range ends at `2027-06`
- Subtitle and month header both expand to the new buffered range

Then refresh the browser tab to restore the original file contents.

- [ ] **Step 4: Verify clamping and no-valid-date fallback in DevTools, then refresh**

First test clamping with a future-only dataset:

```javascript
MILESTONE_DATA = [
  {
    id: 'future',
    name: 'SSOT',
    className: 'cat-ssot',
    projects: [
      {
        name: 'Far Future Project',
        assignee: 'Team',
        milestones: [
          { date: '2027-12-15', icon: '🚀', type: 'Go live', title: 'Go live' }
        ]
      }
    ]
  }
];
renderPage();
```

Expected:
- Range becomes `2027-11` to `2028-01`
- Today label still shows the current local date
- Today line is pinned to the left edge of the month area because today is before the rendered range

Then test the no-valid-date fallback:

```javascript
MILESTONE_DATA = [
  {
    id: 'empty',
    name: 'SSOT',
    className: 'cat-ssot',
    projects: [
      {
        name: 'No Date Project',
        assignee: 'Team',
        milestones: [
          { date: 'TBD', icon: '🚀', type: 'Go live', title: 'Pending' }
        ]
      }
    ]
  }
];
renderPage();
```

Expected:
- Rendered range falls back to current month ±1 month
- `Nearest Milestone` shows `N/A`
- The project row renders with no markers
- The page does not crash

Refresh the browser tab again to restore the original file data.

- [ ] **Step 5: Final regression pass on the real dataset**

After refreshing back to the original file, verify:
- `Nearest Milestone` shows `0601` for the current real dataset
- `Time Span` still reflects the buffered dynamic range
- Marker hover cards still appear and hide correctly
- Same-date stacks still render vertically
- Category collapse still works
- `TBD` milestones still do not render as markers

- [ ] **Step 6: Commit**

```bash
git add milestone.html
git commit -m "feat: clamp today indicator inside gantt timeline"
```

---

## Notes

- Keep the implementation inside `milestone.html`; do not add JSON files, fetches, modules, or build tooling.
- Preserve the existing `var` + function style so the file stays consistent.
- Keep `renderTimeline()`, the floating card tooltip logic, and same-date stacking intact unless a small adjustment is required to work with generated rows.
- Do not change the legend or visual styling beyond what is needed for dynamic rendering.

## Self-Review

- **Spec coverage:** Task 1 covers the single inlined data source, dynamic date bounds, dynamic month header, dynamic subtitle, and summary stats. Task 2 covers auto-rendered category sections and task rows from that same data. Task 3 covers direct-open HTML behavior, today-line clamping, nearest-milestone fallback, and manual verification of buffered date-range changes.
- **Placeholder scan:** No TBD/TODO placeholders remain in the plan. All code snippets, file paths, expected results, and commit messages are concrete.
- **Type consistency:** The plan consistently uses `MILESTONE_DATA`, `renderPage()`, `renderCategorySections()`, `START_DATE`, `END_DATE`, `TOTAL_DAYS`, `renderTimeline()`, and `updateTodayLine()` across all tasks.
