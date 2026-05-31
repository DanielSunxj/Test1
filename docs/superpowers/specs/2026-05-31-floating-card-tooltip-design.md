# Floating Card Tooltip for Milestone Markers

**Date:** 2026-05-31
**Problem:** When milestones are close together, text labels overlap and cover adjacent milestones, making them unreadable.
**Solution:** Remove always-visible text labels; show only icon markers with a floating card tooltip on hover.

## Current Issues

1. **Collision detection is single-pass**: pushes labels down once without re-checking cascading overlaps
2. **`overflow: hidden` on `.task-timeline` clips the CSS tooltip** — the existing `::after` pseudo-element tooltip is invisible
3. **`LABEL_GAP` is only 4px** — too tight for readable spacing
4. **Labels are always visible** — occupying timeline space regardless of user interest

## Design

### Data Flow Change

**Before:**
```
milestones → marker (icon) + label (text) → collision detection → place both
```

**After:**
```
milestones → marker (icon only) + mouseenter/mouseleave events
```

### Removed Components

| Item | Location | Reason |
|------|----------|--------|
| `milestone-label` CSS | Template lines 121-130 | Labels no longer rendered |
| `::after` tooltip CSS | Template lines 101-119 | Replaced by JS-driven floating card |
| Label creation/measurement/collision/placement | JS lines 262-303 | No labels to place |
| `placedLabels` array + `maxBottom` | JS lines 307-313 | No label height tracking needed |
| Constants `LABEL_HEIGHT`, `LABEL_GAP` | JS lines 206-207 | No longer used |

### Floating Card Structure

```
┌─────────────────────────┐
│ 📋 SIT                  │  ← icon + milestone type
│ 2026-08-15              │  ← date
│ Ontology MVP 集成测试    │  ← title
└─────────────────────────┘
```

**CSS:**
- `position: fixed` — attached to `document.body`, unaffected by `overflow: hidden`
- `background: var(--bg-card)`, `border-radius: var(--radius-md)`, `box-shadow: var(--shadow-lg)`
- `border: 1px solid var(--border-default)`
- `padding: 10px 14px`, `font-size: 12px`
- `pointer-events: none` — card does not intercept mouse events
- `display: none` by default

**JS positioning (dynamic):**
```javascript
var rect = marker.getBoundingClientRect();
card.style.left = rect.left + 'px';
card.style.top = rect.bottom + 6 + 'px';
```

**Boundary clamping:**
- Right overflow: align card right edge to marker right edge
- Bottom overflow: place card above marker (`rect.top - 6 - cardHeight`)
- Left overflow: `left: 8px`

### Interaction Logic

**Global singleton card:**
- One `div#milestone-card` created at page load, appended to `document.body`
- All markers share this single card — `showCard()` updates content + position + shows
- `hideCard()` sets `display: none`

**Events per marker:**
```javascript
marker.addEventListener('mouseenter', function() {
    showCard(marker, milestoneData);
});
marker.addEventListener('mouseleave', function() {
    hideCard();
});
```

### Same-Date Stacking

Keep existing vertical stacking for same-date milestones:
- `MARKER_BASE_TOP = 4` (first row offset)
- `MARKER_HEIGHT = 36` (vertical spacing between stacked markers)
- Multiple markers on same date get `_row` index: `markerTop = MARKER_BASE_TOP + _row * MARKER_HEIGHT`

### Timeline Height

Simplified — driven only by marker stacking (no label height):
```javascript
timeline.style.minHeight = (MARKER_BASE_TOP + maxRows * MARKER_HEIGHT + 8) + 'px';
```

## Scope

- **Files changed:** `.claude/skills/html-update/templates/milestone_template.html` (CSS + JS only)
- **No changes to:** `generate_html.py` (Python script), `key milestone.md`, or the HTML skill logic
- **Output:** Regenerated `milestone.html` after template change
