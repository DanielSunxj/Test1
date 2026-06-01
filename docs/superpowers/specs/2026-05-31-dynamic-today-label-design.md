# Dynamic Today Label

**Date:** 2026-05-31
**Problem:** The red today line is positioned from the current system date, but the adjacent label text is hard-coded to `Today 2026-05-31`, so the display becomes stale after that date.
**Solution:** Keep the existing runtime today-line calculation and set the label text from the same `new Date()` value inside `updateTodayLine()`.

## Current Behavior

- The line position already updates at page load from the browser's current date in [milestone.html:427-449](milestone.html#L427-L449).
- The label text is currently static in [milestone.html:172-173](milestone.html#L172-L173).
- This creates a mismatch: line position is current, label text is frozen.

## Design

### Recommended Approach

Update the existing `updateTodayLine()` function so it owns both:
1. computing the current day position
2. formatting and writing the label text

This is the smallest change because the function already reads the current date and is already called on initial render and on window resize.

### Alternatives Considered

1. **Update only the label text inside `updateTodayLine()`** — recommended
   - Smallest diff
   - Reuses the current `today` variable
   - Keeps the behavior centralized in one existing function

2. **Create a separate `formatTodayLabel()` helper**
   - Slightly cleaner separation
   - Not necessary for a single formatting use
   - Adds structure without much benefit in this static file

3. **Pre-render the date in HTML**
   - Not suitable here because this file is opened directly as static HTML
   - Would still go stale unless regenerated

### Data Flow

**Before:**
```
HTML hard-coded label text
JS computes current date only for line position
```

**After:**
```
JS computes current date once
→ line position
→ label text "Today YYYY-MM-DD"
```

### Formatting Rule

Use the browser current date and format it as zero-padded ISO-style calendar text:

```javascript
Today 2026-05-31
```

Formatting should use local browser time so the label matches the same date basis used by the line-position calculation.

### Scope

- **File changed:** `milestone.html`
- **HTML change:** remove dependency on the hard-coded today date text
- **JS change:** write label text inside `updateTodayLine()`
- **No changes to:** milestone data, date range, layout, tooltip behavior, or category interactions

## Testing

1. Open `milestone.html` in a browser.
2. Confirm the red today line still appears in the same correct position.
3. Confirm the label no longer stays fixed at `Today 2026-05-31`.
4. Confirm the label text matches the machine's current local date.
5. Resize the window and confirm both line and label remain correctly aligned.

## Non-Goals

- No auto-refresh at midnight while the page stays open
- No timezone customization
- No clamping or redesign for dates outside the displayed timeline range
