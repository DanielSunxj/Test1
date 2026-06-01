# Design: Skill Dedup & Cross-Reference Cleanup

## Goal

Remove 3 duplicate skill directories and fix stale cross-references across the remaining skills and README.

## Background

The project has 6 distinct skills but 9 skill directories due to 3 exact-duplicate pairs created during parallel development:

| Keep | Delete | Reason |
|------|--------|--------|
| `milestone-update` | `markdown-update` | Identical SKILL.md, same target file |
| `timeline-render` | `html-update` | Identical SKILL.md, same scripts |
| `milestone-check` | `markdown-check` | Identical SKILL.md, same scripts |

## Changes

### 1. Delete duplicate directories

Remove these 3 directories entirely:

- `.claude/skills/markdown-update/`
- `.claude/skills/html-update/`
- `.claude/skills/markdown-check/`

### 2. Fix cross-references in remaining skills

**File: `.claude/skills/timeline-render/SKILL.md`**

Line 22 — script path points to deleted directory:
```
python .claude/skills/html-update/scripts/generate_html.py ...
```
→
```
python .claude/skills/timeline-render/scripts/generate_html.py ...
```

**File: `.claude/skills/milestone-check/SKILL.md`**

Line 133 — SKILL_DIR points to deleted directory:
```
SKILL_DIR="<skill-base-dir>/.claude/skills/markdown-check"
```
→
```
SKILL_DIR="<skill-base-dir>/.claude/skills/milestone-check"
```

Line 226 — references old skill name:
```
与 markdown-update 协作：...使用 markdown-update skill 的格式规范
```
→
```
与 milestone-update 协作：...使用 milestone-update skill 的格式规范
```

### 3. Update README.md

Lines 75-77 currently document the old→new rename mapping:
```
| `markdown-update` | `milestone-update` | 已重命名 |
| `markdown-check` | `milestone-check` | 已重命名 |
| `html-update` | `timeline-render` | 已重命名 |
```

These rows should be removed — the old directories no longer exist, so the mapping is no longer useful.

## Result

- 6 skill directories (down from 9), each with a unique purpose
- All cross-references point to existing directories and skill names
- README reflects current state without legacy rename notes
