# PPT Slide Milestone HTML Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild milestone.html as full-viewport PPT-style slides with gradient presentation aesthetic using frontend-design.

**Architecture:** Single-file HTML with embedded CSS and JS. Each category renders as a 100vh slide with gradient background + white Gantt card. Data layer (MILESTONE_DATA, date utils) ports from existing milestone.html. Rendering rebuilt from scratch for the gradient slide layout.

**Tech Stack:** HTML5, CSS3 (custom properties, flexbox, gradients), vanilla JavaScript (no frameworks)

---

## File Structure

| File | Action | Responsibility |
|------|--------|---------------|
| `milestone.html` | Rewrite | Single-file PPT slide Gantt chart |

No other files changed. The data (`MILESTONE_DATA`) stays in the same file.

---

### Task 1: HTML Shell + CSS Theme System

**Files:**
- Rewrite: `milestone.html`

- [ ] **Step 1: Write the HTML skeleton and CSS theme**

Write the minimal HTML shell with all CSS. No JS yet — just a static test slide to verify the gradient background, white card, and typography.

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UKM Milestones — PPT Slides</title>
    <style>
        :root {
            --slide-padding: 40px;
            --card-radius: 16px;
            --card-padding: 28px 36px;
            --row-height: 40px;
            --font-project: 12px;
            --font-month: 9px;
            --font-marker: 14px;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }

        html { scroll-behavior: smooth; }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif;
            background: #0d0d0d;
            color: #1a1a2e;
        }

        .slide {
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            padding: var(--slide-padding);
            position: relative;
        }

        /* Category gradient themes */
        .slide-ssot      { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .slide-ontology  { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); }
        .slide-ka        { background: linear-gradient(135deg, #f2994a 0%, #f2c94c 100%); }
        .slide-eval      { background: linear-gradient(135deg, #e94e77 0%, #f2709c 100%); }

        /* Header */
        .slide-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 24px;
            flex-shrink: 0;
        }

        .slide-header-left .cat-label {
            font-size: 12px;
            font-weight: 500;
            color: rgba(255,255,255,0.55);
            text-transform: uppercase;
            letter-spacing: 2px;
        }

        .slide-header-left .cat-name {
            font-size: 32px;
            font-weight: 700;
            color: #fff;
            margin-top: 4px;
            letter-spacing: -0.5px;
        }

        .slide-header-right {
            display: flex;
            gap: 12px;
        }

        .stat-badge {
            background: rgba(255,255,255,0.14);
            backdrop-filter: blur(8px);
            border-radius: 10px;
            padding: 10px 18px;
            text-align: center;
            min-width: 70px;
        }

        .stat-badge .stat-value {
            font-size: 20px;
            font-weight: 700;
            color: #fff;
            font-family: 'SF Mono', 'JetBrains Mono', monospace;
        }

        .stat-badge .stat-label {
            font-size: 8px;
            font-weight: 500;
            color: rgba(255,255,255,0.55);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-top: 1px;
        }

        /* Gantt card */
        .gantt-card {
            flex: 1;
            background: #fff;
            border-radius: var(--card-radius);
            padding: var(--card-padding);
            box-shadow: 0 8px 40px rgba(0,0,0,0.12);
            display: flex;
            flex-direction: column;
            overflow: hidden;
            min-height: 0;
        }

        /* Timeline header */
        .timeline-header {
            display: flex;
            border-bottom: 2px solid #f0f0f5;
            padding-bottom: 8px;
            margin-bottom: 4px;
            font-size: var(--font-month);
            font-weight: 600;
            color: #999;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            flex-shrink: 0;
        }

        .timeline-header .project-col { width: 240px; flex-shrink: 0; }

        .timeline-header .months-col {
            flex: 1;
            display: flex;
        }

        .timeline-header .months-col span { flex: 1; text-align: center; }

        /* Project rows */
        .gantt-rows { flex: 1; overflow-y: auto; }

        .project-row {
            display: flex;
            align-items: center;
            height: var(--row-height);
            border-bottom: 1px solid #fafafc;
            font-size: var(--font-project);
            transition: background 0.15s;
        }

        .project-row:hover { background: #f8f7ff; }

        .project-name {
            width: 240px;
            flex-shrink: 0;
            font-weight: 500;
            color: #2c2c3a;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            padding-right: 12px;
        }

        .project-timeline {
            flex: 1;
            position: relative;
            height: 100%;
        }

        /* Milestone markers */
        .milestone-marker {
            position: absolute;
            font-size: var(--font-marker);
            cursor: pointer;
            transition: transform 0.15s;
            line-height: 1;
            z-index: 10;
        }

        .milestone-marker:hover { transform: scale(1.3); z-index: 20; }

        /* Today line */
        .today-line {
            position: absolute;
            top: 0; bottom: 0;
            width: 2px;
            background: #e94560;
            z-index: 15;
            pointer-events: none;
        }

        .today-label {
            position: absolute;
            top: -14px;
            transform: translateX(-50%);
            font-size: 7px;
            font-weight: 600;
            color: #e94560;
            background: #fff;
            padding: 1px 4px;
            border-radius: 3px;
            border: 1px solid #e94560;
            white-space: nowrap;
            z-index: 16;
            font-family: 'SF Mono', monospace;
        }

        /* Tooltip */
        .tooltip {
            position: fixed;
            display: none;
            background: #1a1a2e;
            color: #fff;
            border-radius: 10px;
            padding: 10px 16px;
            font-size: 12px;
            line-height: 1.6;
            pointer-events: none;
            z-index: 1000;
            box-shadow: 0 6px 24px rgba(0,0,0,0.25);
            max-width: 300px;
        }

        .tooltip .tt-icon { font-size: 18px; }
        .tooltip .tt-type { font-weight: 600; }
        .tooltip .tt-date { color: #aaa; font-family: 'SF Mono', monospace; font-size: 11px; }
        .tooltip .tt-title { color: #ccc; margin-top: 2px; }

        /* Footer */
        .slide-footer {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-top: 20px;
            color: rgba(255,255,255,0.4);
            font-size: 10px;
            flex-shrink: 0;
        }

        /* Legend bar */
        .legend-bar {
            background: #1a1a2e;
            padding: 8px 40px;
            display: flex;
            gap: 18px;
            font-size: 10px;
            color: #aaa;
            flex-wrap: wrap;
        }
    </style>
</head>
<body>
    <!-- Legend -->
    <div class="legend-bar" id="legendBar"></div>

    <!-- Slides container -->
    <div id="slidesContainer"></div>

    <!-- Tooltip -->
    <div class="tooltip" id="tooltip"></div>
</body>
</html>
```

- [ ] **Step 2: Verify file is valid HTML**

Run: open milestone.html in browser — should show an empty dark page (no slides rendered yet).

- [ ] **Step 3: Commit**

```bash
git add milestone.html
git commit -m "feat: add PPT-slide HTML shell with CSS theme and gradient system"
```

---

### Task 2: Port MILESTONE_DATA

**Files:**
- Modify: `milestone.html`

- [ ] **Step 1: Add MILESTONE_DATA to the JS**

Copy the exact `MILESTONE_DATA` array from the current milestone.html. Insert it inside a `<script>` tag before `</body>`.

```html
<script>
var MILESTONE_DATA = [
    {
        "id": "ssot",
        "name": "SSOT",
        "className": "slide-ssot",
        "projects": [
            {"name":"modular PD support downstream","assignee":"Jinrui","milestones":[{"date":"2026-06-15","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2026-06-30","icon":"🧪","type":"SIT","title":"SIT with Super Agent"},{"date":"2026-10-12","icon":"🚀","type":"Go live","title":"Go live with KA"}]},
            {"name":"90% of MBG Onboarding","assignee":"Theo+Jiayuan","milestones":[{"date":"2026-07-30","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"ukm chatbot","assignee":"Jiayuan","milestones":[{"date":"2026-07-30","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"KMP Migration: Feature & Knowledge","assignee":"David","milestones":[{"date":"2026-06-15","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-06-30","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2026-10-12","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"KMP Migration - Ops Feature","assignee":"Alex","milestones":[{"date":"2026-06-15","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-06-30","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2026-10-12","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"ISG Onboarding","assignee":"Cary","milestones":[{"date":"2026-08-30","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-09-30","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2027-01-15","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"ISG Knowledge Governence","assignee":"Cary","milestones":[{"date":"2026-08-30","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-09-30","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2027-01-15","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"ESS sunset","assignee":"Alex,GL","milestones":[{"date":"2026-07-15","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-07-30","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2027-01-15","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"AI Editor","assignee":"Jiayuan","milestones":[{"date":"2026-09-30","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-10-30","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2027-03-30","icon":"🚀","type":"Go live","title":"Go live"}]}
        ]
    },
    {
        "id": "ontology",
        "name": "Ontology",
        "className": "slide-ontology",
        "projects": [
            {"name":"PC First Version Ontology, Ontology platform","assignee":"Alex,Jiayuan","milestones":[{"date":"2026-10-12","icon":"🚀","type":"Go live","title":"Go live"}]}
        ]
    },
    {
        "id": "knowledge-agent",
        "name": "Knowledge Agent",
        "className": "slide-ka",
        "projects": [
            {"name":"Lite Knowledge Agent Support superagent","assignee":"GL","milestones":[{"date":"2026-06-30","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"Knowledge Quality: hotips;PD","assignee":"Jinrui","milestones":[{"date":"2026-06-30","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"Knowledge Quality: How to","assignee":"Huanan","milestones":[{"date":"2026-06-30","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"HCS Upgrade by Q","assignee":"Summer","milestones":[{"date":"2026-06-30","icon":"🚀","type":"Go live","title":"Go live"},{"date":"2026-09-30","icon":"🚀","type":"Go live","title":"Go live"},{"date":"2026-12-30","icon":"🚀","type":"Go live","title":"Go live"},{"date":"2027-03-30","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"Knowledge Intent Taxonomy Build up","assignee":"Guanglun & Haodong","milestones":[{"date":"2026-06-30","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"Ontology based KA Support Super Agent","assignee":"GL","milestones":[{"date":"2026-06-15","icon":"🎯","type":"MVP Design","title":"MVP"},{"date":"TBD","icon":"🏆","type":"MVP Finish","title":"Ontology离线验证"},{"date":"2026-09-01","icon":"🧪","type":"SIT","title":"SIT"},{"date":"2026-09-16","icon":"✅","type":"UAT","title":"UAT"},{"date":"2026-10-12","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"Ontology based KA Support PD Guide","assignee":"Summer","milestones":[{"date":"2026-06-01","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-06-15","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2026-06-15","icon":"🎯","type":"MVP Design","title":"MVP"},{"date":"TBD","icon":"🏆","type":"MVP Finish","title":"Ontology离线验证"},{"date":"TBD","icon":"🧪","type":"SIT","title":"SIT"},{"date":"2026-09-16","icon":"✅","type":"UAT","title":"UAT"},{"date":"2026-10-12","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"Ontology based KA Support Resolve App","assignee":"Boyuan","milestones":[{"date":"2026-06-01","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-06-15","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2026-06-15","icon":"🎯","type":"MVP Design","title":"MVP"},{"date":"TBD","icon":"🏆","type":"MVP Finish","title":"Ontology离线验证"},{"date":"2026-09-01","icon":"🧪","type":"SIT","title":"SIT"},{"date":"2026-09-16","icon":"✅","type":"UAT","title":"UAT"},{"date":"2026-10-12","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"Ontology based KA Support LUPE","assignee":"Guanming/Linna","milestones":[{"date":"2026-07-01","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-07-15","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2026-08-14","icon":"🎯","type":"MVP Design","title":"MVP"},{"date":"2027-01-15","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"Ontology based KA Support MBG Repair Bot","assignee":"Zhuyi","milestones":[{"date":"2026-07-01","icon":"🔑","type":"Req. lock","title":"Req. lock"},{"date":"2026-07-15","icon":"✍️","type":"Req. Spec Sign off","title":"Req. Spec Sign off"},{"date":"2026-08-14","icon":"🎯","type":"MVP Design","title":"MVP"},{"date":"2027-01-15","icon":"🚀","type":"Go live","title":"Go live"}]}
        ]
    },
    {
        "id": "e2e-knowledge-eval",
        "name": "E2E Knowledge Eval",
        "className": "slide-eval",
        "projects": [
            {"name":"KMAE Dashboard","assignee":"Team","milestones":[{"date":"2026-06-30","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"Knowledge Eva","assignee":"Guanming+linna","milestones":[{"date":"2026-09-01","icon":"🧪","type":"SIT","title":"SIT"},{"date":"2026-09-16","icon":"✅","type":"UAT","title":"UAT"},{"date":"2026-06-30","icon":"🚀","type":"Go live","title":"1st draft version go live"},{"date":"2026-10-12","icon":"🚀","type":"Go live","title":"Go live"}]},
            {"name":"KMAE Datalake","assignee":"Mingliang","milestones":[{"date":"2026-06-30","icon":"🚀","type":"Go live","title":"Go live"}]}
        ]
    }
];
</script>
```

- [ ] **Step 2: Verify data loads in console**

Add temporary `console.log(MILESTONE_DATA.length, MILESTONE_DATA.map(c => c.name))` and open browser console.

Expected: `4 ["SSOT","Ontology","Knowledge Agent","E2E Knowledge Eval"]`

- [ ] **Step 3: Commit**

```bash
git add milestone.html
git commit -m "feat: port MILESTONE_DATA into slide-based HTML"
```

---

### Task 3: Date Utility Functions

**Files:**
- Modify: `milestone.html`

- [ ] **Step 1: Add date parsing and timeline utility functions**

Add to the `<script>` block, after MILESTONE_DATA:

```javascript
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
    categories.forEach(function(cat) {
        (cat.projects || []).forEach(function(proj) {
            (proj.milestones || []).forEach(function(ms) {
                if (!isValidMilestoneDate(ms.date)) return;
                milestones.push({
                    date: ms.date,
                    dateObject: parseMilestoneDate(ms.date),
                    icon: ms.icon,
                    type: ms.type,
                    title: ms.title,
                    projectName: proj.name,
                    categoryId: cat.id
                });
            });
        });
    });
    milestones.sort(function(a, b) { return a.dateObject - b.dateObject; });
    return milestones;
}

function computeTimelineRange(validMs) {
    if (!validMs.length) {
        var today = new Date();
        return {
            startDate: new Date(today.getFullYear(), today.getMonth() - 1, 1),
            endDate: new Date(today.getFullYear(), today.getMonth() + 2, 0)
        };
    }
    var minDate = validMs[0].dateObject;
    var maxDate = validMs[validMs.length - 1].dateObject;
    return {
        startDate: new Date(minDate.getFullYear(), minDate.getMonth() - 1, 1),
        endDate: new Date(maxDate.getFullYear(), maxDate.getMonth() + 2, 0)
    };
}

function formatYearMonth(date) {
    return date.getFullYear() + '-' + String(date.getMonth() + 1).padStart(2, '0');
}

function formatMonthDay(date) {
    return String(date.getMonth() + 1).padStart(2, '0') + String(date.getDate()).padStart(2, '0');
}

function getNearestFutureMilestone(validMs) {
    var todayStart = new Date((new Date()).getFullYear(), (new Date()).getMonth(), (new Date()).getDate());
    for (var i = 0; i < validMs.length; i++) {
        if (validMs[i].dateObject >= todayStart) return validMs[i];
    }
    return null;
}

function getNextMilestoneForCategory(category, validMs) {
    var todayStart = new Date((new Date()).getFullYear(), (new Date()).getMonth(), (new Date()).getDate());
    var best = null;
    validMs.forEach(function(m) {
        if (m.categoryId !== category.id) return;
        if (m.dateObject < todayStart) return;
        if (!best || m.dateObject < best.dateObject) best = m;
    });
    return best;
}
```

- [ ] **Step 2: Verify functions in console**

Add a temporary test call:
```javascript
var vm = collectValidMilestones(MILESTONE_DATA);
var range = computeTimelineRange(vm);
console.log('Range:', formatYearMonth(range.startDate), '→', formatYearMonth(range.endDate));
console.log('Valid milestones:', vm.length);
console.log('Nearest:', getNearestFutureMilestone(vm));
```

Expected: Range from ~2026-05 to ~2027-04, 50+ valid milestones, nearest is the closest upcoming.

- [ ] **Step 3: Commit**

```bash
git add milestone.html
git commit -m "feat: add date parsing and timeline utility functions"
```

---

### Task 4: Slide Rendering Engine

**Files:**
- Modify: `milestone.html`

- [ ] **Step 1: Add month header builder and slide render function**

Add to the `<script>` block:

```javascript
var VALID_MILESTONES = collectValidMilestones(MILESTONE_DATA);
var TIMELINE_RANGE = computeTimelineRange(VALID_MILESTONES);
var START_DATE = TIMELINE_RANGE.startDate;
var END_DATE = TIMELINE_RANGE.endDate;
var TOTAL_DAYS = (END_DATE - START_DATE) / (1000 * 60 * 60 * 24);

function dateToPercent(dateStr) {
    var date = parseMilestoneDate(dateStr);
    if (!date) return null;
    return ((date - START_DATE) / (1000 * 60 * 60 * 24)) / TOTAL_DAYS * 100;
}

function buildMonthHeaders() {
    var months = [];
    var current = new Date(START_DATE.getFullYear(), START_DATE.getMonth(), 1);
    var endMonth = new Date(END_DATE.getFullYear(), END_DATE.getMonth(), 1);
    while (current <= endMonth) {
        months.push(formatYearMonth(current));
        current = new Date(current.getFullYear(), current.getMonth() + 1, 1);
    }
    return months;
}

function renderSlides() {
    var container = document.getElementById('slidesContainer');
    var months = buildMonthHeaders();

    var html = '';
    MILESTONE_DATA.forEach(function(cat, idx) {
        var projects = cat.projects || [];
        var catNextMs = getNextMilestoneForCategory(cat, VALID_MILESTONES);
        var nextDateStr = catNextMs ? formatMonthDay(catNextMs.dateObject) : '—';

        html += '<div class="slide ' + cat.className + '">';
        // Header
        html += '<div class="slide-header">';
        html += '<div class="slide-header-left">';
        html += '<div class="cat-label">Category ' + (idx + 1) + ' / ' + MILESTONE_DATA.length + '</div>';
        html += '<div class="cat-name">' + cat.name + '</div>';
        html += '</div>';
        html += '<div class="slide-header-right">';
        html += '<div class="stat-badge"><div class="stat-value">' + projects.length + '</div><div class="stat-label">Projects</div></div>';
        html += '<div class="stat-badge"><div class="stat-value">' + nextDateStr + '</div><div class="stat-label">Next MS</div></div>';
        html += '</div>';
        html += '</div>';

        // Gantt white card
        html += '<div class="gantt-card" id="gantt-' + cat.id + '">';
        html += '<div class="timeline-header">';
        html += '<div class="project-col">Project</div>';
        html += '<div class="months-col">';
        months.forEach(function(m) { html += '<span>' + m + '</span>'; });
        html += '</div>';
        html += '</div>';

        // Project rows
        html += '<div class="gantt-rows">';
        projects.forEach(function(proj) {
            html += '<div class="project-row">';
            html += '<div class="project-name" title="' + proj.name + '">' + proj.name + '</div>';
            html += '<div class="project-timeline" data-milestones=\'' + JSON.stringify(proj.milestones || []) + '\'></div>';
            html += '</div>';
        });
        html += '</div>'; // .gantt-rows
        html += '</div>'; // .gantt-card

        // Footer
        html += '<div class="slide-footer">';
        html += '<span>';
        if (idx < MILESTONE_DATA.length - 1) html += '↓ Scroll for ' + MILESTONE_DATA[idx + 1].name;
        html += '</span>';
        html += '<span>' + cat.name + ' · UKM Milestones 2026</span>';
        html += '</div>';

        html += '</div>'; // .slide
    });

    container.innerHTML = html;
}
```

- [ ] **Step 2: Call renderSlides() and verify structure**

Add at the end of the script:
```javascript
renderSlides();
```

Open milestone.html in browser. Should see 4 slides stacked vertically, each with gradient background, white card, project rows, and month headers. No milestone markers yet.

- [ ] **Step 3: Commit**

```bash
git add milestone.html
git commit -m "feat: add slide rendering engine with gradient backgrounds and Gantt cards"
```

---

### Task 5: Milestone Markers + Today Line

**Files:**
- Modify: `milestone.html`

- [ ] **Step 1: Add marker rendering and today line positioning**

Add to the `<script>` block, after `renderSlides()`:

```javascript
function renderAllMarkers() {
    document.querySelectorAll('.project-timeline').forEach(function(tl) {
        var raw = tl.getAttribute('data-milestones');
        if (!raw) return;
        var milestones = JSON.parse(raw);
        var validMarkers = milestones.filter(function(m) { return isValidMilestoneDate(m.date); });

        // Assign rows for stacking markers on same date
        var dateSlots = {};
        validMarkers.forEach(function(m) {
            if (!dateSlots[m.date]) dateSlots[m.date] = 0;
            m._row = dateSlots[m.date];
            dateSlots[m.date]++;
        });

        var maxRows = 1;
        Object.keys(dateSlots).forEach(function(k) { if (dateSlots[k] > maxRows) maxRows = dateSlots[k]; });
        tl.style.minHeight = (4 + maxRows * 16) + 'px';

        validMarkers.forEach(function(m) {
            var pct = dateToPercent(m.date);
            if (pct === null) return;

            var marker = document.createElement('div');
            marker.className = 'milestone-marker';
            marker.textContent = m.icon;
            marker.title = m.type + ': ' + m.title + ' (' + m.date + ')';
            marker.style.left = 'calc(' + pct + '% - 7px)';
            marker.style.top = (2 + m._row * 16) + 'px';
            marker.setAttribute('data-icon', m.icon);
            marker.setAttribute('data-type', m.type);
            marker.setAttribute('data-date', m.date);
            marker.setAttribute('data-title', m.title);

            marker.addEventListener('mouseenter', function() { showTooltip(marker, m); });
            marker.addEventListener('mouseleave', hideTooltip);

            tl.appendChild(marker);
        });
    });
}

function renderAllTodayLines() {
    var today = new Date();
    var yyyy = today.getFullYear();
    var mm = String(today.getMonth() + 1).padStart(2, '0');
    var dd = String(today.getDate()).padStart(2, '0');
    var days = (today - START_DATE) / (1000 * 60 * 60 * 24);
    var position = days / TOTAL_DAYS;

    document.querySelectorAll('.gantt-card').forEach(function(card) {
        var monthsCol = card.querySelector('.months-col');
        if (!monthsCol) return;

        var line = document.createElement('div');
        line.className = 'today-line';
        line.style.left = 'calc(' + Math.min(Math.max(position, 0), 1) * 100 + '% + ' + (position < 0 ? 0 : position > 1 ? -2 : -1) + 'px)';
        card.appendChild(line);

        var label = document.createElement('div');
        label.className = 'today-label';
        label.textContent = yyyy + '-' + mm + '-' + dd;
        label.style.left = line.style.left;
        if (position < 0) label.style.transform = 'translateX(0)';
        else if (position > 1) label.style.transform = 'translateX(-100%)';
        card.appendChild(label);
    });
}
```

- [ ] **Step 2: Add tooltip functions**

```javascript
var tooltip = document.getElementById('tooltip');

function showTooltip(marker, m) {
    tooltip.innerHTML = '<span class="tt-icon">' + m.icon + '</span> <span class="tt-type">' + m.type + '</span>'
        + '<div class="tt-date">' + m.date + '</div>'
        + '<div class="tt-title">' + m.title + '</div>';
    tooltip.style.display = 'block';

    var rect = marker.getBoundingClientRect();
    var left = rect.left;
    var top = rect.bottom + 8;

    if (left + 280 > window.innerWidth - 12) left = rect.right - 280;
    if (top + 80 > window.innerHeight - 12) top = rect.top - 86;
    if (left < 12) left = 12;

    tooltip.style.left = left + 'px';
    tooltip.style.top = top + 'px';
}

function hideTooltip() {
    tooltip.style.display = 'none';
}
```

- [ ] **Step 3: Wire marker render into renderSlides**

Add at the end of the existing `renderSlides()` function, after setting `container.innerHTML = html`:

```javascript
    renderAllMarkers();
    renderAllTodayLines();
```

- [ ] **Step 4: Verify markers and today line**

Open milestone.html in browser. All milestone emoji markers should appear on timelines. Red today line should show on each slide. Hovering markers should show dark tooltip.

- [ ] **Step 5: Commit**

```bash
git add milestone.html
git commit -m "feat: add milestone markers, today line, and hover tooltips"
```

---

### Task 6: Legend Bar + Final Polish

**Files:**
- Modify: `milestone.html`

- [ ] **Step 1: Add legend bar rendering**

Add to the `<script>` block:

```javascript
function renderLegend() {
    var legend = document.getElementById('legendBar');
    var items = [
        { icon: '🔑', label: 'Req. lock' },
        { icon: '✍️', label: 'Req. Spec Sign off' },
        { icon: '🎯', label: 'MVP Design' },
        { icon: '🏆', label: 'MVP Finish' },
        { icon: '🧪', label: 'SIT' },
        { icon: '✅', label: 'UAT' },
        { icon: '🚀', label: 'Go live' }
    ];
    legend.innerHTML = items.map(function(i) {
        return '<span style="display:inline-flex;align-items:center;gap:4px;">' + i.icon + ' ' + i.label + '</span>';
    }).join('');
}

renderLegend();
```

- [ ] **Step 2: Update title and page header**

Change `<title>` in `<head>` to: `UKM Milestones — PPT Slides`

- [ ] **Step 3: Full visual review**

Open milestone.html in browser and verify:
- Dark bar at top with legend icons/labels
- 4 gradient slides (purple → green → orange → pink)
- Each slide has: category label, name, stat badges, white Gantt card, footer
- All project rows rendered with consistent height
- Milestone emoji markers on timelines
- Red today line on each slide
- Hover tooltips working
- Ontology slide has 1 row with same row height as others, whitespace below

- [ ] **Step 4: Commit**

```bash
git add milestone.html
git commit -m "feat: add legend bar and finalize PPT-slide milestone.html"
```

---

### Task 7: Run Tests and Verify

**Files:**
- Existing test: `tests/test_staff_call_sort.py`
- Existing test: `tests/test_cockpit_parser.py` (pre-existing failure, expected)

- [ ] **Step 1: Run existing test suite**

```bash
python -m pytest tests/ -v 2>&1
```

Expected: 7 passed in test_staff_call_sort.py, 1 collection error in test_cockpit_parser.py (pre-existing).

- [ ] **Step 2: Verify milestone.html is parseable**

```bash
# Validate HTML structure
python -c "
with open('milestone.html') as f:
    content = f.read()
assert 'MILESTONE_DATA' in content
assert 'slide-ssot' in content
assert 'slide-ontology' in content
assert 'slide-ka' in content
assert 'slide-eval' in content
assert 'renderSlides' in content
assert 'renderAllMarkers' in content
print('All structural checks passed')
"
```

- [ ] **Step 3: Final commit if any cleanup needed**

```bash
git status
# Commit any remaining changes if needed
```
