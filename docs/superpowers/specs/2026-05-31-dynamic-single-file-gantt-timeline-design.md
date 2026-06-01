# Dynamic Single-File Gantt Timeline

**Date:** 2026-05-31
**Problem:** The current gantt page in [milestone.html](milestone.html) mixes milestone data, rendered DOM, timeline range, month headers, and summary stats as hand-written HTML. After data changes, the page can easily become inconsistent, and the timeline range remains fixed even when milestone dates move.
**Solution:** Keep `milestone.html` as a directly-openable static HTML file, but convert it to a single-file data-driven page: store milestone data in one inlined JavaScript structure, derive the displayed timeline range from valid milestone dates with a one-month buffer on both sides, and render the month header, summary stats, category sections, and task rows from that same source of truth.

## Goals

- Keep the deliverable as a single HTML file that users can open directly via browser `file://` without a server.
- Reuse the existing runtime `Today` line behavior in [milestone.html:427-453](milestone.html#L427-L453).
- Replace hard-coded timeline bounds in [milestone.html:316-318](milestone.html#L316-L318) with dates computed from milestone data.
- Replace hard-coded month labels in [milestone.html:178-188](milestone.html#L178-L188) with dynamic month generation.
- Replace hand-maintained summary cards in [milestone.html:142-158](milestone.html#L142-L158) with derived values.
- Keep current interaction behavior: category collapse, same-date stacking, and floating hover card.

## Non-Goals

- No external JSON or markdown loading.
- No build step or code generation.
- No automatic refresh when the underlying file changes.
- No midnight live rollover while the page stays open.
- No redesign of tooltip/card visuals.
- No rendering of `TBD` items onto the date axis.

## Current State

The page currently contains several duplicated sources of truth:

- Timeline subtitle is fixed to `2026-05 to 2027-03` in [milestone.html:139](milestone.html#L139).
- Summary card values are fixed in [milestone.html:142-158](milestone.html#L142-L158).
- Month headers are fixed in [milestone.html:178-188](milestone.html#L178-L188).
- Category sections and task rows are hand-authored HTML throughout [milestone.html:192-312](milestone.html#L192-L312).
- Timeline bounds are fixed in [milestone.html:316-318](milestone.html#L316-L318).

This means adding, removing, or moving milestones requires editing multiple unrelated parts of the file.

## Recommended Approach

Convert the page into a **single-file data-driven renderer**.

### Data Source

Add one inlined JavaScript constant, for example:

```javascript
var MILESTONE_DATA = [
  {
    id: 'ssot',
    name: 'SSOT',
    className: 'cat-ssot',
    projects: [
      {
        name: 'modular PD support downstream',
        assignee: 'Jinrui',
        milestones: [
          { date: '2026-06-30', icon: '🚀', type: 'Go live', title: 'Go live' }
        ]
      }
    ]
  }
];
```

The schema should stay intentionally small:

- **Category**: `id`, `name`, optional `className`, `projects`
- **Project**: `name`, `assignee`, `milestones`
- **Milestone**: `date`, `icon`, `type`, `title`

All visible page content should derive from this structure.

### Rendering Model

The page should render in this order:

1. Read `MILESTONE_DATA`
2. Collect milestones with valid dates (`YYYY-MM-DD`)
3. Compute dynamic `START_DATE` and `END_DATE`
4. Compute `TOTAL_DAYS`
5. Render page subtitle and summary cards
6. Render month header
7. Render category sections and task rows
8. Render milestone markers inside each timeline row
9. Position the today line and label

This removes the need to hand-maintain duplicated HTML and constants.

## Alternatives Considered

1. **Single-file data-driven HTML** — recommended
   - Preserves direct-open HTML workflow
   - Eliminates duplicated timeline and stats maintenance
   - Keeps all logic and data in one portable file

2. **Partially dynamic page**
   - Keep hand-written task DOM but compute stats and month header dynamically
   - Smaller diff initially
   - Still leaves data split between HTML content and JS-derived metadata

3. **External JSON + renderer**
   - Cleaner separation of data and presentation
   - Not suitable here because local `file://` access can block `fetch` in browsers
   - Violates the “double-click HTML and use it” constraint

## Data Rules

### Valid Milestones

A milestone participates in timeline calculations only if `date` is a real `YYYY-MM-DD` value.

- Valid dates: participate in range, marker rendering, and nearest milestone calculation
- `TBD` or missing dates: remain in data, but do not affect range or nearest milestone

### Timeline Range

Use the earliest and latest valid milestone dates across the whole page.

- **Start**: first day of the month before the earliest valid milestone month
- **End**: last day of the month after the latest valid milestone month

Example:
- earliest valid milestone = `2026-06-15`
- latest valid milestone = `2027-03-30`
- rendered range = `2026-05-01` through `2027-04-30`

This matches the requested one-month visual buffer on both sides.

### Month Header

Generate month cells from dynamic range month-by-month.

- Format: `YYYY-MM`
- One header cell per month in the rendered range
- The number of month cells must stay aligned with the computed date range

### Summary Cards

Derive all values from `MILESTONE_DATA`:

- **Total Projects**: total project count across all categories
- **Categories**: total category count
- **Nearest Milestone**: nearest valid milestone on or after today, formatted as `MMDD`
- **Time Span**: approximate number of months covered by the rendered range

If there is no future valid milestone, `Nearest Milestone` should fall back to a neutral label such as `N/A` rather than stale data.

### Page Subtitle

Replace the fixed subtitle range in [milestone.html:139](milestone.html#L139) with text derived from the rendered start and end months, for example:

```text
Project Milestones & Progress Tracking · 2026-05 to 2027-04
```

## Today Line Behavior

Keep the existing runtime-based today line calculation from [milestone.html:427-453](milestone.html#L427-L453), but make it depend on computed `START_DATE`, `END_DATE`, and `TOTAL_DAYS`.

### Clamping Rule

If today is outside the rendered date range, clamp the visible line and label to the timeline boundary instead of allowing them to render beyond the visible chart area.

- before range → show at left edge of timeline area
- after range → show at right edge of timeline area
- inside range → show at computed proportional position

This keeps the indicator visible and avoids layout breakage when the current date moves beyond the milestone window.

## DOM Structure Changes

### Keep

- Existing CSS theme and visual style
- Existing `milestone-card` hover interaction model
- Existing marker stacking logic for same-date milestones
- Existing category collapse interaction in `toggleCategory()`

### Replace

- Hand-authored category and task markup in [milestone.html:192-312](milestone.html#L192-L312)
- Fixed month header cells in [milestone.html:178-188](milestone.html#L178-L188)
- Fixed summary card values in [milestone.html:142-158](milestone.html#L142-L158)
- Fixed timeline constants in [milestone.html:316-318](milestone.html#L316-L318)

### Suggested Containers

Keep stable container nodes in the HTML skeleton and let JS fill them:

- `#timelineMonths`
- a summary container for stat cards
- a content container for category sections

This keeps the page structure readable while moving repeated content into generated DOM.

## Rendering Details

### Category Rendering

Each category section should be generated from the data source with:

- category title
- derived project count badge
- existing color/class association
- child project rows

### Project Row Rendering

Each project row should generate:

- visible project name
- `data-assignee` for existing hover behavior
- one timeline container carrying milestone payload for marker rendering

The existing `renderTimeline()` logic can be preserved with small adjustments so it receives data from generated rows rather than hand-authored rows.

### Same-Date Stacking

Preserve the current same-date marker stacking behavior in [milestone.html:380-410](milestone.html#L380-L410).

This is already compatible with the proposed model because each project still renders a row-level timeline and each row still carries an array of milestones.

## Error Handling and Assumptions

Keep the page simple and tolerant:

- If a category has zero projects, render nothing for that category
- If a project has zero valid dates, still render the row, but it will show no timeline markers
- If the entire dataset has no valid dates, fall back to a minimal empty-state range rather than crashing

Recommended fallback if no valid dates exist:
- use current month ±1 month for the rendered range
- show `Nearest Milestone = N/A`

This is the only meaningful boundary case for a static HTML viewer.

## Testing

Open [milestone.html](milestone.html) directly in a browser without a server and verify:

1. The page loads correctly via `file://`.
2. Month header labels match the computed earliest/latest milestone window plus one month on both sides.
3. The subtitle range matches the generated month header.
4. `Total Projects`, `Categories`, `Nearest Milestone`, and `Time Span` are derived from data and update when milestone data changes.
5. The today line still appears and the label remains current.
6. When today is outside the rendered range, the today indicator stays pinned to the nearest boundary.
7. Same-date markers still stack correctly.
8. Floating hover card still appears on marker hover.
9. Category expand/collapse still works.
10. `TBD` milestones do not render as markers and do not affect the range.

## Scope

- **File changed:** `milestone.html`
- **Primary work:** restructure the file so one inlined JS dataset drives timeline range, month header, stats, and row rendering
- **No changes to:** external data files such as [key milestone.md](key%20milestone.md), build tooling, or server-side code

## Implementation Notes

Keep the implementation straightforward:

- Prefer plain functions over new abstractions or classes
- Reuse existing marker/card/toggle behavior where possible
- Avoid introducing fetches, modules, or bundler-specific patterns
- Keep all assets inline so the file remains portable
