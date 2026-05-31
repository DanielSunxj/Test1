# Project Cockpit Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a lightweight Project Cockpit with management cards, project status tracking, and a compact timeline view — replacing the milestone-centric approach with a project-centric one.

**Architecture:** Two linked source files (`project-cockpit.md` for status/risk, `key milestone.md` for timeline) are parsed by Python renderers. A cockpit renderer (`generate_cockpit.py`) produces `project-cockpit.html` (cards + timeline), while the existing timeline renderer (`generate_html.py`) continues to produce `milestone.html`. Skills are renamed from file-format names to business names (`milestone-update`, `milestone-check`, `timeline-render`) and new skills (`project-intake`, `project-status-update`, `weekly-summary`) are created.

**Tech Stack:** Python 3 (parsing/rendering), HTML/CSS (templates), shell scripts (skills)

---

## File Map

| File | Action | Responsibility |
|------|--------|----------------|
| `project-cockpit.md` | Create | Source of truth for project status, risk, dependency, review metadata |
| `scripts/generate_cockpit.py` | Create | Parse `project-cockpit.md` + `key milestone.md`, render `project-cockpit.html` |
| `templates/cockpit_template.html` | Create | HTML/CSS/JS template for cockpit page |
| `project-cockpit.html` | Create (generated) | Primary weekly review page |
| `.claude/skills/milestone-update/SKILL.md` | Create (rename) | Milestone CRUD in `key milestone.md` |
| `.claude/skills/milestone-check/SKILL.md` | Create (rename) | Milestone completeness check |
| `.claude/skills/timeline-render/SKILL.md` | Create (rename) | Render `milestone.html` from milestone data |
| `.claude/skills/project-intake/SKILL.md` | Create | Create new project entry in `project-cockpit.md` |
| `.claude/skills/project-status-update/SKILL.md` | Create | Update status, summary, this week, next week |
| `.claude/skills/weekly-summary/SKILL.md` | Create | Generate weekly review view |

---

## Task 1: Create `project-cockpit.md` with sample data

**Purpose:** Establish the data file and format conventions before building any renderer.

- [ ] **Step 1: Create `project-cockpit.md` with all current projects**

Create the file at the project root with H2 categories, H3 projects, and key-value metadata fields.

