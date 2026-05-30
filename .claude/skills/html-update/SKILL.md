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
