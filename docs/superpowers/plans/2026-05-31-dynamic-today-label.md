# Dynamic Today Label Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the today label in `milestone.html` show the browser's current local date at page load while preserving the existing today-line position logic.

**Architecture:** Keep the change inside `milestone.html`. Reuse the existing `updateTodayLine()` function as the single source of truth for the current date: it will continue to compute line position and will also format and write the label text. Do not change milestone data, the displayed date range, or add a timer for midnight refresh.

**Tech Stack:** Static HTML + vanilla JavaScript

---

## File Map

| File | Action | Purpose |
|------|--------|---------|
| `milestone.html` | Modify | Remove the stale hard-coded today date and update the label text from the browser's current date inside `updateTodayLine()` |

---

### Task 1: Make the today label dynamic

**Files:**
- Modify: `milestone.html:172-173`
- Modify: `milestone.html:427-449`
- Test: manual browser verification for `milestone.html`

- [ ] **Step 1: Reproduce the current mismatch before editing**

Run a simple static server from the repo root:

```bash
python3 -m http.server 8000
```

Open `http://localhost:8000/milestone.html`.

Expected before any code change:
- The red today line is positioned from the current date.
- The label text still shows `Today 2026-05-31`.

- [ ] **Step 2: Replace the hard-coded label date with a neutral fallback**

In `milestone.html`, change the today label element from:

```html
<div class="gantt-today-label" id="todayLabel">Today 2026-05-31</div>
```

to:

```html
<div class="gantt-today-label" id="todayLabel">Today</div>
```

- [ ] **Step 3: Update `updateTodayLine()` so it also formats the label text**

In `milestone.html`, add zero-padded local-date formatting inside `updateTodayLine()` immediately after `var today = new Date();`, so the function becomes:

```javascript
        function updateTodayLine() {
            var wrapper = document.querySelector('.gantt-wrapper');
            var monthsEl = document.getElementById('timelineMonths');
            if (!wrapper || !monthsEl) return;

            var wrapperRect = wrapper.getBoundingClientRect();
            var monthsRect = monthsEl.getBoundingClientRect();

            var today = new Date();
            var yyyy = today.getFullYear();
            var mm = ('0' + (today.getMonth() + 1)).slice(-2);
            var dd = ('0' + today.getDate()).slice(-2);
            document.getElementById('todayLabel').textContent = 'Today ' + yyyy + '-' + mm + '-' + dd;

            var days = (today - START_DATE) / (1000 * 60 * 60 * 24);
            var position = days / TOTAL_DAYS;

            var monthsAreaLeft = monthsRect.left - wrapperRect.left;
            var left = monthsAreaLeft + position * monthsRect.width;

            document.getElementById('todayLine').style.left = left + 'px';
            document.getElementById('todayLabel').style.left = left + 'px';
        }
```

- [ ] **Step 4: Reload the page and verify the fix**

Refresh `http://localhost:8000/milestone.html`.

Expected after the code change:
- The label text is no longer fixed at `Today 2026-05-31`.
- The label reads `Today YYYY-MM-DD` using the browser machine's current local date.
- The red today line stays aligned with the same current date basis.

- [ ] **Step 5: Verify resize behavior and regression boundaries**

Resize the browser window several times.

Expected:
- The today line still repositions correctly on `resize`.
- The today label stays horizontally aligned with the today line.
- No milestone markers, tooltips, categories, or timeline month headers change behavior.

- [ ] **Step 6: Commit**

```bash
git add milestone.html
git commit -m "fix: make today label follow the current date"
```

---

## Notes

- Do not add a helper timer or `setInterval`; the approved scope explicitly excludes midnight auto-refresh.
- Do not modify `START_DATE`, `END_DATE`, `TOTAL_DAYS`, or any `data-milestones` content.
- Keep the implementation in existing `var`/function style to match the file.

## Self-Review

- **Spec coverage:** Covered the two approved changes: remove stale hard-coded date dependency in HTML and make `updateTodayLine()` write `Today YYYY-MM-DD`. Also includes the approved manual checks for load and resize behavior. No extra scope added.
- **Placeholder scan:** No TBD/TODO items, all file paths and code snippets are concrete.
- **Type consistency:** Uses existing `todayLabel`, `updateTodayLine()`, `START_DATE`, and `TOTAL_DAYS` names from the current file with no renamed interfaces.