```markdown
# Project Cockpit

## SSOT

### modular PD support downstream
- owner: Jinrui
- collaborating_teams: SSOT
- status: Green
- last_updated: 2026-05-31
- summary: On track for go live.
- this_week: Final integration work.
- next_week: Prepare go live checklist.
- current_phase: Delivery
- next_milestone: Go live | 2026-06-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### 90% of MBG Onboarding
- owner: Theo, Jiayuan
- collaborating_teams: SSOT
- status: Green
- last_updated: 2026-05-31
- summary: On track.
- this_week: Continued onboarding work.
- next_week: Continue next batch.
- current_phase: Build
- next_milestone: Go live | 2026-07-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### ukm chatbot
- owner: Jiayuan
- collaborating_teams: SSOT
- status: Green
- last_updated: 2026-05-31
- summary: On track for go live.
- this_week: Continued development.
- next_week: Continue features.
- current_phase: Build
- next_milestone: Go live | 2026-07-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### KMP Migration: Feature & Knowledge
- owner: David
- collaborating_teams: SSOT
- status: Yellow
- last_updated: 2026-05-31
- summary: Req. lock approaching, spec sign off not yet confirmed.
- this_week: Req. lock preparation.
- next_week: Lock requirements and start spec.
- current_phase: Planning
- next_milestone: Req. lock | 2026-06-15
- top_risk: Spec sign off timeline may slip.
- dependency: Stakeholder availability
- support_needed: Confirm spec review participants.
- confidence: Medium
- weekly_review: Yes

### KMP Migration - Ops Feature
- owner: Alex
- collaborating_teams: SSOT
- status: Green
- last_updated: 2026-05-31
- summary: On track, parallel to Feature & Knowledge migration.
- this_week: Req. lock preparation.
- next_week: Lock requirements.
- current_phase: Planning
- next_milestone: Req. lock | 2026-06-15
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### isg onboarding
- owner: Cary
- collaborating_teams: SSOT
- status: Green
- last_updated: 2026-05-31
- summary: Early planning, timeline is stable.
- this_week: Initial requirements gathering.
- next_week: Continue requirements.
- current_phase: Planning
- next_milestone: Req. lock | 2026-08-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### ISG Knowledge Governence
- owner: Cary
- collaborating_teams: SSOT
- status: Green
- last_updated: 2026-05-31
- summary: Early planning, timeline is stable.
- this_week: Initial requirements gathering.
- next_week: Continue requirements.
- current_phase: Planning
- next_milestone: Req. lock | 2026-08-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### ESS sunset
- owner: Alex, GL
- collaborating_teams: SSOT
- status: Yellow
- last_updated: 2026-05-31
- summary: Dependent on upstream team readiness.
- this_week: Sunset planning.
- next_week: Confirm scope with upstream.
- current_phase: Planning
- next_milestone: Req. lock | 2026-07-15
- top_risk: Upstream dependency unclear.
- dependency: Upstream team readiness
- support_needed: Confirm upstream commitment.
- confidence: Medium
- weekly_review: Yes

### AI Editor
- owner: Jiayuan
- collaborating_teams: SSOT
- status: Green
- last_updated: 2026-05-31
- summary: Early stage, timeline stable.
- this_week: Initial planning.
- next_week: Continue planning.
- current_phase: Planning
- next_milestone: Req. lock | 2026-09-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

## Ontology

### PC First Version Ontology, Ontology platform
- owner: Alex, Jiayuan
- collaborating_teams: Ontology
- status: Green
- last_updated: 2026-05-31
- summary: On track for go live.
- this_week: Ontology development.
- next_week: Continue development.
- current_phase: Build
- next_milestone: Go live | 2026-10-12
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

## Knowledge Agent

### Lite Knowledge Agent Support superagent
- owner: GL
- collaborating_teams: KA
- status: Green
- last_updated: 2026-05-31
- summary: On track for go live.
- this_week: Final touches.
- next_week: Go live prep.
- current_phase: Delivery
- next_milestone: Go live | 2026-06-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### Knowledge Quality: hotips;PD
- owner: Jinrui
- collaborating_teams: KA
- status: Green
- last_updated: 2026-05-31
- summary: On track for go live.
- this_week: Knowledge quality work.
- next_week: Continue work.
- current_phase: Build
- next_milestone: Go live | 2026-06-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### Knowledge Quality: How to
- owner: Huanan
- collaborating_teams: KA
- status: Green
- last_updated: 2026-05-31
- summary: On track for go live.
- this_week: Knowledge quality work.
- next_week: Continue work.
- current_phase: Build
- next_milestone: Go live | 2026-06-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### HCS Upgrade by Q
- owner: Summer
- collaborating_teams: KA
- status: Yellow
- last_updated: 2026-05-31
- summary: Multiple phases ahead, need to confirm next phase scope.
- this_week: Phase 1 finalization.
- next_week: Confirm phase 2 scope.
- current_phase: Delivery
- next_milestone: Go live | 2026-06-30
- top_risk: Phase 2 scope unclear.
- dependency: Q team
- support_needed: Confirm phase 2 commitment.
- confidence: Medium
- weekly_review: Yes

### Knowledge Intent Taxonomy Build up
- owner: Guanglun, Haodong
- collaborating_teams: KA
- status: Green
- last_updated: 2026-05-31
- summary: On track for go live.
- this_week: Taxonomy work.
- next_week: Continue work.
- current_phase: Build
- next_milestone: Go live | 2026-06-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### Ontology based KA Support Super Agent
- owner: GL
- collaborating_teams: KA, Ontology, Search
- status: Yellow
- last_updated: 2026-05-31
- summary: MVP on track, but SIT not locked.
- this_week: Tooltip and milestone cleanup.
- next_week: Lock SIT and confirm UAT owner.
- current_phase: Build
- next_milestone: MVP Design | 2026-06-15
- top_risk: Search team dependency unresolved.
- dependency: Search API readiness
- support_needed: Confirm Search owner and delivery commitment.
- confidence: Medium
- weekly_review: Yes

### Ontology based KA Support PD Guide
- owner: Summer
- collaborating_teams: KA, PD
- status: Yellow
- last_updated: 2026-05-31
- summary: MVP on track, SIT TBD.
- this_week: MVP work.
- next_week: Continue MVP development.
- current_phase: Build
- next_milestone: MVP Design | 2026-06-15
- top_risk: SIT date not confirmed.
- dependency: SIT environment
- support_needed: Confirm SIT date and environment.
- confidence: Medium
- weekly_review: Yes

### Ontology based KA Support Resolve App
- owner: Boyuan
- collaborating_teams: KA, Ontology
- status: Yellow
- last_updated: 2026-05-31
- summary: MVP on track, SIT not locked.
- this_week: MVP development.
- next_week: Continue MVP and prepare SIT.
- current_phase: Build
- next_milestone: Req. lock | 2026-06-15
- top_risk: SIT date not confirmed.
- dependency: SIT environment
- support_needed: Confirm SIT timeline.
- confidence: Medium
- weekly_review: Yes

### Ontology based KA Support LUPE
- owner: Guanming, Linna
- collaborating_teams: KA
- status: Green
- last_updated: 2026-05-31
- summary: On track.
- this_week: Requirements work.
- next_week: Continue requirements.
- current_phase: Planning
- next_milestone: Req. lock | 2026-07-01
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### Ontology based KA Support MBG Repair Bot
- owner: Zhuyi
- collaborating_teams: KA
- status: Green
- last_updated: 2026-05-31
- summary: On track.
- this_week: Requirements work.
- next_week: Continue requirements.
- current_phase: Planning
- next_milestone: Req. lock | 2026-07-01
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

## E2E Knowledge Eval

### KMAE Dashboard
- owner: Team
- collaborating_teams: E2E
- status: Green
- last_updated: 2026-05-31
- summary: On track for go live.
- this_week: Dashboard development.
- next_week: Continue development.
- current_phase: Build
- next_milestone: Go live | 2026-06-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No

### 1st bad case verify
- owner: Guanming, Linna
- collaborating_teams: E2E
- status: Red
- last_updated: 2026-05-31
- summary: Go live date is before SIT/UAT — timeline is broken.
- this_week: Investigating timeline mismatch.
- next_week: Replan timeline and confirm feasibility.
- current_phase: Planning
- next_milestone: Go live | 2026-06-30
- top_risk: Go live scheduled before SIT and UAT.
- dependency: Test environment and test cases
- support_needed: Escalate timeline conflict to management.
- confidence: Low
- weekly_review: Yes

### KMAE Datalake
- owner: Mingliang
- collaborating_teams: E2E
- status: Green
- last_updated: 2026-05-31
- summary: On track for go live.
- this_week: Datalake work.
- next_week: Continue work.
- current_phase: Build
- next_milestone: Go live | 2026-06-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No
```

- [ ] **Step 2: Commit**

```bash
git add project-cockpit.md
git commit -m "feat: add project-cockpit.md with initial project status data"
```

---

## Task 2: Create cockpit HTML template

**Purpose:** Build the CSS/HTML structure for the cockpit page before writing the Python renderer.

- [ ] **Step 1: Create `templates/cockpit_template.html`**

