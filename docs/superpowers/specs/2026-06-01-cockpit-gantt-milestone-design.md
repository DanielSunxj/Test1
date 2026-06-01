# Cockpit Gantt Chart: Adopt milestone.html Design

**Date**: 2026-06-01
**Status**: Approved
**Scope**: Replace the Gantt timeline section in `project-cockpit.html` with the design from `milestone.html`

## Goal

Replace the simplified Gantt timeline in `project-cockpit.html` (lines 1240-1344) with the full-featured design from `milestone.html`, including dynamic data, category grouping, emoji markers, today line, and hover cards.

## What Changes

### 1. Data Source

- Add `MILESTONE_DATA` array (from `milestone.html`) as the single source of truth for the Gantt
- Each entry: `{ id, name, className, projects: [{ name, assignee, milestones: [{ date, icon, type, title }] }] }`
- Data is shared between `project-cockpit.html` and `milestone.html` — both files reference the same structure

### 2. Category-Grouped Rows

- Group projects by team: SSOT, Ontology, Knowledge Agent, E2E Knowledge Eval
- Each category gets a collapsible header with project count badge
- Category headers use left-border color coding (blue/green/orange/purple)

### 3. Milestone Markers

- Replace CSS diamond markers with emoji-based markers (🔐, ✍️, 🎯, 🏆, 🧪, ✅, 🚀)
- Markers positioned by date percentage across the timeline
- Multi-milestone stacking: same-date milestones stack vertically with fixed row height

### 4. Dynamic Month Headers

- Compute timeline range from min/max dates in `MILESTONE_DATA`
- Render month columns dynamically (e.g., 2026-06 through 2027-03)
- No more hardcoded 10-column grid

### 5. Today Line

- Red vertical line at current date position
- Label shows "Today 2026-06-01"
- Updates on window resize

### 6. Hover Cards

- Floating card on milestone marker hover
- Shows: icon, type, date, title
- Auto-positions to stay within viewport

### 7. Legend

- Add milestone type legend below summary bar (🔑 req.lock, ✍️ spec sign off, etc.)

## What Stays the Same

- Summary bar (Green/Yellow/Red/Review chips) — unchanged
- Project cards (status, risks, dependencies, phases) — unchanged
- Overall page layout and styling — unchanged
- The project cards section remains above the Gantt

## Files to Modify

- `project-cockpit.html` — replace Gantt section, add `MILESTONE_DATA`, add legend, add card element

## Out of Scope

- Stats bar from `milestone.html` — not added
- Restructuring project cards by category — cards stay flat
- Shared JS module — both files remain self-contained
