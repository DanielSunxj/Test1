# PPT Slide Milestone HTML

**Date**: 2026-06-01
**Status**: Approved
**Scope**: Rebuild `milestone.html` as full-viewport PPT-style slides using frontend-design. Each category becomes one slide, vertical scrolling, gradient presentation aesthetic.

## Goal

Replace the compact multi-card Gantt layout with individual full-viewport slides — one per category. Even single-row categories (Ontology) fill a complete slide with consistent row styling. The result should look like a polished keynote deck, suitable for presentation.

## Design Decisions

| Decision | Choice |
|----------|--------|
| Navigation | Vertical scroll, each slide = 100vh |
| Single-row cards | Same row height as multi-row; top-aligned with whitespace below |
| Slide content | Gantt chart only (no per-slide stats/notes) |
| Visual style | Gradient Presentation — bold gradient bg per category, white Gantt card floated on top |
| Approach | Frontend-design full rebuild (not CSS patch of existing file) |

## Visual Design

### Category Theme Colors

| Category | Gradient |
|----------|----------|
| SSOT | `#667eea → #764ba2` (purple) |
| Ontology | `#11998e → #38ef7d` (green) |
| Knowledge Agent | `#f2994a → #f2c94c` (orange/gold) |
| E2E Knowledge Eval | `#e94e77 → #f2709c` (pink) |

### Slide Structure

Each slide (100vh):
1. **Header bar** — Category label ("1/4"), category name (large), two stat badges (project count, next milestone date)
2. **White Gantt card** — rounded corners, shadow, contains:
   - Month column headers
   - Project rows with emoji milestone markers on timeline
3. **Footer hint** — "Scroll for next →", category label

### Typography & Spacing

- Category name: 28px weight 700 white
- Project rows: 11px, consistent height across all slides
- Stat badges: semi-transparent white background
- Milestone markers: emoji, 14px, positioned on timeline

## Interactions

- Hover on milestone emoji → tooltip with type/date/title (retained from original)
- Vertical scroll to navigate between slides
- Today indicator line (red) on each slide's timeline

## Data

Reuse existing `MILESTONE_DATA` structure from current `milestone.html`. No data changes. Parse logic (`parseMilestoneDate`, `computeTimelineRange`) ports over with minor refactoring.

## What Gets Replaced

The entire `milestone.html` file — HTML structure, CSS, and JS — rewritten with frontend-design skill producing the gradient presentation aesthetic.

## What Stays

- `MILESTONE_DATA` array content
- Core date parsing and timeline range logic
- Hover tooltip behavior
- Today line positioning

## Out of Scope

- Editing milestone data through the UI
- Print/export to PDF
- Responsive mobile layout (desktop/PPT-first)
- Animation/transitions between slides
