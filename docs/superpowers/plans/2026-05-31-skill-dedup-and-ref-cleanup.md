# Skill Dedup & Cross-Reference Cleanup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Remove 3 duplicate skill directories and fix all stale cross-references.

**Architecture:** Delete `markdown-update/`, `html-update/`, `markdown-check/` directories, then fix 4 cross-references in remaining skills and README.

**Tech Stack:** Shell (rm), Markdown editing

---

### Task 1: Delete duplicate skill directories

**Files:**
- Delete: `.claude/skills/markdown-update/`
- Delete: `.claude/skills/html-update/`
- Delete: `.claude/skills/markdown-check/`

- [ ] **Step 1: Verify duplicates are identical to their counterparts**

```bash
diff -rq .claude/skills/markdown-update .claude/skills/milestone-update
diff -rq .claude/skills/html-update .claude/skills/timeline-render
diff -rq .claude/skills/markdown-check .claude/skills/milestone-check
```

Expected: All diffs report identical content (or no differences).

- [ ] **Step 2: Delete the 3 duplicate directories**

```bash
rm -rf .claude/skills/markdown-update
rm -rf .claude/skills/html-update
rm -rf .claude/skills/markdown-check
```

- [ ] **Step 3: Verify deletion**

```bash
ls .claude/skills/
```

Expected: Only 6 directories remain: `milestone-update`, `timeline-render`, `milestone-check`, `project-intake`, `project-status-update`, `weekly-summary`.

- [ ] **Step 4: Commit**

```bash
git add -A .claude/skills/
git commit -m "chore: remove 3 duplicate skill directories (markdown-update, html-update, markdown-check)"
```

---

### Task 2: Fix cross-references in timeline-render/SKILL.md

**Files:**
- Modify: `.claude/skills/timeline-render/SKILL.md:22`

- [ ] **Step 1: Fix script path**

In `.claude/skills/timeline-render/SKILL.md`, line 22, replace:

```
python .claude/skills/html-update/scripts/generate_html.py "key milestone.md" "milestone.html"
```

with:

```
python .claude/skills/timeline-render/scripts/generate_html.py "key milestone.md" "milestone.html"
```

- [ ] **Step 2: Verify no other references to html-update remain**

```bash
grep -rn "html-update" .claude/skills/timeline-render/
```

Expected: No output (no remaining references).

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/timeline-render/SKILL.md
git commit -m "fix: update timeline-render script path from html-update to own directory"
```

---

### Task 3: Fix cross-references in milestone-check/SKILL.md

**Files:**
- Modify: `.claude/skills/milestone-check/SKILL.md:133,226`

- [ ] **Step 1: Fix SKILL_DIR path (line 133)**

In `.claude/skills/milestone-check/SKILL.md`, line 133, replace:

```
SKILL_DIR="<skill-base-dir>/.claude/skills/markdown-check"
```

with:

```
SKILL_DIR="<skill-base-dir>/.claude/skills/milestone-check"
```

- [ ] **Step 2: Fix skill name reference (line 226)**

In `.claude/skills/milestone-check/SKILL.md`, line 226, replace:

```
- **与 markdown-update 协作**：如果用户确认要补充，使用 markdown-update skill 的格式规范来添加
```

with:

```
- **与 milestone-update 协作**：如果用户确认要补充，使用 milestone-update skill 的格式规范来添加
```

- [ ] **Step 3: Verify no other references to markdown-check or markdown-update remain**

```bash
grep -rn "markdown-check\|markdown-update" .claude/skills/milestone-check/
```

Expected: No output.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/milestone-check/SKILL.md
git commit -m "fix: update milestone-check cross-references from markdown-check/markdown-update"
```

---

### Task 4: Update README.md

**Files:**
- Modify: `README.md:71-77`

- [ ] **Step 1: Remove the legacy rename table**

In `README.md`, delete lines 71-77:

```markdown
### 旧版 Skills（保留兼容）

| Skill | 新名称 | 说明 |
|-------|--------|------|
| `markdown-update` | `milestone-update` | 已重命名 |
| `markdown-check` | `milestone-check` | 已重命名 |
| `html-update` | `timeline-render` | 已重命名 |
```

- [ ] **Step 2: Verify README is clean**

```bash
grep -n "markdown-update\|markdown-check\|html-update" README.md
```

Expected: No output.

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: remove legacy skill rename table from README"
```

---

### Task 5: Final verification

- [ ] **Step 1: Verify no stale references anywhere in the repo**

```bash
grep -rn "markdown-update\|markdown-check\|html-update" --include="*.md" --include="*.py" --include="*.sh" .claude/ README.md
```

Expected: No output.

- [ ] **Step 2: List final skill directories**

```bash
ls .claude/skills/
```

Expected: 6 directories, all with correct names.

- [ ] **Step 3: Verify git status is clean**

```bash
git status
```

Expected: Nothing to commit, working tree clean.
