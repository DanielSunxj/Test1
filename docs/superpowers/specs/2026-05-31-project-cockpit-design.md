# Design: Project Cockpit for Weekly PM Review

**Date:** 2026-05-31
**Status:** Approved
**Author:** Claude (brainstorming session)

## Problem

The current system is milestone-centric. It can record, check, and visualize milestones, but it cannot answer the core questions a PM needs during weekly review:

1. What is the current state of each project?
2. What changed this week?
3. What is the next key action?
4. What risks, blockers, or dependencies need attention?
5. Which items need coordination or escalation?

For small-team collaboration and cross-team coordination, the top-level object should be the **project**, not the milestone. Milestones remain important, but they should support project review rather than define the whole system.

## Decision Summary

- Promote **Project Cockpit** to the top-level concept.
- Keep **milestones/timeline** as a subordinate module.
- Use a new project-centric source file, `project-cockpit.md`, for status, summary, risk, dependency, and review metadata.
- Keep `key milestone.md` as the milestone/timeline source of truth in v1.
- Render a primary cockpit page with **complete management cards** and a **compact timeline module** below the cards.
- Keep `milestone.html` as a detailed standalone timeline page.
- Rename existing skills from implementation-oriented names to business-oriented names.

## Goals

- Support weekly project review for small teams and cross-team coordination.
- Let a PM scan project status, summary, next action, next milestone, risk, dependency, and support needs in one place.
- Preserve the existing milestone investment instead of replacing it.
- Keep the system lightweight and human-editable.
- Avoid turning the cockpit into a task management tool.

## Non-Goals

- Replacing Jira, Linear, Feishu tasks, or any other execution tracker.
- Managing detailed action items, assignee-level task breakdowns, or sprint boards.
- Building a heavyweight governance workflow with many approval gates.
- Using the timeline to explain all project health information.

## Primary Users and Scenarios

### Primary users

- PMs running weekly project review
- Team leads coordinating several related projects
- Cross-team stakeholders who need quick situational awareness
- Managers scanning which items need support

### Primary scenarios

1. **Weekly review:** scan all projects and decide what needs discussion.
2. **Cross-team sync:** identify dependency issues and support requests.
3. **Status refresh:** update project status and summary before a meeting.
4. **Schedule context:** use milestones to understand timing risk and upcoming checkpoints.

## Naming Decision

The system should no longer use **milestone** as the umbrella term.

### Top-level concept

Use **Project Cockpit** as the main name for the system.

### Module concept

Use **Milestone** and **Timeline** as module names under Project Cockpit.

### Naming rule for future skills

Use **business object + management action** naming:

- Good: `project-status-update`
- Good: `project-health-check`
- Good: `timeline-render`
- Avoid: `markdown-update`
- Avoid: `html-update`

The name should tell a PM what management action the skill performs, not what file format it edits.

## Source of Truth and Data Model

The v1 design uses **two linked source files**.

### 1. `project-cockpit.md`

This is the project-centric source of truth for weekly review data.

Each project stores:

- project name
- owner
- category/domain
- collaborating teams
- status
- last updated date
- one-line summary
- this week progress
- next week focus
- current phase
- next milestone
- top risk
- dependency
- support needed
- confidence
- weekly review flag

Proposed structure:

```markdown
# Project Cockpit

## Knowledge Agent

### Super Agent
- owner: GL
- collaborating_teams: KA, Ontology, Search
- status: Yellow
- last_updated: 2026-05-31
- summary: MVP is on track, but SIT is not locked.
- this_week: Finished tooltip and milestone cleanup.
- next_week: Lock SIT and confirm UAT owner.
- current_phase: Build
- next_milestone: SIT | 2026-08-15
- top_risk: Search team dependency is unresolved.
- dependency: Search API readiness
- support_needed: Confirm Search owner and delivery commitment.
- confidence: Medium
- weekly_review: Yes
```

### 2. `key milestone.md`

This remains the milestone/timeline source of truth in v1.

It keeps the existing hierarchy:

```markdown
## Category

### Project Name (Owner)
- [里程碑][Type] YYYY-MM-DD: Title
```

### Join strategy

The join key between the two files is the **normalized project title**.

Normalization rule in v1:

- In `project-cockpit.md`, the H3 text is the canonical project title.
- In `key milestone.md`, derive the project title from the H3 by stripping a trailing owner suffix in English or Chinese parentheses, such as ` (GL)` or `（GL）`.
- Preserve internal parentheses that are part of the title; only strip the final owner suffix.
- Matching is performed on the normalized title, not the raw H3 text.

- `project-cockpit.md` provides project health data.
- `key milestone.md` provides milestone sequence and dates.
- Renderers must verify that normalized project titles match across the two files.

## Core Project Card Schema

Each project card uses five fixed sections.

### 1. Header

- Project name
- Owner
- Collaborating teams
- Status badge: Green / Yellow / Red
- Last updated

### 2. Summary

- A one-line management judgment
- This is the current conclusion, not a changelog

### 3. Execution

- This week
- Next week
- Next milestone

### 4. Management

- Top risk
- Dependency
- Support needed / escalation needed

### 5. Meta

- Current phase
- Confidence: High / Medium / Low
- Weekly review flag

## Status Semantics

### Green

Project is on track. No active blocker or manager intervention is needed.

### Yellow