Create the template with placeholder markers for dynamic content.

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Project Cockpit</title>
    <style>
        :root {
            --bg-primary: #FAFBFC;
            --bg-card: #FFFFFF;
            --bg-muted: #F6F8FA;
            --border-default: #E1E4E8;
            --border-muted: #EBEEF1;
            --text-primary: #1F2328;
            --text-secondary: #57606A;
            --text-muted: #8B949E;
            --green: #1A7F37;
            --green-bg: #DAFBE1;
            --yellow: #9A6700;
            --yellow-bg: #FFF8C5;
            --red: #CF222E;
            --red-bg: #FFEBE9;
            --purple: #8250DF;
            --blue: #0969DA;
            --shadow-sm: 0 1px 2px rgba(27,31,36,0.04);
            --shadow-md: 0 3px 6px rgba(27,31,36,0.06);
            --radius-sm: 6px;
            --radius-md: 8px;
            --radius-lg: 12px;
        }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            padding: 32px;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        .page-header { margin-bottom: 32px; }
        .page-header h1 { font-size: 32px; font-weight: 600; letter-spacing: -0.5px; margin-bottom: 8px; }
        .page-header p { font-size: 15px; color: var(--text-secondary); }

        /* Summary bar */
        .summary-bar { display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }
        .summary-chip {
            display: inline-flex; align-items: center; gap: 8px;
            padding: 8px 16px; border-radius: 999px; font-size: 13px; font-weight: 500;
            border: 1px solid var(--border-default);
        }
        .summary-chip .dot { width: 8px; height: 8px; border-radius: 50%; }
        .chip-green .dot { background: var(--green); }
        .chip-yellow .dot { background: var(--yellow); }
        .chip-red .dot { background: var(--red); }
        .chip-review .dot { background: var(--purple); }

        /* Project cards */
        .card-list { display: grid; gap: 16px; margin-bottom: 40px; }
        .project-card {
            background: var(--bg-card);
            border: 1px solid var(--border-default);
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow-sm);
            overflow: hidden;
        }
        .card-header {
            display: flex; justify-content: space-between; align-items: flex-start;
            padding: 16px 20px 12px;
            border-bottom: 1px solid var(--border-muted);
        }
        .card-title { font-size: 16px; font-weight: 600; margin-bottom: 2px; }
        .card-meta { font-size: 12px; color: var(--text-secondary); }
        .status-badge {
            padding: 4px 12px; border-radius: 999px; font-size: 12px; font-weight: 500;
            white-space: nowrap;
        }
        .status-green { background: var(--green-bg); color: var(--green); }
        .status-yellow { background: var(--yellow-bg); color: var(--yellow); }
        .status-red { background: var(--red-bg); color: var(--red); }

        .card-body { padding: 16px 20px; }
        .card-summary {
            font-size: 14px; color: var(--text-secondary);
            margin-bottom: 12px; padding-bottom: 12px;
            border-bottom: 1px solid var(--border-muted);
        }

        .card-grid {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 12px;
            margin-bottom: 12px;
        }
        .card-section {
            background: var(--bg-muted);
            border-radius: var(--radius-sm);
            padding: 10px 12px;
        }
        .card-section-label {
            font-size: 11px; font-weight: 600; text-transform: uppercase;
            letter-spacing: 0.5px; color: var(--text-muted); margin-bottom: 4px;
        }
        .card-section-value { font-size: 13px; color: var(--text-primary); }
        .card-section-value.risk { color: var(--red); }
        .card-section-value.dep { color: var(--yellow); }
        .card-section-value.support { color: var(--purple); }

        .card-meta-bar {
            display: flex; gap: 16px; padding: 10px 20px;
            background: var(--bg-muted); border-top: 1px solid var(--border-muted);
            font-size: 12px; color: var(--text-secondary);
        }
        .card-meta-bar span { display: inline-flex; align-items: center; gap: 4px; }

        /* Compact timeline */
        .timeline-section {
            background: var(--bg-card);
            border: 1px solid var(--border-default);
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow-sm);
            overflow: hidden;
        }
        .timeline-section-header {
            padding: 14px 20px;
            border-bottom: 1px solid var(--border-muted);
            background: var(--bg-muted);
        }
        .timeline-section-header h2 { font-size: 16px; font-weight: 600; }
        .timeline-section-header p { font-size: 13px; color: var(--text-secondary); margin-top: 2px; }

        .tl-header-row {
            display: grid;
            grid-template-columns: 200px 1fr;
            padding: 8px 20px;
            border-bottom: 1px solid var(--border-muted);
            background: var(--bg-muted);
        }
        .tl-header-row .tl-label {
            font-size: 11px; font-weight: 600; text-transform: uppercase;
            letter-spacing: 0.5px; color: var(--text-muted);
        }
        .tl-months {
            display: grid;
            grid-template-columns: repeat(10, 1fr);
            font-size: 11px; color: var(--text-muted);
        }

        .tl-row {
            display: grid;
            grid-template-columns: 200px 1fr;
            align-items: center;
            padding: 8px 20px;
            min-height: 44px;
            border-bottom: 1px solid var(--border-muted);
        }
        .tl-row:last-child { border-bottom: none; }
        .tl-project-name {
            font-size: 13px; color: var(--text-primary);
            overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
            padding-right: 12px;
        }
        .tl-timeline-area { position: relative; height: 28px; }
        .tl-marker {
            position: absolute; top: 8px;
            width: 10px; height: 10px;
            transform: rotate(45deg);
            border-radius: 2px;
        }
        .tl-marker.go-live { background: var(--blue); }
        .tl-marker.req-lock { background: var(--purple); }
        .tl-marker.req-spec { background: var(--purple); opacity: 0.7; }
        .tl-marker.mvp-design { background: var(--green); }
        .tl-marker.mvp-finish { background: var(--yellow); }
        .tl-marker.sit { background: #0097a7; }
        .tl-marker.uat { background: var(--purple); opacity: 0.6; }
        .tl-marker.unknown { background: var(--text-muted); }

        /* Warnings */
        .warnings {
            margin-top: 24px; padding: 16px 20px;
            background: var(--yellow-bg); border: 1px solid var(--yellow);
            border-radius: var(--radius-md);
        }
        .warnings h3 { font-size: 14px; font-weight: 600; color: var(--yellow); margin-bottom: 8px; }
        .warnings ul { font-size: 13px; color: var(--text-secondary); padding-left: 16px; }
        .warnings li { margin-bottom: 4px; }
    </style>
</head>
<body>
<div class="container">
    <div class="page-header">
        <h1>Project Cockpit</h1>
        <p>Weekly project review — status summary, risks, dependencies, and timeline context</p>
    </div>

    <div class="summary-bar">
        {{SUMMARY_CHIPS}}
    </div>

    <div class="card-list">
        {{PROJECT_CARDS}}
    </div>

    <div class="timeline-section">
        <div class="timeline-section-header">
            <h2>Timeline</h2>
            <p>Compact milestone view — same project order as above</p>
        </div>
        <div class="tl-header-row">
            <div class="tl-label">Project</div>
            <div class="tl-months">
                <div>Jun</div><div>Jul</div><div>Aug</div><div>Sep</div><div>Oct</div>
                <div>Nov</div><div>Dec</div><div>Jan</div><div>Feb</div><div>Mar</div>
            </div>
        </div>
        {{TIMELINE_ROWS}}
    </div>

    {{WARNINGS}}
</div>
</body>
</html>
```

- [ ] **Step 2: Verify template renders in browser**

Open `templates/cockpit_template.html` in a browser. It should show the layout with placeholder text for `{{SUMMARY_CHIPS}}`, `{{PROJECT_CARDS}}`, `{{TIMELINE_ROWS}}`, and `{{WARNINGS}}`. No interactivity needed — just visual confirmation of the layout.

- [ ] **Step 3: Commit**

```bash
git add templates/cockpit_template.html
git commit -m "feat: add cockpit HTML template with card layout and compact timeline"
```

---

## Task 3: Create cockpit parser with project title normalization

**Purpose:** Build the Python module that parses both data files and joins them by normalized project title.

- [ ] **Step 1: Write failing test for title normalization**

Create `tests/test_cockpit_parser.py`:

```python
import pytest
from scripts.generate_cockpit import normalize_project_title, parse_cockpit, parse_milestone


def test_normalize_strips_english_owner_suffix():
    assert normalize_project_title("Super Agent (GL)") == "Super Agent"


def test_normalize_strips_chinese_owner_suffix():
    assert normalize_project_title("KMP Migration - Ops Feature（Alex）") == "KMP Migration - Ops Feature"


def test_normalize_preserves_internal_parentheses():
    assert normalize_project_title("ESS sunset (Alex,GL)") == "ESS sunset"


def test_normalize_no_suffix():
    assert normalize_project_title("AI Editor") == "AI Editor"


def test_normalize_strips_trailing_spaces():
    assert normalize_project_title("  Super Agent (GL)  ") == "Super Agent"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_cockpit_parser.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'scripts.generate_cockpit'`

- [ ] **Step 3: Implement `scripts/generate_cockpit.py` parser functions**

Create the script with the parse functions only (no rendering yet):

```python
#!/usr/bin/env python3
"""
Parse project-cockpit.md and key milestone.md, join by normalized project title.
"""

import re
from datetime import datetime, timedelta
from pathlib import Path


TODAY = datetime.now().date()
STALE_THRESHOLD = timedelta(days=7)

VALID_STATUSES = {'Green', 'Yellow', 'Red'}
VALID_CONFIDENCE = {'High', 'Medium', 'Low'}


def normalize_project_title(h3_text):
    """Strip trailing owner suffix in English or Chinese parentheses."""
    h3_text = h3_text.strip()
    # Strip trailing owner suffix: (Owner) or （Owner）
    m = re.match(r'^(.+?)\s*[（(][^）)]+[）)]\s*$', h3_text)
    if m:
        return m.group(1).strip()
    return h3_text.strip()


def parse_cockpit(filepath):
    """Parse project-cockpit.md into list of project dicts."""
    projects = []
    current_category = None
    current_project = None
    file_lines = Path(filepath).read_text(encoding='utf-8').splitlines()

    for line in file_lines:
        stripped = line.strip()

        if stripped.startswith('## ') and not stripped.startswith('### '):
            current_category = stripped[3:].strip()
            current_project = None
            continue

        if stripped.startswith('### '):
            title = stripped[4:].strip()
            current_project = {
                'raw_title': title,
                'normalized_title': normalize_project_title(title),
                'category': current_category or '',
                'owner': '',
                'collaborating_teams': '',
                'status': 'Green',
                'last_updated': '',
                'summary': '',
                'this_week': '',
                'next_week': '',
                'current_phase': '',
                'next_milestone': '',
                'top_risk': '',
                'dependency': '',
                'support_needed': '',
                'confidence': 'High',
                'weekly_review': 'No',
            }
            projects.append(current_project)
            continue

        if current_project and ': ' in stripped:
            key, _, value = stripped.partition(': ')
            key = key.strip()
            value = value.strip()
            if key in current_project:
                current_project[key] = value

    return projects


def parse_milestone(filepath):
    """Parse key milestone.md into list of project dicts with milestones."""
    projects = []
    current_category = None
    current_project = None
    file_lines = Path(filepath).read_text(encoding='utf-8').splitlines()

    for line in file_lines:
        stripped = line.strip()

        if stripped.startswith('## ') and not stripped.startswith('### '):
            current_category = stripped[3:].strip()
            current_project = None
            continue

        if stripped.startswith('### '):
            header = stripped[4:].strip()
            m = re.match(r'^(.+?)\s*[（(](.+?)[）)]\s*$', header)
            if m:
                project_name = m.group(1).strip()
                assignee = m.group(2).strip()
            else:
                project_name = header
                assignee = ''
            current_project = {
                'raw_title': header,
                'normalized_title': normalize_project_title(header),
                'name': project_name,
                'assignee': assignee,
                'category': current_category or '',
                'milestones': [],
            }
            projects.append(current_project)
            continue

        if current_project and stripped.startswith('- [里程碑]'):
            m = re.match(r'^-\s*\[里程碑\]\[(.+?)\]\s*(\S+):\s*(.+)$', stripped)
            if m:
                milestone_type = m.group(1)
                date_str = m.group(2)
                title = m.group(3).strip()
                current_project['milestones'].append({
                    'type': milestone_type,
                    'date': date_str,
                    'title': title,
                })

    return projects


def join_cockpit_and_milestone(cockpit_projects, milestone_projects):
    """Join by normalized title. Returns list of merged dicts."""
    milestone_by_title = {p['normalized_title']: p for p in milestone_projects}
    joined = []

    for cp in cockpit_projects:
        mp = milestone_by_title.get(cp['normalized_title'])
        entry = dict(cp)
        if mp:
            entry['milestones'] = mp['milestones']
            entry['milestone_raw_title'] = mp['raw_title']
            entry['timeline_matched'] = True
        else:
            entry['milestones'] = []
            entry['milestone_raw_title'] = ''
            entry['timeline_matched'] = False
        joined.append(entry)

    return joined


def is_stale(last_updated_str):
    """Check if last_updated is older than 7 days."""
    try:
        updated = datetime.strptime(last_updated_str, '%Y-%m-%d').date()
        return (TODAY - updated) > STALE_THRESHOLD
    except (ValueError, TypeError):
        return True


def sort_projects(projects):
    """Sort by management priority: Red > Yellow > Green, then stale/dependency."""
    status_order = {'Red': 0, 'Yellow': 1, 'Green': 2}
    priority_order = {'High': 0, 'Medium': 1, 'Low': 2}

    def sort_key(p):
        status_rank = status_order.get(p.get('status', 'Green'), 2)
        has_blocker = 1 if p.get('top_risk', '') and p['top_risk'] != 'None' else 0
        has_dep = 1 if p.get('dependency', '') and p['dependency'] != 'None' else 0
        stale = 1 if is_stale(p.get('last_updated', '')) else 0
        confidence_rank = priority_order.get(p.get('confidence', 'High'), 2)
        return (status_rank, -has_blocker, -has_dep, -stale, confidence_rank)

    return sorted(projects, key=sort_key)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_cockpit_parser.py -v`
Expected: 5 tests PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/generate_cockpit.py tests/test_cockpit_parser.py
git commit -m "feat: add cockpit parser with title normalization and sort logic"
```

---

## Task 4: Add cockpit rendering logic

**Purpose:** Implement the HTML rendering that fills the cockpit template with parsed data.

- [ ] **Step 1: Write failing test for rendering**

Add to `tests/test_cockpit_parser.py`:

```python
def test_render_cockpit_html(tmp_path):
    from scripts.generate_cockpit import render_cockpit

    # Create a minimal cockpit.md
    cockpit_md = tmp_path / "project-cockpit.md"
    cockpit_md.write_text("""# Project Cockpit

## Test

### Test Project
- owner: Alice
- collaborating_teams: QA
- status: Yellow
- last_updated: 2026-05-31
- summary: Test summary.
- this_week: Did stuff.
- next_week: Will do stuff.
- current_phase: Build
- next_milestone: Go live | 2026-10-12
- top_risk: Some risk
- dependency: Some dep
- support_needed: Need help
- confidence: Medium
- weekly_review: Yes
""", encoding='utf-8')

    milestone_md = tmp_path / "key milestone.md"
    milestone_md.write_text("""# Key Milestones

## Test

### Test Project (Alice)
- [里程碑][Go live] 2026-10-12: Go live
""", encoding='utf-8')

    output = tmp_path / "project-cockpit.html"
    warnings = render_cockpit(str(cockpit_md), str(milestone_md), str(output))

    assert output.exists()
    html = output.read_text(encoding='utf-8')
    assert 'Test Project' in html
    assert 'status-yellow' in html
    assert 'Test summary.' in html
    assert 'Some risk' in html
    assert 'Some dep' in html
    assert 'Need help' in html
    assert len(warnings) == 0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_cockpit_parser.py::test_render_cockpit_html -v`
Expected: FAIL — `ImportError: cannot import name 'render_cockpit'`

- [ ] **Step 3: Implement `render_cockpit()` in `scripts/generate_cockpit.py`**

Add the rendering functions:

```python
MILESTONE_ICON_MAP = {
    'Go live': ('🚀', 'go-live'),
    'MVP Design': ('🎯', 'mvp-design'),
    'Req. lock': ('🔑', 'req-lock'),
    'Req. Spec Sign off': ('✍️', 'req-spec'),
    'MVP Finish': ('🏆', 'mvp-finish'),
    'SIT': ('🧪', 'sit'),
    'UAT': ('✅', 'uat'),
}

# Date range: Jun 2026 - Mar 2027 (10 months)
TIMELINE_START = datetime(2026, 6, 1).date()
TIMELINE_MONTHS = 10


def date_to_percent(date_str):
    """Convert YYYY-MM-DD to percentage position in timeline."""
    try:
        d = datetime.strptime(date_str, '%Y-%m-%d').date()
        total_days = (TIMELINE_START + timedelta(days=TIMELINE_MONTHS * 30)) - TIMELINE_START
        elapsed = d - TIMELINE_START
        pct = (elapsed.days / total_days.days) * 100
        return max(0, min(95, pct))
    except (ValueError, TypeError):
        return None


def render_summary_chips(projects):
    """Render summary bar chips."""
    green = sum(1 for p in projects if p.get('status') == 'Green')
    yellow = sum(1 for p in projects if p.get('status') == 'Yellow')
    red = sum(1 for p in projects if p.get('status') == 'Red')
    review = sum(1 for p in projects if p.get('weekly_review') == 'Yes')

    chips = []
    chips.append(f'<div class="summary-chip chip-green"><span class="dot"></span>{green} Green</div>')
    chips.append(f'<div class="summary-chip chip-yellow"><span class="dot"></span>{yellow} Yellow</div>')
    chips.append(f'<div class="summary-chip chip-red"><span class="dot"></span>{red} Red</div>')
    chips.append(f'<div class="summary-chip chip-review"><span class="dot"></span>{review} Weekly Review</div>')
    return '\n        '.join(chips)


def render_card(p):
    """Render a single project card HTML."""
    status = p.get('status', 'Green')
    status_class = f'status-{status.lower()}'

    # Management section
    risk_val = p.get('top_risk', '') or 'None'
    dep_val = p.get('dependency', '') or 'None'
    support_val = p.get('support_needed', '') or 'None'

    risk_cls = 'risk' if risk_val and risk_val != 'None' else ''
    dep_cls = 'dep' if dep_val and dep_val != 'None' else ''
    support_cls = 'support' if support_val and support_val != 'None' else ''

    return f'''<div class="project-card">
        <div class="card-header">
            <div>
                <div class="card-title">{p.get('raw_title', '')}</div>
                <div class="card-meta">Owner: {p.get('owner', '')} · Teams: {p.get('collaborating_teams', '')}</div>
            </div>
            <span class="status-badge {status_class}">{status}</span>
        </div>
        <div class="card-body">
            <div class="card-summary">{p.get('summary', '')}</div>
            <div class="card-grid">
                <div class="card-section">
                    <div class="card-section-label">This Week</div>
                    <div class="card-section-value">{p.get('this_week', '')}</div>
                </div>
                <div class="card-section">
                    <div class="card-section-label">Next Week</div>
                    <div class="card-section-value">{p.get('next_week', '')}</div>
                </div>
                <div class="card-section">
                    <div class="card-section-label">Next Milestone</div>
                    <div class="card-section-value">{p.get('next_milestone', '')}</div>
                </div>
            </div>
            <div class="card-grid">
                <div class="card-section">
                    <div class="card-section-label">Top Risk</div>
                    <div class="card-section-value {risk_cls}">{risk_val}</div>
                </div>
                <div class="card-section">
                    <div class="card-section-label">Dependency</div>
                    <div class="card-section-value {dep_cls}">{dep_val}</div>
                </div>
                <div class="card-section">
                    <div class="card-section-label">Support Needed</div>
                    <div class="card-section-value {support_cls}">{support_val}</div>
                </div>
            </div>
        </div>
        <div class="card-meta-bar">
            <span>Phase: {p.get('current_phase', '')}</span>
            <span>Confidence: {p.get('confidence', '')}</span>
            <span>Updated: {p.get('last_updated', '')}</span>
        </div>
    </div>'''


def render_timeline_rows(projects):
    """Render compact timeline rows for each project."""
    rows = []
    for p in projects:
        name = p.get('raw_title', '')
        milestones = p.get('milestones', [])

        markers_html = ''
        for ms in milestones:
            pct = date_to_percent(ms['date'])
            if pct is None:
                continue
            _, css_class = MILESTONE_ICON_MAP.get(ms['type'], ('📌', 'unknown'))
            markers_html += f'<div class="tl-marker {css_class}" title="{ms["type"]}: {ms["date"]}" style="left:{pct:.1f}%;"></div>'

        rows.append(f'''<div class="tl-row">
            <div class="tl-project-name" title="{name}">{name}</div>
            <div class="tl-timeline-area">{markers_html}</div>
        </div>''')

    return '\n        '.join(rows)


def render_warnings(joined_projects):
    """Render validation warnings."""
    warnings = []
    for p in joined_projects:
        if not p.get('timeline_matched'):
            warnings.append(f'Project "{p["raw_title"]}" has no matching timeline entry in key milestone.md.')
        if p.get('weekly_review') == 'Yes' and (not p.get('summary') or p['summary'] == ''):
            warnings.append(f'Project "{p["raw_title"]}" is flagged for weekly review but has no summary.')

    if not warnings:
        return ''

    items = '\n'.join(f'    <li>{w}</li>' for w in warnings)
    return f'''<div class="warnings">
    <h3>Validation Warnings</h3>
    <ul>
{items}
    </ul>
</div>'''


def render_cockpit(cockpit_path, milestone_path, output_path):
    """Parse both files, join, sort, and render cockpit HTML."""
    cockpit_projects = parse_cockpit(cockpit_path)
    milestone_projects = parse_milestone(milestone_path)
    joined = join_cockpit_and_milestone(cockpit_projects, milestone_projects)
    sorted_projects = sort_projects(joined)

    # Read template
    template = Path(__file__).parent.parent / 'templates' / 'cockpit_template.html'
    html = template.read_text(encoding='utf-8')

    # Fill placeholders
    html = html.replace('{{SUMMARY_CHIPS}}', render_summary_chips(sorted_projects))
    html = html.replace('{{PROJECT_CARDS}}', '\n        '.join(render_card(p) for p in sorted_projects))
    html = html.replace('{{TIMELINE_ROWS}}', render_timeline_rows(sorted_projects))
    warnings_html = render_warnings(sorted_projects)
    html = html.replace('{{WARNINGS}}', warnings_html)

    Path(output_path).write_text(html, encoding='utf-8')

    return warnings


if __name__ == '__main__':
    import sys
    if len(sys.argv) != 4:
        print("Usage: python generate_cockpit.py <cockpit.md> <milestone.md> <output.html>")
        sys.exit(1)
    warnings = render_cockpit(sys.argv[1], sys.argv[2], sys.argv[3])
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")
    print(f"Generated: {sys.argv[3]}")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_cockpit_parser.py -v`
Expected: All tests PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/generate_cockpit.py tests/test_cockpit_parser.py
git commit -m "feat: add cockpit HTML renderer with management cards and timeline"
```

---

## Task 5: Generate real `project-cockpit.html`

**Purpose:** Run the renderer on actual data to produce the cockpit page.

- [ ] **Step 1: Run the renderer**

```bash
cd /home/gaoby3/project/ukm-tracking
python scripts/generate_cockpit.py project-cockpit.md "key milestone.md" project-cockpit.html
```

Expected output:
```
Generated: project-cockpit.html
```

With possible warnings for any project name mismatches.

- [ ] **Step 2: Open `project-cockpit.html` in browser and verify**

Check that:
- Summary bar shows correct counts
- All projects render as cards with status badges
- Cards are sorted Red first, then Yellow, then Green
- Each card shows all 5 sections (Header, Summary, Execution, Management, Meta)
- Compact timeline shows milestone markers in correct positions
- Validation warnings (if any) appear at the bottom

- [ ] **Step 3: Commit**

```bash
git add project-cockpit.html
git commit -m "feat: generate project-cockpit.html from real data"
```

---

## Task 6: Rename existing skills

**Purpose:** Rename skills from file-format names to business-oriented names.

- [ ] **Step 1: Create `milestone-update` skill (rename from `markdown-update`)**

```bash
mkdir -p .claude/skills/milestone-update
cp .claude/skills/markdown-update/SKILL.md .claude/skills/milestone-update/SKILL.md
```

Edit `.claude/skills/milestone-update/SKILL.md`:

Replace the frontmatter `name` field from `markdown-update` to `milestone-update`.
Replace the title from `Markdown Update` to `Milestone Update`.
Add a note at the top: "Renamed from `markdown-update`. Same functionality, new name."

- [ ] **Step 2: Create `milestone-check` skill (rename from `markdown-check`)**

```bash
mkdir -p .claude/skills/milestone-check
cp .claude/skills/markdown-check/SKILL.md .claude/skills/milestone-check/SKILL.md
```

Edit `.claude/skills/milestone-check/SKILL.md`:

Replace the frontmatter `name` field from `markdown-check` to `milestone-check`.
Replace the title from `Markdown Check` to `Milestone Check`.
Add a note at the top: "Renamed from `markdown-check`. Same functionality, new name."

- [ ] **Step 3: Create `timeline-render` skill (rename from `html-update`)**

```bash
mkdir -p .claude/skills/timeline-render
cp .claude/skills/html-update/SKILL.md .claude/skills/timeline-render/SKILL.md
```

Edit `.claude/skills/timeline-render/SKILL.md`:

Replace the frontmatter `name` field from `html-update` to `timeline-render`.
Replace the title from `HTML Update` to `Timeline Render`.
Update the script path references from `html-update` to `timeline-render`.
Add a note at the top: "Renamed from `html-update`. Same functionality, new name."

- [ ] **Step 4: Verify renamed skills exist and old ones still work**

```bash
ls .claude/skills/milestone-update/SKILL.md
ls .claude/skills/milestone-check/SKILL.md
ls .claude/skills/timeline-render/SKILL.md
ls .claude/skills/markdown-update/SKILL.md
ls .claude/skills/markdown-check/SKILL.md
ls .claude/skills/html-update/SKILL.md
```

Expected: all 6 files exist.

- [ ] **Step 5: Commit**

```bash
git add .claude/skills/milestone-update/ .claude/skills/milestone-check/ .claude/skills/timeline-render/
git commit -m "feat: rename milestone/timeline skills from file-format names to business names"
```

---

## Task 7: Create `project-intake` skill

**Purpose:** Define the skill for creating new project entries in `project-cockpit.md`.

- [ ] **Step 1: Create `project-intake` skill directory**

```bash
mkdir -p .claude/skills/project-intake
```

- [ ] **Step 2: Write `project-intake` SKILL.md**

Create `.claude/skills/project-intake/SKILL.md`:

```markdown
---
name: project-intake
description: >
  Create a new project entry in project-cockpit.md.
  当用户提到以下场景时触发此 skill：
  - "新建一个项目"
  - "加一个项目到 cockpit"
  - "注册一个新项目"
  - "add a new project"
  - "create project entry"
---

# Project Intake

Create a new project entry in `project-cockpit.md`.

## Target File

`project-cockpit.md` — project status and review source of truth.

## Format

Each project entry must follow this format under the correct H2 category:

```markdown
### Project Name
- owner: Name
- collaborating_teams: Team1, Team2
- status: Green
- last_updated: YYYY-MM-DD
- summary: One-line summary of current status.
- this_week: What was done this week.
- next_week: What will be done next week.
- current_phase: Planning | Build | Delivery
- next_milestone: Milestone Name | YYYY-MM-DD
- top_risk: Risk description or None
- dependency: Dependency description or None
- support_needed: Support needed or None
- confidence: High | Medium | Low
- weekly_review: Yes | No
```

## Execution Steps

### Step 1: Clarify with user

Ask for:
- Project name (required)
- Owner (required)
- Collaborating teams (optional)
- Current phase (default: Planning)
- First milestone (optional, can add later)

### Step 2: Read `project-cockpit.md`

Find the correct H2 category section. If no category matches, ask the user which category to use.

### Step 3: Show change plan

Show the user the exact entry that will be added, wait for confirmation.

### Step 4: Insert entry

Use Edit tool to insert the new H3 entry at the correct position within the category.

### Step 5: Verify

Read the modified file to confirm the entry was inserted correctly.
```

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/project-intake/
git commit -m "feat: add project-intake skill for creating project entries"
```

---

## Task 8: Create `project-status-update` skill

**Purpose:** Define the skill for updating project status, summary, this week, next week, and last updated.

- [ ] **Step 1: Create `project-status-update` skill directory**

```bash
mkdir -p .claude/skills/project-status-update
```

- [ ] **Step 2: Write `project-status-update` SKILL.md**

Create `.claude/skills/project-status-update/SKILL.md`:

```markdown
---
name: project-status-update
description: >
  Update project status, summary, and weekly progress in project-cockpit.md.
  当用户提到以下场景时触发此 skill：
  - "更新项目状态"
  - "update project status"
  - "这个项目变黄了"
  - "更新本周进展"
  - "this week update"
  - "更新 cockpit"
---

# Project Status Update

Update project status, summary, this week, next week, and last updated in `project-cockpit.md`.

## Target File

`project-cockpit.md` — project status and review source of truth.

## Updatable Fields

| Field | Values | Description |
|-------|--------|-------------|
| status | Green / Yellow / Red | Current project health |
| summary | Free text | One-line management judgment |
| this_week | Free text | What was done this week |
| next_week | Free text | What will be done next week |
| top_risk | Free text or None | Current top risk |
| dependency | Free text or None | External dependency |
| support_needed | Free text or None | What support is needed |
| current_phase | Planning / Build / Delivery | Current project phase |
| confidence | High / Medium / Low | Confidence level |
| weekly_review | Yes / No | Flag for weekly review |
| last_updated | YYYY-MM-DD | Auto-set to today |

## Execution Steps

### Step 1: Clarify with user

Ask for:
- Which project to update
- Which fields to change
- New values for each field

### Step 2: Read `project-cockpit.md`

Find the target project entry.

### Step 3: Show change plan

Show the diff (old → new) for each field. Wait for user confirmation.

### Step 4: Apply changes

Use Edit tool to modify the specific fields.

### Step 5: Auto-update `last_updated`

Set `last_updated` to today's date.

### Step 6: Verify

Read the modified file to confirm changes are correct.
```

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/project-status-update/
git commit -m "feat: add project-status-update skill for updating project status"
```

---

## Task 9: Create `weekly-summary` skill

**Purpose:** Define the skill that generates the weekly review view by running the cockpit renderer.

- [ ] **Step 1: Create `weekly-summary` skill directory**

```bash
mkdir -p .claude/skills/weekly-summary
```

- [ ] **Step 2: Write `weekly-summary` SKILL.md**

Create `.claude/skills/weekly-summary/SKILL.md`:

```markdown
---
name: weekly-summary
description: >
  Generate the weekly project review view (project-cockpit.html).
  当用户提到以下场景时触发此 skill：
  - "生成周报视图"
  - "weekly summary"
  - "open cockpit"
  - "show me the project overview"
  - "周会准备"
  - "update cockpit page"
---

# Weekly Summary

Generate the Project Cockpit weekly review page (`project-cockpit.html`).

## Target Files

- Source: `project-cockpit.md` + `key milestone.md`
- Output: `project-cockpit.html`

## Execution Steps

### Step 1: Read `project-cockpit.md`

Parse all projects and check for stale updates (>7 days since last_updated).

### Step 2: Read `key milestone.md`

Parse all projects and milestones.

### Step 3: Render cockpit

```bash
python scripts/generate_cockpit.py project-cockpit.md "key milestone.md" project-cockpit.html
```

### Step 4: Report results

Show the user:
- Total projects counted
- Status distribution (Green/Yellow/Red)
- Number of projects flagged for weekly review
- Any validation warnings (project name mismatches, missing summaries)

### Step 5: Open in browser

The cockpit page can be opened directly at `project-cockpit.html`.

## Output Example

```
📊 Project Cockpit — Weekly Summary

- Total projects: 25
- Green: 18, Yellow: 6, Red: 1
- Weekly review: 6 projects
- Warnings: 0

Cockpit page generated: project-cockpit.html
```
```

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/weekly-summary/
git commit -m "feat: add weekly-summary skill for generating cockpit page"
```

---

## Task 10: Update milestone-update script path references

**Purpose:** Ensure the renamed `timeline-render` skill still references the correct script path.

- [ ] **Step 1: Verify the timeline-render SKILL.md script path**

Check that `.claude/skills/timeline-render/SKILL.md` references the correct path:
- Script should be at `.claude/skills/timeline-render/scripts/generate_html.py` (or keep pointing to html-update scripts)
- If scripts stay in `html-update`, update the path reference

- [ ] **Step 2: If scripts need to move, copy them**

```bash
mkdir -p .claude/skills/timeline-render/scripts
cp .claude/skills/html-update/scripts/generate_html.py .claude/skills/timeline-render/scripts/
cp .claude/skills/html-update/templates/milestone_template.html .claude/skills/timeline-render/templates/ 2>/dev/null || mkdir -p .claude/skills/timeline-render/templates && cp .claude/skills/html-update/templates/milestone_template.html .claude/skills/timeline-render/templates/
```

- [ ] **Step 3: Verify the milestone-check SKILL.md references**

The `milestone-check` skill should reference `render-milestone.sh` correctly. Check the script path and update if needed.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/timeline-render/scripts/ .claude/skills/timeline-render/templates/
git commit -m "chore: copy timeline-render scripts to renamed skill directory"
```

---

## Task 11: Final verification

**Purpose:** End-to-end verification that all components work together.

- [ ] **Step 1: Regenerate cockpit page**

```bash
python scripts/generate_cockpit.py project-cockpit.md "key milestone.md" project-cockpit.html
```

Expected: No errors, warnings printed if any.

- [ ] **Step 2: Regenerate timeline page**

```bash
python .claude/skills/timeline-render/scripts/generate_html.py "key milestone.md" milestone.html
```

Expected: No errors, verification passes.

- [ ] **Step 3: Verify all skill directories exist**

```bash
ls .claude/skills/project-intake/SKILL.md
ls .claude/skills/project-status-update/SKILL.md
ls .claude/skills/weekly-summary/SKILL.md
ls .claude/skills/milestone-update/SKILL.md
ls .claude/skills/milestone-check/SKILL.md
ls .claude/skills/timeline-render/SKILL.md
```

Expected: All 6 files exist.

- [ ] **Step 4: Run all tests**

```bash
pytest tests/ -v
```

Expected: All tests pass.

- [ ] **Step 5: Final commit**

```bash
git add -A
git commit -m "feat: complete Project Cockpit v1 — cards, timeline, skills, rename"
```
