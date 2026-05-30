# Design: Simplify html-update SKILL.md

## Goal

Remove HTML implementation details from `html-update/SKILL.md` since the actual work is done by `generate_html.py` and the template file. The skill should focus on trigger conditions, usage, and data format.

## Changes

### File: `.claude/skills/html-update/SKILL.md`

**Delete:** `HTML Output Specification` section (lines 70-138, ~68 lines)

This includes:
- Layout grid specs
- Rendering Approach (JS dynamic rendering)
- Project Row HTML structure
- Milestone Rendering JS logic
- Same-date stacking
- Label-Marker Alignment + Collision Detection
- Row Height Auto-adjustment
- TBD Handling
- Assignees
- Today Marker Line
- Legend
- Interactions

**Keep:**
- Frontmatter (trigger description)
- Overview
- Steps (usage)
- Script Details (high-level: parse → fill → verify)
- Markdown Format (data format for users)
- Verification (behavior description)

## Result

Skill doc shrinks from ~186 lines to ~80 lines, focused on "when to trigger, how to use, data format".
