# Floating Card Tooltip Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace always-visible text labels with icon-only markers + floating card tooltip on hover, eliminating milestone overlap.

**Architecture:** Single file change to `.claude/skills/html-update/templates/milestone_template.html`. Remove CSS/JS for text labels, add CSS + JS for a floating card (`position: fixed`, singleton on `document.body`). No changes to Python script or markdown source.

**Tech Stack:** Vanilla HTML/CSS/JS (template file)

---

## File Map

| File | Action | Purpose |
|------|--------|---------|
| `.claude/skills/html-update/templates/milestone_template.html` | Modify | Remove label CSS/JS, add floating card CSS/JS |

---

### Task 1: Remove Label CSS

Remove the two CSS blocks that power the old text labels and the broken `::after` tooltip.

**File:** `.claude/skills/html-update/templates/milestone_template.html`

- [ ] **Step 1: Delete the `::after` tooltip CSS (lines 101-119)**

Remove this entire block:

```css
.milestone-marker[data-type]::after {
    content: attr(data-date) " " attr(data-icon) " " attr(data-type) ": " attr(data-title);
    position: absolute;
    bottom: 100%;
    left: 50%;
    transform: translateX(-50%);
    background: var(--bg-card);
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 11px;
    white-space: nowrap;
    opacity: 0;
    transition: opacity 0.2s ease;
    pointer-events: none;
    box-shadow: var(--shadow-sm);
    border: 1px solid var(--border-default);
    z-index: 100;
}
.milestone-marker[data-type]:hover::after { opacity: 1; }
```

- [ ] **Step 2: Delete the `.milestone-label` CSS (lines 121-130)**

Remove this entire block:

```css
.milestone-label {
    position: absolute;
    font-size: 10px;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 500;
    color: var(--text-secondary);
    white-space: nowrap;
    line-height: 1.4;
    pointer-events: none;
}
```

- [ ] **Step 3: Verify**

Open `milestone.html` in browser (after regeneration). Markers should still appear as icons. No text labels visible. Old tooltip should not appear on hover.

---

### Task 2: Add Floating Card CSS

Add CSS for the new floating card tooltip.

**File:** `.claude/skills/html-update/templates/milestone_template.html`

- [ ] **Step 1: Add `.milestone-card` CSS after the `.milestone-marker:hover` rule (after line 99)**

Insert this CSS block:

```css
.milestone-card {
    position: fixed;
    display: none;
    background: var(--bg-card);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-md);
    box-shadow: var(--shadow-lg);
    padding: 10px 14px;
    font-size: 12px;
    line-height: 1.5;
    color: var(--text-primary);
    pointer-events: none;
    z-index: 1000;
    max-width: 280px;
    white-space: nowrap;
}
.milestone-card .card-icon { font-size: 16px; margin-right: 4px; }
.milestone-card .card-type { font-weight: 600; }
.milestone-card .card-date { color: var(--text-muted); font-family: 'JetBrains Mono', monospace; font-size: 11px; }
.milestone-card .card-title { color: var(--text-secondary); margin-top: 2px; }
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/html-update/templates/milestone_template.html
git commit -m "feat: add floating card CSS for milestone tooltip"
```

---

### Task 3: Remove Label JS and Constants

Remove the JS constants and label logic from `renderTimeline()`.

**File:** `.claude/skills/html-update/templates/milestone_template.html`

- [ ] **Step 1: Delete `LABEL_HEIGHT` and `LABEL_GAP` constants (lines 206-207)**

Remove these two lines:

```javascript
var LABEL_HEIGHT = 28;
var LABEL_GAP = 4;
```

- [ ] **Step 2: Delete the `placedLabels` array declaration (line 244)**

Remove this line:

```javascript
var placedLabels = []; // { el, left, top, width, height }
```

- [ ] **Step 3: Delete the entire label block inside the `milestones.forEach` loop (lines 262-303)**

Remove everything from `// Measure label dimensions off-screen` through `placedLabels.push(...)`:

```javascript
                // Measure label dimensions off-screen
                var label = document.createElement('div');
                label.className = 'milestone-label';
                label.innerHTML = m.type + '<br>' + m.date;
                label.style.left = '0px';
                label.style.top = '-9999px';
                timeline.appendChild(label);
                var labelWidth = label.offsetWidth || 120;
                var labelHeight = label.offsetHeight || LABEL_HEIGHT;

                // Choose side: right if fits, otherwise left
                var markerLeftPx = (pct / 100) * timeline.offsetWidth;
                var rightSpace = timeline.offsetWidth - markerLeftPx;
                var placeRight = rightSpace >= labelWidth + 8;

                var labelLeftPx;
                if (placeRight) {
                    labelLeftPx = markerLeftPx + 24;
                } else {
                    labelLeftPx = markerLeftPx - 24 - labelWidth;
                }

                // Collision detection — push down on overlap
                var labelTop = markerTop;
                for (var j = 0; j < placedLabels.length; j++) {
                    var p = placedLabels[j];
                    var overlapX = labelLeftPx < p.left + p.width && labelLeftPx + labelWidth > p.left;
                    var overlapY = labelTop < p.top + p.height && labelTop + labelHeight > p.top;
                    if (overlapX && overlapY) {
                        labelTop = p.top + p.height + LABEL_GAP;
                    }
                }

                // Clamp label horizontally
                if (labelLeftPx < 0) labelLeftPx = 0;
                if (labelLeftPx + labelWidth > timeline.offsetWidth) {
                    labelLeftPx = timeline.offsetWidth - labelWidth;
                }

                label.style.left = labelLeftPx + 'px';
                label.style.top = labelTop + 'px';
                placedLabels.push({ el: label, left: labelLeftPx, top: labelTop, width: labelWidth, height: labelHeight });
```

