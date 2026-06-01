# Compact milestone.html Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Compress milestone.html CSS spacing and font sizes by ~39% for PPT screenshot fit, without changing layout structure or behavior.

**Architecture:** Single-file edit to `milestone.html` — adjust CSS variables and rule values in `<style>` block, and two JS constants (`MARKER_BASE_TOP`, `MARKER_HEIGHT`) in `<script>` block. No HTML structure, data, or logic changes.

**Tech Stack:** Static HTML/CSS/JS

---

### Task 1: Apply all CSS spacing and font reductions

**Files:**
- Modify: `milestone.html` — `<style>` block (lines 7-139)

All edits are within the `<style>` block. Apply each change as a targeted `Edit`:

- [ ] **Step 1: Reduce `body` padding (line 38)**

Old: `padding: 32px;`
New: `padding: 12px;`

- [ ] **Step 2: Reduce page-header spacing (lines 42-44)**

Old: `.page-header { margin-bottom: 32px; }`
New: `margin-bottom: 12px;`

Old: `.page-header h1 { font-size: 32px; ... margin-bottom: 8px; }`
New: `font-size: 20px; ... margin-bottom: 4px;`

Old: `.page-header p { font-size: 15px; ... }`
New: `font-size: 12px;`

- [ ] **Step 3: Reduce stats-bar and stat-card (lines 46-53)**

Old: `.stats-bar { ... gap: 24px; margin-bottom: 24px; ... }`
New: `gap: 12px; margin-bottom: 12px;`

Old: `.stat-card { ... padding: 16px 20px; min-width: 140px; ... }`
New: `padding: 8px 12px; min-width: 110px;`

Old: `.stat-card .label { font-size: 12px; ... margin-bottom: 4px; }`
New: `font-size: 10px; margin-bottom: 2px;`

Old: `.stat-card .value { font-size: 24px; ... }`
New: `font-size: 18px;`

- [ ] **Step 4: Reduce legend spacing (lines 55-56)**

Old: `.legend { ... gap: 20px; margin-bottom: 24px; ... }`
New: `gap: 8px; margin-bottom: 12px;`

Old: `.legend-item { ... font-size: 13px; ... }`
New: `font-size: 11px;`

- [ ] **Step 5: Reduce timeline-header (lines 60-61)**

Old: `padding: 12px 24px;`
New: `padding: 6px 16px;`

Old: `.timeline-header .col-label { font-size: 11px; ... }`
New: `font-size: 9px;`

- [ ] **Step 6: Reduce month labels (line 63)**

Old: `.month { ... font-size: 12px; ... padding: 4px 0; ... }`
New: `font-size: 9px; padding: 2px 0;`

- [ ] **Step 7: Reduce category-header (line 68)**

Old: `padding: 14px 24px;`
New: `padding: 6px 16px;`

Old: `.category-name { font-size: 14px; ... gap: 10px; }`
New: `font-size: 12px; gap: 6px;`

Old: `.category-badge { font-size: 11px; ... }`
New: `font-size: 10px;`

Old: `.category-toggle { font-size: 18px; ... }`
New: `font-size: 14px;`

- [ ] **Step 8: Reduce task-row (line 79)**

Old: `padding: 10px 24px;`
New: `padding: 4px 16px;`

Old: `.task-name { font-size: 13px; ... }`
New: `font-size: 11px;`

- [ ] **Step 9: Reduce milestone marker emoji size (lines 89-98)**

Old: `.milestone-marker { font-size: 18px; ... }`
New: `font-size: 14px;`

- [ ] **Step 10: Reduce responsive breakpoint (lines 133-138)**

Old: `.stat-card { min-width: 100px; padding: 12px 16px; }`
New: `min-width: 90px; padding: 8px 10px;`

Old: `.task-name { font-size: 12px; }`
New: `font-size: 10px;`

- [ ] **Step 11: Commit CSS changes**

```bash
git add milestone.html
git commit -m "style: compress milestone.html spacing and fonts for PPT screenshots"
```

---

### Task 2: Reduce JS marker layout constants

**Files:**
- Modify: `milestone.html` — `<script>` block (lines 832-833)

- [ ] **Step 1: Update MARKER_BASE_TOP (line 832)**

Old: `var MARKER_BASE_TOP = 4;`
New: `var MARKER_BASE_TOP = 2;`

- [ ] **Step 2: Update MARKER_HEIGHT (line 833)**

Old: `var MARKER_HEIGHT = 36;`
New: `var MARKER_HEIGHT = 22;`

- [ ] **Step 3: Commit JS constant changes**

```bash
git add milestone.html
git commit -m "fix: reduce marker row height constants for compact layout"
```

---

### Verification

After all changes, open `milestone.html` in a browser and verify:

- [ ] All 23 projects visible without scrolling at 1920×1080 viewport
- [ ] Hover cards still work on milestone markers
- [ ] Category collapse/expand still works
- [ ] Today line still renders correctly
- [ ] Legend and stats bar display correctly
- [ ] No visual regressions — all emoji markers, colors, borders intact
