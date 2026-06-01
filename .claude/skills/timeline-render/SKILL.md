---
name: timeline-render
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
   python .claude/skills/timeline-render/scripts/generate_html.py "key milestone.md" "milestone.html"
   ```
2. The script automatically handles: parse markdown → inject data → generate HTML → verification
3. Report file location and verification results to the user
4. Git commit and push the updated HTML:

```bash
git add "milestone.html" && git commit -m "$(cat <<'EOF'
update milestone.html Gantt chart
EOF
)" && git push
```

- 如果 push 失败（如网络问题），告知用户手动 `git push`

## Script Details

Script `scripts/generate_html.py` handles everything:
- **Parse** `key milestone.md`: H2 → Category, H3 → Project, `#### Milestones` → milestone section, `- [Type]...` → Milestone
- **Inject** `MILESTONE_DATA` JS block into template: the script outputs a `var MILESTONE_DATA = [...]` data structure
- **Verify**: automatically compare project titles in generated data against markdown source, report match results

### Template Structure

The template is a complete HTML file containing:
- CSS styles (GitHub-style design system)
- JS rendering logic (data-driven: computes timeline range, stats, month headers, category DOM, today line from `MILESTONE_DATA`)
- Single placeholder: `{{MILESTONE_DATA}}` — replaced by the JS data block

The template does NOT contain hard-coded stats, month headers, or category DOM. All content is rendered at runtime by JS from the inline data.

### Data Flow

```
key milestone.md → generate_html.py → milestone.html
                     ↓
              templates/milestone_template.html
                     ↓
              JS renders everything from MILESTONE_DATA
```

## Markdown Format

```markdown
## [Category Name]

### [Project Name] (Assignee)

#### Milestones
- [Go live] Date: Task name
- [SIT] Date: Task name

### [Project 2 Name] (Assignee)

#### Milestones
- [Go live] Date: Task name
```

### Parsing Rules

1. H2 (`##`) → Category
2. H3 (`###`) → Project (supports English parentheses `(name)` and Chinese parentheses `（name）`)
3. `#### Milestones` → start parsing milestone lines
4. `#### Status` → skip (not relevant for Gantt chart)
5. `- [Type] Date: Title` → Milestone under the Project
6. Each Project renders as one row with multiple milestone markers
7. TBD-date milestones are not rendered

## Verification

The script automatically runs verification, no manual action needed. Verification logic is built into `generate_html.py`:

1. Extract project name list from markdown
2. Extract project names from the generated `MILESTONE_DATA` JSON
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

**Project names extracted from MILESTONE_DATA**:
```
modular PD support downstream
90% of MBG Onboarding
ukm chatbot
KMP Migration: Feature & Knowledge
```

**Verification result**: 4/4 match, passed.

### Common Issues

- **Project name truncated**: Check if H3 parsing correctly handles special characters like colons, slashes
- **Order inconsistency**: MILESTONE_DATA project order must match markdown order
- **Extra or missing projects**: Usually caused by parsing missing or including extra H3 lines