- [ ] **Step 4: Delete the `maxBottom` height calculation (lines 306-313)**

Remove this entire block:

```javascript
            // Set final row height based on all placed labels
            if (placedLabels.length) {
                var maxBottom = 0;
                placedLabels.forEach(function(p) {
                    if (p.top + p.height > maxBottom) maxBottom = p.top + p.height;
                });
                timeline.style.minHeight = Math.max(baseHeight, maxBottom + 8) + 'px';
            }
```

- [ ] **Step 5: Commit**

```bash
git add .claude/skills/html-update/templates/milestone_template.html
git commit -m "feat: remove label creation and collision detection JS"
```

---

### Task 4: Add Floating Card JS

Add the floating card singleton, `showCard`/`hideCard` functions, and wire up marker events.

**File:** `.claude/skills/html-update/templates/milestone_template.html`

- [ ] **Step 1: Add `initCard()` and `showCard()`/`hideCard()` functions before `renderTimeline()`**

Insert before the `function renderTimeline(timeline)` line:

```javascript
        var milestoneCard = null;

        function initCard() {
            milestoneCard = document.createElement('div');
            milestoneCard.className = 'milestone-card';
            milestoneCard.innerHTML = '<span class="card-icon"></span> <span class="card-type"></span><div class="card-date"></div><div class="card-title"></div>';
            document.body.appendChild(milestoneCard);
        }

        function showCard(marker, m) {
            if (!milestoneCard) initCard();
            milestoneCard.querySelector('.card-icon').textContent = m.icon;
            milestoneCard.querySelector('.card-type').textContent = m.type;
            milestoneCard.querySelector('.card-date').textContent = m.date;
            milestoneCard.querySelector('.card-title').textContent = m.title;
            milestoneCard.style.display = 'block';

            var rect = marker.getBoundingClientRect();
            var cardRect = milestoneCard.getBoundingClientRect();

            var left = rect.left;
            var top = rect.bottom + 6;

            // Right overflow
            if (left + cardRect.width > window.innerWidth - 8) {
                left = rect.right - cardRect.width;
            }
            // Bottom overflow
            if (top + cardRect.height > window.innerHeight - 8) {
                top = rect.top - 6 - cardRect.height;
            }
            // Left overflow
            if (left < 8) left = 8;

            milestoneCard.style.left = left + 'px';
            milestoneCard.style.top = top + 'px';
        }

        function hideCard() {
            if (milestoneCard) milestoneCard.style.display = 'none';
        }
```

- [ ] **Step 2: Add mouseenter/mouseleave events to each marker in `renderTimeline()`**

Inside the `milestones.forEach` loop, after `timeline.appendChild(marker);` (line 260), add:

```javascript
                marker.addEventListener('mouseenter', function() {
                    showCard(marker, m);
                });
                marker.addEventListener('mouseleave', function() {
                    hideCard();
                });
```

- [ ] **Step 3: Simplify timeline height calculation**

Replace the old height logic (the `var baseHeight = 28;` and `timeline.style.minHeight` lines) with:

```javascript
            timeline.style.minHeight = (MARKER_BASE_TOP + maxRows * MARKER_HEIGHT + 8) + 'px';
```

Remove the `var baseHeight = 28;` and `timeline.style.minHeight = baseHeight + 'px';` lines.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/html-update/templates/milestone_template.html
git commit -m "feat: add floating card tooltip with boundary clamping"
```

---

### Task 5: Verify and Regenerate

- [ ] **Step 1: Run the HTML generator to produce `milestone.html`**

```bash
cd /home/gaoby3/project/ukm-tracking/.worktrees/floating-card-tooltip
python3 .claude/skills/html-update/scripts/generate_html.py
```

Expected: `milestone.html` regenerated successfully.

- [ ] **Step 2: Open `milestone.html` in browser and verify**

Check:
1. Only icons visible on timeline (no text labels)
2. Hover any icon → floating card appears below with icon + type + date + title
3. Move mouse away → card disappears
4. Icons near right edge → card repositions to not overflow
5. Icons near bottom → card appears above the icon
6. Same-date icons stack vertically without overlap
7. Today line still renders correctly

- [ ] **Step 3: Final commit (if any tweaks needed)**

```bash
git add -A
git commit -m "fix: adjust card styling based on visual verification"
```
