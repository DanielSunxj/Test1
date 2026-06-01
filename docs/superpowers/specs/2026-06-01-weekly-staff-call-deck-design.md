# Weekly Staff Call Summary Deck Design

## Overview
From `key milestone.md` data, render an HTML slide matching the PPTX format for "KMAE Flywheel Weekly Staff Call Summary." Fixed 1280x720 (16:9) dimensions for easy screenshot as deck.

## Data Source
`key milestone.md` — parsed for 4 categories and their projects.

## Layout

### Slide dimensions: 1280px x 720px

```
┌────────────────────────────────────────────────────┐
│  KMAE Flywheel Weekly Staff Call Summary           │
│  Week of YYYY-MM-DD · Last Updated: YYYY-MM-DD    │
├──────────┬──────────┬──────────────┬───────────────┤
│  SSOT    │ Ontology │ Knowledge    │ E2E Knowledge │
│          │          │ Agent        │ Eval          │
├──────────┼──────────┼──────────────┼───────────────┤
│ [TABLE]  │ [TABLE]  │ [TABLE]      │ [TABLE]       │
│ 6r×2c    │ 6r×2c    │ 6r×2c        │ 6r×2c         │
├──────────┼──────────┼──────────────┼───────────────┤
│ Roadmap  │ Roadmap  │ Roadmap      │ Roadmap       │
│ Timeline │ Timeline │ Timeline     │ Timeline      │
└──────────┴──────────┴──────────────┴───────────────┘
```

## Table Format (6 rows × 2 columns, per column)

| Row | Left Cell | Right Cell |
|-----|-----------|------------|
| 0 (header) | Planned Milestone for Week XX | Owner |
| 1 (content) | Nearest milestone info | Owner name |
| 2 (header) | Top3 Priorities | (empty) |
| 3 (content) | 3 projects closest to next milestone | (empty) |
| 4 (header) | Blocker & Impact | Stakeholder |
| 5 (content) | - (placeholder, to be filled) | - |

All 4 column tables use `table-layout: fixed` with equal column widths and are top-aligned via CSS grid `align-items: start`.

## Table Content Rules

### Planned Milestone
- Display the **nearest upcoming milestone** across all projects in the category.
- Format: `Milestone Type` / `Date`
- Owner cell: display the assignee of the project owning that milestone.

### Top3 Priorities
- Rank projects by **distance to their next milestone** (closest first).
- Pick top 3, format as numbered list.

### Blocker & Impact / Help Needed
- Placeholder `-` for now. Reserved for future data.

## Roadmap Timeline
Below each table, show a per-project timeline with:
- Status dot (green/yellow/red from `key milestone.md` status field)
- Project name
- Progress bar showing position between first and last milestone
- Date range label

## Color coding
- **Green** (#22c55e): status=Green, on track
- **Yellow** (#eab308): status=Yellow, at risk
- **Red** (#ef4444): status=Red, blocked
- Header rows: #f0f0f0 background
- Borders: #ddd for cells, #e0e0e0 for columns

## Tech
- Single self-contained HTML file
- Data embedded as JSON inline
- No external dependencies
- Fixed 1280×720 viewport for screenshot
