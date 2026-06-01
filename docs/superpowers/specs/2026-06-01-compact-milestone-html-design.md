# Compact milestone.html for PPT Screenshots

**Date**: 2026-06-01
**Status**: Approved
**Scope**: Reduce padding, font sizes, and spacing in `milestone.html` to fit in one 16:9 screenshot. Keep all existing functionality and layout structure unchanged.

## Goal

Compress `milestone.html` vertically by ~39% so all 23 projects across 4 categories fit in one PPT-friendly screenshot, without changing the Gantt chart layout, interactivity, or data structure.

## What Changes

All changes are CSS value adjustments only. No HTML structure, JS logic, or data changes.

### Spacing reductions

| Element | Current | New |
|---------|---------|-----|
| `body` padding | 32px | 12px |
| `.stats-bar` gap | 24px | 12px |
| `.stat-card` padding | 16px 20px | 8px 12px |
| `.stat-card .value` font-size | 24px | 18px |
| `.legend` gap / margin-bottom | 20px / 24px | 8px / 12px |
| `.timeline-header` padding | 12px 24px | 6px 16px |
| `.category-header` padding | 14px 24px | 6px 16px |
| `.task-row` padding | 10px 24px | 4px 16px |
| `.page-header` margin-bottom | 32px | 12px |
| `.page-header h1` font-size | 32px | 20px |
| `.page-header p` font-size | 15px | 12px |

### Font reductions

| Element | Current | New |
|---------|---------|-----|
| `.task-name` | 13px | 11px |
| `.category-name` | 14px | 12px |
| `.category-badge` | 11px | 10px |
| `.category-toggle` | 18px | 14px |
| `.month` | 12px | 9px |
| `.col-label` | 11px | 9px |
| `.legend-item` | 13px | 11px |
| Milestone marker emoji | 18px | 14px |

### JS constants

| Constant | Current | New |
|----------|---------|-----|
| `MARKER_BASE_TOP` | 4 | 2 |
| `MARKER_HEIGHT` | 36 | 22 |

### What stays the same

- All HTML structure (categories, rows, markers, today line)
- All JavaScript logic (rendering, hover cards, collapse/expand, today line)
- MILESTONE_DATA array
- Color scheme, category color coding
- Hover card behavior and styling
- Today line positioning
- Collapse/expand category interaction
- Legend content

## Estimated Result

- Content height: ~950px → ~580px (39% reduction)
- Fits comfortably in 1920×1080 or 1280×720 viewport
- Still readable at presentation resolutions
