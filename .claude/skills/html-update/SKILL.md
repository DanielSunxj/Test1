---
name: html-update
description: |
  Generate/update milestone.html Gantt chart from key milestone.md. Only updates the HTML file, does not modify the markdown source. Automatically verifies that project titles in HTML match the markdown source exactly.

  Trigger scenarios:
  - User says "update Gantt chart", "update HTML", "refresh milestone chart"
  - User modified milestone.md and wants to sync HTML
  - User requests regeneration of the Gantt chart
---

# HTML Update

Generate/update `milestone.html` Gantt chart from `key milestone.md`.

**Important: This skill only updates the HTML file, it does not modify the markdown source.**

## Steps

1. Run the script to generate HTML:
   ```bash
   python .claude/skills/html-update/scripts/generate_html.py "key milestone.md" "milestone.html"
   ```
2. The script automatically handles: parse markdown → fill template → generate HTML → verification
3. Report file location and verification results to the user

## Script Details

Script `scripts/generate_html.py` handles everything:
- **Parse** `key milestone.md`: H2 → Category, H3 → Project (supports English and Chinese parentheses), `- [里程碑][Type]...` → Milestone
- **Fill** `templates/milestone_template.html` template: inject stats, legend, project rows
- **Verify**: automatically compare project titles in HTML against markdown source, report match results

### Template Structure

The template is a complete HTML file containing:
- CSS styles (GitHub-style design system)
- JS rendering logic (milestone marker/label dynamic rendering, collision detection, today marker line)
- Placeholders: `{{STATS_*}}`, `{{LEGEND_ITEMS}}`, `{{CATEGORIES}}`, `{{TODAY}}`

### Data Flow

```
key milestone.md → generate_html.py → milestone.html
                     ↓
              templates/milestone_template.html
```

## Markdown Format

```markdown
## [Category Name]

### [Project Name] (Assignee)
- [里程碑][Go live] Date: Task name
- [里程碑][SIT] Date: Task name

### [Project 2 Name] (Assignee)
- [里程碑][Go live] Date: Task name
```

### Parsing Rules

1. H2 (`##`) → Category
2. H3 (`###`) → Project (supports English parentheses `(name)` and Chinese parentheses `（name）`)
3. `- [里程碑][Type] Date: Title` → Milestone under the Project
4. Each Project renders as one row with multiple milestone markers
5. TBD-date milestones are not rendered

## HTML Output Specification

### Layout
- Grid: `grid-template-columns: 240px 1fr`
- Grouped by category, each with a colored header bar
- Horizontal timeline: 2026-05 to 2027-03 (11 months)
- Today red vertical line spans the entire Gantt chart
- Single file, all CSS/JS included

### Rendering Approach

Use JS dynamic rendering for milestones instead of hardcoded HTML:
1. `task-timeline` stores JSON data in the `data-milestones` attribute
2. On page load, JS iterates all `.task-timeline`, parses JSON and creates marker/label elements
3. Same-date markers stack vertically, labels align with their corresponding markers, only shift down on horizontal overlap

### Project Row

Each H3 project renders as a `task-row`:
- `task-name` displays project name and assignee, using `align-items: flex-start` top alignment
- `task-timeline` uses `data-milestones` JSON attribute to store milestone data, rendered dynamically by JS
- `task-timeline` has `overflow: hidden` to clip labels that extend beyond the row boundary
- `data-assignee` attribute stores the project assignee
- Grid row uses `align-items: start` to ensure all columns are top-aligned

```html
<div class="task-row" data-assignee="GL">
    <div class="task-name">Super Agent</div>
    <div class="task-timeline" data-milestones='[{"date":"2026-06-15","icon":"🎯","type":"MVP Design","title":"MVP"},{"date":"2026-10-12","icon":"🚀","type":"Go live","title":"Go live"}]'></div>
</div>
```

### Milestone Rendering (JS Dynamic)

**Do not** hardcode marker/label in HTML. Use `data-milestones` JSON + JS rendering:

```javascript
// data-milestones JSON format
[{"date":"2026-06-15","icon":"🎯","type":"MVP Design","title":"MVP"}, ...]

// JS rendering logic:
// 1. Parse JSON, calculate left percentage for each milestone
// 2. Same-date markers stack vertically (_row index)
// 3. Labels align with their corresponding marker top (top: markerTop), shift down only after collision detection
// 4. TBD-date milestones are not rendered
```

**Same-date stacking**: When multiple milestones are on the same date, markers are vertically offset (`top: 4px + _row * 36px`), labels are spaced 4px apart.

**Label-Marker Alignment + Collision Detection**:
- Each label's initial `top` is set to its corresponding marker's position, keeping icon and text vertically aligned
- Labels are placed to the RIGHT of the marker by default; if not enough space, they flip to the LEFT side
- A new label is only shifted down when it overlaps with an already-placed label both horizontally and vertically
- Labels are clamped to stay within the visible container bounds (no overflow clipping)

**Row Height Auto-adjustment**: Rendering uses a two-pass approach: first all markers and labels are measured and positioned (with collision detection), then `min-height` is set based on the final positions of all placed labels (`maxBottom + 8px`). This ensures the row is tall enough to contain all labels without overflow.

### TBD Handling

Milestones with `TBD` date are **not rendered** in HTML. They remain in the markdown data source only.

### Assignees
Uses `data-assignee` attribute, multiple owners separated by `&#10;`. JS renders assignees as `.task-assignee` badges on page load, displayed next to the project name.

### Today Marker Line
Dynamically calculated position: `(todayOffset / totalDays) * 100%`, using `START_DATE` and `TOTAL_DAYS` constants.

### Legend
Displays all defined milestone type icons in flow order (Req. lock → Req. Spec Sign off → MVP Design → MVP Finish → SIT → UAT → Go live), regardless of whether data exists for each type.

### Interactions
- Collapse/expand categories
- Hover to show milestone details

## Verification

The script automatically runs verification, no manual action needed. Verification logic is built into `generate_html.py`:

1. Extract project name list from markdown
2. Extract `.task-name` text from generated HTML
3. Compare item by item, report match results
4. If differences exist, list specific mismatches

Script output example:
```
--- Verification ---
Markdown projects: 25
HTML projects:     25
Verification passed: all project names match!
```

### Verification Example

**Project names extracted from Markdown**:
```
modular PD support downstream
90% of MBG Onboarding
ukm chatbot
KMP Migration: Feature & Knowledge
```

**Project names extracted from HTML**:
```
modular PD support downstream
90% of MBG Onboarding
ukm chatbot
KMP Migration: Feature & Knowledge
```

**Verification result**: 4/4 match, passed.

### Common Issues

- **Project name truncated**: Check if H3 parsing correctly handles special characters like colons, slashes
- **Order inconsistency**: HTML project order must match markdown order
- **Extra or missing projects**: Usually caused by parsing missing or including extra H3 lines
