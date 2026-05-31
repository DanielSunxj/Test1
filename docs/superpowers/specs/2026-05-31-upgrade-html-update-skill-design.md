# Upgrade html-update Skill to Data-Driven Output

**Date:** 2026-05-31
**Problem:** The current `generate_html.py` produces static HTML with hard-coded timeline bounds, stats, month headers, and category DOM. After manually upgrading `milestone.html` to be data-driven, the skill's output no longer matches the product page.
**Solution:** Upgrade the skill so `generate_html.py` outputs a single JS data block (`MILESTONE_DATA`) instead of filling template placeholders, and the template becomes a skeleton with JS rendering logic.

## Goals

- Keep `html-update` as the single entry point for generating `milestone.html` from `key milestone.md`
- Keep `milestone.html` as a directly-openable static HTML file (`file://`)
- Move timeline range, stats, month header, category DOM, and today label into JS rendering driven by `MILESTONE_DATA`
- Remove external Google Fonts dependency
- Preserve existing interactions: category collapse, same-date stacking, floating hover card, today line clamping

## Non-Goals

- No redesign of tooltip/card visuals
- No external JSON or fetch loading
- No midnight live rollover
- No changes to the markdown source format

## Data Flow

```
key milestone.md
      │
      ▼
generate_html.py
      │
      ▼
templates/milestone_template.html  (empty skeleton + JS rendering logic)
      │
      ▼
milestone.html  (JS reads MILESTONE_DATA, renders everything at runtime)
```

## Changes

### generate_html.py

**Before:** Python computes stats, generates category/task HTML blocks, fills `{{}}` placeholders in template.

**After:** Python only:
1. Parses markdown into categories/projects/milestones
2. Builds `MILESTONE_DATA` JS array with `id`, `name`, `className`, `projects`
3. Injects the `var MILESTONE_DATA = [...];` block into the template at a single placeholder `{{MILESTONE_DATA}}`
4. Runs verification (project name match)

CSS class mapping (`SSOT → cat-ssot`, etc.) stays in Python since it's not derivable from markdown.

### milestone_template.html

The template becomes a static skeleton with all content rendered by JS:

**HTML skeleton:**
```html
<p id="pageSubtitle"></p>
<div class="stats-bar" id="statsBar"></div>
<div class="timeline-months" id="timelineMonths"></div>
<div id="ganttContent"></div>
```

**JS rendering chain:**
1. Read `MILESTONE_DATA`
2. Collect valid milestones (`YYYY-MM-DD` dates only)
3. Compute `START_DATE`, `END_DATE` with one-month buffer
4. Compute `TOTAL_DAYS`
5. Render subtitle, stats, month header, categories, task rows
6. Position today line with boundary clamping
7. Wire up resize handler

**Removed from template:**
- `<link href="https://fonts.googleapis.com/...">` (external font dependency)
- Hard-coded month header cells
- Hard-coded stats HTML
- Hard-coded category/task DOM blocks
- `{{STATS_*}}`, `{{LEGEND_ITEMS}}`, `{{CATEGORIES}}`, `{{TODAY}}` placeholders

## Data Rules

Same as current `milestone.html`:
- Valid milestones: `YYYY-MM-DD` format only
- Timeline range: earliest valid date - 1 month → latest valid date + 1 month
- `TBD` milestones excluded from range and markers
- Empty categories: no DOM rendered
- No valid dates: fallback to current month ± 1 month

## Verification

After running `generate_html.py`, verify:
1. Generated `milestone.html` opens via `file://`
2. Subtitle range matches computed date range
3. Stats derive from data
4. Month header matches timeline range
5. Category sections and rows match markdown content
6. Today line clamps correctly
7. Project name verification passes (existing check)

## Scope

- **Files changed:** `generate_html.py`, `milestone_template.html`
- **No changes to:** markdown source format, `key milestone.md`, other project files
