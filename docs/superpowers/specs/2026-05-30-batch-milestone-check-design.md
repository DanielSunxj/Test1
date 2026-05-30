# Batch Milestone Check — Design Spec

**Date:** 2026-05-30
**Status:** Approved
**Author:** Claude (brainstorming session)

## Problem

The current `markdown-check` skill processes projects one at a time. Each project requires a full agent turn cycle: render form → user interacts → agent reads events → agent updates markdown. For 23 projects, this means ~46 agent turns, with the user manually typing "继续" or "跳过" each time.

## Solution

A single-page wizard that loads ALL projects into one HTML file. JavaScript manages prev/next navigation and accumulates selections in memory. One "Submit All" button sends everything as a single event. The agent reads once and processes all updates.

**Before:** ~46 agent turns
**After:** 3 agent turns (render → user interacts → read + update)

## Architecture

### Data Flow

```
Agent                          Server                      Browser
  |                              |                            |
  |-- render(ALL projects) ----->|                            |
  |                              |-- serve wizard.html ------>|
  |                              |                            | [user navigates]
  |                              |                            | [user fills dates]
  |                              |<--- batch_submit event ----|
  |<-- events file --------------|                            |
  | [process all updates]        |                            |
```

### JSON Input Format

Agent sends a single JSON object to `render-milestone.sh`:

```json
{
  "projects": [
    {
      "name": "Project A (Owner)",
      "existing": [
        {"type":"Go live","date":"2026-06-30","icon":"rocket"}
      ],
      "milestones": [
        {"type":"Req. lock","icon":"key","source":"missing"},
        {"type":"SIT","icon":"flask","source":"TBD"}
      ]
    }
  ]
}
```

Where `source` is:
- `"missing"` — milestone type not present in the project
- `"TBD"` — milestone type exists but date is TBD

### HTML Template: `milestone-batch.html`

A new template (replacing per-project `milestone-form.html` for batch mode). Structure:

```
┌─────────────────────────────────────────────┐
│  Header: "Project 3/23"  [Prev] [Next]      │
├─────────────────────────────────────────────┤
│  Progress: ●●●○○○○○○○○○○○○○○○○○○○○         │
├─────────────────────────────────────────────┤
│  Project Name (Owner)                       │
│                                             │
│  Existing:                                  │
│  🎯 MVP Design: 2026-06-15                  │
│  🚀 Go live: 2026-10-12                     │
│                                             │
│  Needs supplement:                          │
│  ☑ 🏆 MVP Finish (TBD)  [YYYY-MM-DD] ✓    │
│  ☐ 🧪 SIT               [YYYY-MM-DD]       │
│  ☐ 🔑 Req. lock          [YYYY-MM-DD]       │
│  ☐ ✍️ Req. Spec Sign off [YYYY-MM-DD]       │
│                                             │
│  Status: ✓ Modified / ○ Untouched           │
├─────────────────────────────────────────────┤
│  [Skip]  8 projects modified  [Submit All]  │
└─────────────────────────────────────────────┘
```

**Per-project card behavior:**
- TBD milestones: pre-checked, date input visible
- Missing milestones: unchecked, date input hidden
- Checkbox toggle: shows/hides date input (same as current)
- Date validation: YYYY-MM-DD format, years 2026-2027, checkmark indicator
- Status badge: shows if project has been modified

**Navigation:**
- Prev/Next buttons cycle through projects
- Progress indicator shows current position
- "Skip" advances to next project (no data saved for current)
- Keyboard shortcuts: Left/Right arrows for prev/next

**Submit:**
- "Submit All" always visible in bottom bar
- Sends single `batch_submit` event with all modified projects
- Counter shows how many projects have been modified
- After submit: button disables, shows success message

### JavaScript State Management

```javascript
const state = {
  projects: [...],           // from embedded JSON
  current: 0,                // current project index
  selections: {},            // {projectIndex: [{type, date}, ...]}
};

// Navigation
function goTo(index) { /* update current, re-render card */ }
function nextProject() { goTo(state.current + 1); }
function prevProject() { goTo(state.current - 1); }

// Selection tracking
function onCheckboxChange(projectIndex, milestoneType, checked) {
  if (checked) showDateInput(projectIndex, milestoneType);
  else hideDateInput(projectIndex, milestoneType);
  updateModifiedCount();
}

// Submit
function submitAll() {
  const modified = [];
  for (const [idx, sels] of Object.entries(state.selections)) {
    if (sels.length > 0) {
      modified.push({ project: state.projects[idx].name, selections: sels });
    }
  }
  window.brainstorm.send({ type: 'batch_submit', projects: modified });
}
```

### Event Format

Single event sent on submit:

```json
{
  "type": "batch_submit",
  "projects": [
    {
      "project": "Project A (Owner)",
      "selections": [
        {"type": "Req. lock", "date": "2026-06-15"},
        {"type": "SIT", "date": "2026-09-01"}
      ]
    },
    {
      "project": "Project B (Owner)",
      "selections": [
        {"type": "MVP Finish", "date": "2026-08-01"}
      ]
    }
  ]
}
```

### Server Changes

**None required.** `server.cjs` `handleMessage` already saves events with `event.type` truthy check (fixed during this session). The `batch_submit` event type will be persisted as-is to `$STATE_DIR/events`.

### Agent Workflow (SKILL.md Update)

**New Step 3 (replaces per-project loop):**

1. Parse `key milestone.md`, extract all projects
2. Sort projects: TBD-first, then missing-type-only, skip complete
3. Start visual companion server
4. Render ALL projects in one call to `render-milestone.sh`
5. Tell user: "请在浏览器中逐个检查并填写里程碑，完成后点击 Submit All"
6. User interacts in browser (0 agent turns)
7. Read `$STATE_DIR/events` once
8. Parse `batch_submit` event, iterate over projects
9. For each project with selections: apply updates to `key milestone.md`
10. Final summary

### Date Format Handling

Same as current: support both `YYYY-MM-DD` and `YYYYMMDD` input formats. Auto-correct `YYYYMMDD` → `YYYY-MM-DD` on submit. Validate year range 2026-2027.

## Files to Create/Modify

| File | Action | Purpose |
|------|--------|---------|
| `scripts/milestone-batch.html` | **Create** | New batch wizard template |
| `scripts/render-milestone.sh` | **Modify** | Support batch JSON format (array of projects) |
| `SKILL.md` | **Modify** | Update workflow to batch mode |
| `scripts/milestone-form.html` | **Keep** | Retained for single-project use cases |

## Scope

This change is scoped to the `markdown-check` skill only. No changes to `server.cjs`, `helper.js`, `frame-template.html`, or other brainstorm infrastructure.

## Testing

1. Start server, render batch with 3 test projects
2. Navigate prev/next, verify each project displays correctly
3. Check/uncheck milestones, verify date inputs toggle
4. Submit all, verify event is written to `$STATE_DIR/events`
5. Verify agent can parse the batch event and apply updates