Project has a meaningful risk, unresolved dependency, or confidence issue, but there is still a working path forward.

### Red

Project is blocked, materially off-track, or requires active coordination/escalation.

## Sorting and Review Priority

The cockpit page should sort projects by management priority, not by category alone.

### Primary order

1. Red
2. Yellow
3. Green

### Secondary order within the same status

1. Projects with active blockers
2. Projects with unresolved dependencies
3. Projects with stale updates
4. Remaining projects

### Stale update rule

A project is stale if `last_updated` is more than **7 days** old.

This rule matches the intended weekly review cadence.

## Presentation Architecture

The system should use a **two-layer presentation model**.

### Primary page: `project-cockpit.html`

This is the main page for weekly review.

It contains:

1. **Top summary bar**
   - Project counts by Green / Yellow / Red
   - Count of projects flagged for weekly review
2. **Project card list**
   - Full management cards
   - Sorted by the review priority rules above
3. **Compact timeline module**
   - Displayed below the cards
   - Same project order as the card list
   - Used as schedule context, not as the primary management surface

### Secondary page: `milestone.html`

This remains the detailed standalone timeline view.

It should continue to focus on:

- project rows
- milestone markers
- date positioning
- milestone labels and collision handling

It should not try to become the main project review surface.

## Timeline Module Role

The timeline module is an **auxiliary view**.

It is responsible for:

- showing phase and milestone rhythm
- making schedule timing visible
- helping users judge timing risk quickly

It is not responsible for:

- carrying the project summary narrative
- explaining risk and dependencies in full
- replacing the management card

## HTML Rendering Strategy

### Cockpit rendering flow

```text
project-cockpit.md + key milestone.md -> cockpit renderer -> project-cockpit.html
```

### Timeline rendering flow

```text
key milestone.md -> timeline renderer -> milestone.html
```

### Rendering rules

- `project-cockpit.html` should render only projects that exist in `project-cockpit.md`.
- The cockpit renderer should attempt to match a timeline for each project from `key milestone.md`.
- Missing timeline matches should be reported as validation warnings.
- `milestone.html` should continue rendering from milestone data only.

## Validation and Error Handling

### Validation rules

1. Normalized project titles must match across the two source files.
2. Status must be one of: `Green`, `Yellow`, `Red`.
3. Confidence must be one of: `High`, `Medium`, `Low`.
4. `last_updated` must be a valid `YYYY-MM-DD` date.
5. `next_milestone` should match a real milestone entry when both title and date are present.

### Error handling behavior

- If a project exists in `project-cockpit.md` but not in `key milestone.md`, render the card and show a validation warning for the missing timeline.
- If a project exists in `key milestone.md` but not in `project-cockpit.md`, keep rendering it in `milestone.html` and surface it through a future health-check skill as needing intake.
- If a milestone date is `TBD`, exclude it from date-based timeline positioning and surface it through milestone review workflows.

## Skill Architecture

### Phase 1: minimum viable cockpit

1. `project-intake`
   - Create a new project entry in `project-cockpit.md`
   - Capture owner, collaborating teams, current phase, and review fields
2. `project-status-update`
   - Update status, summary, this week, next week, and last updated
3. `weekly-summary`
   - Generate the weekly review view from project data
4. `milestone-update`
   - Manage milestone records in `key milestone.md`
5. `timeline-render`
   - Generate `milestone.html` from milestone data

### Phase 2: cross-team coordination support

1. `project-risk-update`
2. `project-dependency-update`
3. `project-health-check`

### Phase 3: portfolio management support

1. `portfolio-summary`
2. `escalation-check`
3. `meeting-pack`

## Existing Skill Rename Map

Rename the current skills directly:

- `markdown-update` -> `milestone-update`
- `markdown-check` -> `milestone-check`
- `html-update` -> `timeline-render`

This keeps the milestone module explicit while removing file-format language from user-facing operations.

## Why the Chosen UI Direction Wins

The approved direction is:

- **full management cards first**
- **compact timeline below**

This works better than a single overloaded timeline page because:

1. Weekly review starts from project health, not from date markers.
2. Status, risk, and support needs need text hierarchy, not marker density.
3. Milestone timing is still visible without becoming the only framing device.
4. The design can grow to include dependency and escalation workflows without collapsing into a crowded table.

## Testing Strategy

### Data tests

- Verify every project in `project-cockpit.md` parses successfully.
- Verify status and confidence enums reject invalid values.
- Verify stale update detection uses the 7-day rule.
- Verify project-name join checks report mismatches.

### Rendering tests

- Verify projects sort Red -> Yellow -> Green.
- Verify stale projects are deprioritized correctly within each group.
- Verify compact timeline ordering matches card ordering.
- Verify `milestone.html` still renders correctly for timeline-only use.

### Review flow tests

- Verify a PM can identify the attention list from the top of the page.
- Verify each card answers: current state, this week, next step, next milestone, risk, dependency, support needed.
- Verify the timeline helps with schedule context without forcing the user to decode project status from markers.

## Success Criteria

The design is successful when a PM can open the cockpit and answer these questions quickly:

1. Which projects need discussion this week?
2. What is the current judgment on each project?
3. What is the next key action or milestone?
4. What risks or dependencies need coordination?
5. Which items need manager support?

If those answers require opening the detailed timeline first, the cockpit has failed its primary job.
