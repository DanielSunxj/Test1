# Single-Source Milestone Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Consolidate `key milestone.md` as the sole entry point — merge cockpit status data into it, update scripts and skills, delete duplicates.

**Architecture:** `key milestone.md` gains `#### Milestones` and `#### Status` H4 sub-sections under each H3 project. Two Python scripts parse this single file to generate `milestone.html` (Gantt) and `project-cockpit.html` (weekly review). Skills are updated to operate on the unified format.

**Tech Stack:** Python 3, HTML templates, Markdown parsing

---

## File Map

| File | Action | Purpose |
|------|--------|---------|
| `key milestone.md` | Modify | Add H4 sections, port cockpit data |
| `scripts/generate_cockpit.py` | Modify | Parse single file instead of two |
| `.claude/skills/timeline-render/scripts/generate_html.py` | Modify | Handle H4 format |
| `tests/test_cockpit_parser.py` | Modify | Adapt to new single-file format |
| `.claude/skills/milestone-update/SKILL.md` | Modify | Add Status field editing |
| `.claude/skills/project-status-update/SKILL.md` | Modify | Retarget to key milestone.md |
| `.claude/skills/project-intake/SKILL.md` | Modify | Retarget to key milestone.md |
| `.claude/skills/milestone-check/SKILL.md` | Modify | Add Status completeness check |
| `.claude/skills/weekly-summary/SKILL.md` | Modify | Single file source |
| `.claude/skills/timeline-render/SKILL.md` | Modify | H4 format reference |
| `.claude/skills/markdown-update/` | Delete | Duplicate of milestone-update |
| `.claude/skills/markdown-check/` | Delete | Duplicate of milestone-check |
| `.claude/skills/html-update/` | Delete | Duplicate of timeline-render |
| `project-cockpit.md` | Delete | Data merged into key milestone.md |

---

### Task 1: Migrate `key milestone.md` to H4 format

**Files:**
- Modify: `key milestone.md`
- Modify: `project-cockpit.md` (read only, for porting data)

This is a data migration — add `#### Milestones` and `#### Status` H4 sections to every H3 project, and port cockpit status data from `project-cockpit.md`.

- [ ] **Step 1: Read both source files**

Read the current `key milestone.md` and `project-cockpit.md` to understand all projects and their data.

- [ ] **Step 2: Migrate each H3 project section**

For each H3 project in `key milestone.md`, transform from:

```markdown
### Project Name (Owner)
- [里程碑][Go live] 2026-06-30: Go live
- [里程碑][SIT] 2026-09-01: SIT
```

To:

```markdown
### Project Name (Owner)

#### Milestones
- [Go live] 2026-06-30: Go live
- [SIT] 2026-09-01: SIT

#### Status
- status: Green
- summary: On track for go live.
- this_week: Continued development.
- next_week: Continue features.
- current_phase: Build
- next_milestone: Go live | 2026-07-30
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No
- last_updated: 2026-05-31
```

Key changes:
1. Add blank line after H3
2. Add `#### Milestones` heading
3. Drop `[里程碑]` prefix from milestone lines (keep `[Type]`)
4. Add blank line, then `#### Status` heading
5. Port matching `- key: value` lines from `project-cockpit.md` (match by normalized project title)

For projects that exist in `key milestone.md` but NOT in `project-cockpit.md`, use these defaults for Status fields:
```
- status: Green
- summary: TBD
- this_week: TBD
- next_week: TBD
- current_phase: Planning
- next_milestone: TBD
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No
- last_updated: YYYY-MM-DD (today)
```

- [ ] **Step 3: Verify migration**

Count projects in old vs new format, verify no data was lost. Run:
```bash
grep -c "^### " "key milestone.md"
```
Should match the original count.

- [ ] **Step 4: Commit**

```bash
git add "key milestone.md"
git commit -m "feat: migrate key milestone.md to H4 format with Status sections"
```

---

### Task 2: Update `generate_cockpit.py` to parse single file

**Files:**
- Modify: `scripts/generate_cockpit.py`

- [ ] **Step 1: Replace `parse_cockpit` and `parse_milestone` with unified parser**

The current script has two separate parsers and a join step. Replace with a single `parse_milestone_md()` function that reads the new H4 format.

Replace the `parse_cockpit` function (lines 40-86) and `parse_milestone` function (lines 89-136) with:

```python
def parse_milestone_md(filepath):
    """Parse key milestone.md with H4 sections into list of project dicts."""
    projects = []
    current_category = None
    current_project = None
    current_section = None  # 'milestones' or 'status'
    file_lines = Path(filepath).read_text(encoding='utf-8').splitlines()

    for line in file_lines:
        stripped = line.strip()

        if stripped.startswith('## ') and not stripped.startswith('### '):
            current_category = stripped[3:].strip()
            current_project = None
            current_section = None
            continue

        if stripped.startswith('### '):
            header = stripped[4:].strip()
            m = re.match(r'^(.+?)\s*[（(](.+?)[）)]\s*$', header)
            if m:
                project_name = m.group(1).strip()
                assignee = m.group(2).strip()
            else:
                project_name = header
                assignee = ''
            current_project = {
                'raw_title': header,
                'normalized_title': normalize_project_title(header),
                'name': project_name,
                'assignee': assignee,
                'category': current_category or '',
                'owner': assignee,
                'collaborating_teams': current_category or '',
                'milestones': [],
                'status': 'Green',
                'last_updated': '',
                'summary': '',
                'this_week': '',
                'next_week': '',
                'current_phase': '',
                'next_milestone': '',
                'top_risk': '',
                'dependency': '',
                'support_needed': '',
                'confidence': 'High',
                'weekly_review': 'No',
            }
            projects.append(current_project)
            current_section = None
            continue

        if stripped.startswith('#### Milestones'):
            current_section = 'milestones'
            continue

        if stripped.startswith('#### Status'):
            current_section = 'status'
            continue

        if current_project and current_section == 'milestones':
            m = re.match(r'^-\s*\[(.+?)\]\s*(\S+):\s*(.+)$', stripped)
            if m:
                current_project['milestones'].append({
                    'type': m.group(1),
                    'date': m.group(2),
                    'title': m.group(3).strip(),
                })

        if current_project and current_section == 'status':
            if stripped.startswith('- ') and ': ' in stripped:
                key, _, value = stripped[2:].partition(': ')
                key = key.strip()
                value = value.strip()
                if key in current_project:
                    current_project[key] = value

    return projects
```

- [ ] **Step 2: Remove the `join_cockpit_and_milestone` function**

Delete the `join_cockpit_and_milestone` function (lines 139-157) entirely — it's no longer needed.

- [ ] **Step 3: Update `render_cockpit` to use single-file parser**

Replace the `render_cockpit` function (lines 312-338):

```python
def render_cockpit(milestone_path, output_path):
    """Parse key milestone.md and render cockpit HTML."""
    projects = parse_milestone_md(milestone_path)
    sorted_projects = sort_projects(projects)

    # Read template
    template = Path(__file__).parent.parent / 'templates' / 'cockpit_template.html'
    html = template.read_text(encoding='utf-8')

    # Fill placeholders
    html = html.replace('{{SUMMARY_CHIPS}}', render_summary_chips(sorted_projects))
    html = html.replace('{{PROJECT_CARDS}}', '\n        '.join(render_card(p) for p in sorted_projects))
    html = html.replace('{{TIMELINE_ROWS}}', render_timeline_rows(sorted_projects))

    warnings_html = render_warnings(sorted_projects)
    html = html.replace('{{WARNINGS}}', warnings_html)

    Path(output_path).write_text(html, encoding='utf-8')

    # Collect warnings for return
    warnings = [f'Project "{p["raw_title"]}" has no matching timeline entry.' for p in projects if not p.get('milestones')]
    return warnings
```

- [ ] **Step 4: Update `__main__` block**

Replace the `__main__` block (lines 341-350):

```python
if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: python generate_cockpit.py <milestone.md> <output.html>")
        sys.exit(1)
    warnings = render_cockpit(sys.argv[1], sys.argv[2])
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")
    print(f"Generated: {sys.argv[2]}")
```

- [ ] **Step 5: Commit**

```bash
git add scripts/generate_cockpit.py
git commit -m "refactor: generate_cockpit.py parses single key milestone.md"
```

---

### Task 3: Update `generate_html.py` for H4 format

**Files:**
- Modify: `.claude/skills/timeline-render/scripts/generate_html.py`

- [ ] **Step 1: Update `parse_markdown` to handle H4 sections**

The current parser (lines 37-88) matches `- [里程碑][Type]` lines. Update it to also handle the new format `- [Type]` (without `[里程碑]` prefix) and skip `#### Status` sections.

Replace the `parse_markdown` function:

```python
def parse_markdown(filepath):
    """Parse key milestone.md, return structured data."""
    categories = []
    current_category = None
    current_section = None

    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in lines:
        stripped = line.strip()

        if stripped.startswith('## ') and not stripped.startswith('### '):
            cat_name = stripped[3:].strip()
            current_category = {'name': cat_name, 'projects': []}
            categories.append(current_category)
            current_section = None
            continue

        if stripped.startswith('### ') and current_category is not None:
            header = stripped[4:].strip()
            match = re.match(r'^(.+?)\s*[（(](.+?)[）)]\s*$', header)
            if match:
                project_name = match.group(1).strip()
                assignee = match.group(2).strip()
            else:
                project_name = header
                assignee = ''
            current_category['projects'].append({
                'name': project_name,
                'assignee': assignee,
                'milestones': []
            })
            current_section = None
            continue

        if stripped.startswith('#### Milestones'):
            current_section = 'milestones'
            continue

        if stripped.startswith('#### Status'):
            current_section = 'status'
            continue

        # Only parse milestones under #### Milestones section
        if current_section == 'milestones' and current_category and current_category['projects']:
            # New format: - [Type] date: title
            m = re.match(r'^-\s*\[(.+?)\]\s*(\S+):\s*(.+)$', stripped)
            if m:
                milestone_type = m.group(1)
                date_str = m.group(2)
                title = m.group(3).strip()
                icon = MILESTONE_ICONS.get(milestone_type, '📌')
                current_category['projects'][-1]['milestones'].append({
                    'type': milestone_type,
                    'date': date_str,
                    'title': title,
                    'icon': icon
                })

    return categories
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/timeline-render/scripts/generate_html.py
git commit -m "feat: generate_html.py handles H4 milestone/status format"
```

---

### Task 4: Update tests for new format

**Files:**
- Modify: `tests/test_cockpit_parser.py`

- [ ] **Step 1: Rewrite tests for single-file format**

Replace the entire test file:

```python
import pytest
from scripts.generate_cockpit import normalize_project_title, parse_milestone_md, render_cockpit


def test_normalize_strips_english_owner_suffix():
    assert normalize_project_title("Super Agent (GL)") == "Super Agent"


def test_normalize_strips_chinese_owner_suffix():
    assert normalize_project_title("KMP Migration - Ops Feature（Alex）") == "KMP Migration - Ops Feature"


def test_normalize_preserves_internal_parentheses():
    assert normalize_project_title("ESS sunset (Alex,GL)") == "ESS sunset"


def test_normalize_no_suffix():
    assert normalize_project_title("AI Editor") == "AI Editor"


def test_normalize_strips_trailing_spaces():
    assert normalize_project_title("  Super Agent (GL)  ") == "Super Agent"


def test_parse_milestone_md_with_h4_sections(tmp_path):
    md = tmp_path / "key milestone.md"
    md.write_text("""# Key Milestones

## Test

### Test Project (Alice)

#### Milestones
- [Go live] 2026-10-12: Go live
- [SIT] 2026-09-01: SIT

#### Status
- status: Yellow
- summary: Some summary.
- this_week: Did stuff.
- next_week: Will do stuff.
- current_phase: Build
- next_milestone: Go live | 2026-10-12
- top_risk: Some risk
- dependency: Some dep
- support_needed: Need help
- confidence: Medium
- weekly_review: Yes
- last_updated: 2026-05-31
""", encoding='utf-8')

    projects = parse_milestone_md(str(md))
    assert len(projects) == 1
    p = projects[0]
    assert p['name'] == 'Test Project'
    assert p['assignee'] == 'Alice'
    assert len(p['milestones']) == 2
    assert p['milestones'][0]['type'] == 'Go live'
    assert p['milestones'][0]['date'] == '2026-10-12'
    assert p['status'] == 'Yellow'
    assert p['summary'] == 'Some summary.'
    assert p['top_risk'] == 'Some risk'


def test_parse_milestone_md_tbd_skipped(tmp_path):
    md = tmp_path / "key milestone.md"
    md.write_text("""# Key Milestones

## Test

### TBD Project (Bob)

#### Milestones
- [Go live] TBD: Go live
- [SIT] 2026-09-01: SIT

#### Status
- status: Green
- summary: TBD
- this_week: TBD
- next_week: TBD
- current_phase: Planning
- next_milestone: TBD
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No
- last_updated: 2026-06-01
""", encoding='utf-8')

    projects = parse_milestone_md(str(md))
    assert len(projects) == 1
    # TBD milestone should still be parsed (rendering skips TBD)
    assert len(projects[0]['milestones']) == 1
    assert projects[0]['milestones'][0]['date'] == 'TBD'


def test_render_cockpit_html(tmp_path):
    md = tmp_path / "key milestone.md"
    md.write_text("""# Key Milestones

## Test

### Test Project (Alice)

#### Milestones
- [Go live] 2026-10-12: Go live

#### Status
- status: Yellow
- summary: Test summary.
- this_week: Did stuff.
- next_week: Will do stuff.
- current_phase: Build
- next_milestone: Go live | 2026-10-12
- top_risk: Some risk
- dependency: Some dep
- support_needed: Need help
- confidence: Medium
- weekly_review: Yes
- last_updated: 2026-05-31
""", encoding='utf-8')

    output = tmp_path / "project-cockpit.html"
    warnings = render_cockpit(str(md), str(output))

    assert output.exists()
    html = output.read_text(encoding='utf-8')
    assert 'Test Project' in html
    assert 'status-yellow' in html
    assert 'Test summary.' in html
    assert 'Some risk' in html
    assert 'Some dep' in html
    assert 'Need help' in html
```

- [ ] **Step 2: Run tests to verify they pass**

```bash
cd /home/gaoby3/project/ukm-tracking && python -m pytest tests/test_cockpit_parser.py -v
```

Expected: All tests pass.

- [ ] **Step 3: Commit**

```bash
git add tests/test_cockpit_parser.py
git commit -m "test: update tests for single-file milestone format"
```

---

### Task 5: Update `milestone-update` skill

**Files:**
- Modify: `.claude/skills/milestone-update/SKILL.md`

- [ ] **Step 1: Update format specification in SKILL.md**

Update the "格式规范" section to reflect the new H4 format. Replace the format example:

```markdown
## 格式规范

### 分类结构

文件使用 H2 标题作为分类，H3 标题作为项目，H4 子标题区分里程碑和状态：

```markdown
# Key Milestones

## SSOT

### Project Name (Owner)

#### Milestones
- [Go live] 2026-06-30: Go live
- [SIT] 2026-09-01: SIT

#### Status
- status: Green
- summary: On track.
- this_week: ...
- next_week: ...
```
```

Update the "里程碑格式" section to show the new format (no `[里程碑]` prefix):

```markdown
### 里程碑格式

每条里程碑必须严格遵循以下格式（在 `#### Milestones` 下）：

```
- [Type] YYYY-MM-DD: Task name
```

Type 可选值：Go live, MVP Design, MVP Finish, Req. lock, Req. Spec Sign off, SIT, UAT, POC
```

Add a new section for Status fields:

```markdown
### Status 字段格式

在 `#### Status` 下，每条状态字段格式为：

```
- key: value
```

可编辑的字段：status, summary, this_week, next_week, current_phase, next_milestone, top_risk, dependency, support_needed, confidence, weekly_review
```

- [ ] **Step 2: Add Status field editing operation**

Add a new operation type "### 7. 更新 Status 字段" after the existing operations:

```markdown
### 7. 更新 Status 字段

用户说"更新项目状态"、"this week update"时：

1. 找到目标项目的 `#### Status` 部分
2. 确认要修改的字段和新值
3. 原地修改 `- key: value` 行
4. 自动更新 `last_updated` 为今天日期
```

- [ ] **Step 3: Update trigger description**

Add to the frontmatter description:
```
- "更新项目状态"、"更新 status"、"this week update"
```

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/milestone-update/SKILL.md
git commit -m "feat: milestone-update skill supports Status field editing"
```

---

### Task 6: Update `project-status-update` skill

**Files:**
- Modify: `.claude/skills/project-status-update/SKILL.md`

- [ ] **Step 1: Retarget all references from project-cockpit.md to key milestone.md**

Replace the entire SKILL.md content:

```markdown
---
name: project-status-update
description: >
  Update project status, summary, and weekly progress in key milestone.md.
  当用户提到以下场景时触发此 skill：
  - "更新项目状态"
  - "update project status"
  - "这个项目变黄了"
  - "更新本周进展"
  - "this week update"
  - "更新 cockpit"
---

# Project Status Update

Update project status, summary, this week, next week, and last updated in `key milestone.md`.

## Target File

`key milestone.md` — project status and review source of truth.

Status fields live under `#### Status` in each H3 project section.

## Updatable Fields

| Field | Values | Description |
|-------|--------|-------------|
| status | Green / Yellow / Red | Current project health |
| summary | Free text | One-line management judgment |
| this_week | Free text | What was done this week |
| next_week | Free text | What will be done next week |
| top_risk | Free text or None | Current top risk |
| dependency | Free text or None | External dependency |
| support_needed | Free text or None | What support is needed |
| current_phase | Planning / Build / Delivery | Current project phase |
| confidence | High / Medium / Low | Confidence level |
| weekly_review | Yes / No | Flag for weekly review |
| last_updated | YYYY-MM-DD | Auto-set to today |

## Execution Steps

### Step 1: Clarify with user

Ask for:
- Which project to update
- Which fields to change
- New values for each field

### Step 2: Read `key milestone.md`

Find the target project's `#### Status` section.

### Step 3: Show change plan

Show the diff (old → new) for each field. Wait for user confirmation.

### Step 4: Apply changes

Use Edit tool to modify the specific `- key: value` lines under `#### Status`.

### Step 5: Auto-update `last_updated`

Set `last_updated` to today's date.

### Step 6: Verify

Read the modified file to confirm changes are correct.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/project-status-update/SKILL.md
git commit -m "feat: project-status-update retargets to key milestone.md"
```

---

### Task 7: Update `project-intake` skill

**Files:**
- Modify: `.claude/skills/project-intake/SKILL.md`

- [ ] **Step 1: Retarget to key milestone.md with H4 format**

Replace the entire SKILL.md content:

```markdown
---
name: project-intake
description: >
  Create a new project entry in key milestone.md.
  当用户提到以下场景时触发此 skill：
  - "新建一个项目"
  - "加一个项目"
  - "注册一个新项目"
  - "add a new project"
  - "create project entry"
---

# Project Intake

Create a new project entry in `key milestone.md`.

## Target File

`key milestone.md` — project status and review source of truth.

## Format

Each project entry must follow this format under the correct H2 category:

```markdown
### Project Name (Owner)

#### Milestones
- [Go live] YYYY-MM-DD: Go live

#### Status
- status: Green
- summary: New project.
- this_week: TBD
- next_week: TBD
- current_phase: Planning
- next_milestone: TBD
- top_risk: None
- dependency: None
- support_needed: None
- confidence: High
- weekly_review: No
- last_updated: YYYY-MM-DD
```

## Execution Steps

### Step 1: Clarify with user

Ask for:
- Project name (required)
- Owner (required)
- Collaborating teams / category (optional, default last category)
- First milestone (optional, can add later)

### Step 2: Read `key milestone.md`

Find the correct H2 category section. If no category matches, ask the user which category to use.

### Step 3: Show change plan

Show the user the exact entry that will be added, wait for confirmation.

### Step 4: Insert entry

Use Edit tool to insert the new H3 entry (with `#### Milestones` and `#### Status` sections) at the correct position within the category.

### Step 5: Verify

Read the modified file to confirm the entry was inserted correctly.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/project-intake/SKILL.md
git commit -m "feat: project-intake creates H3 with Milestones and Status sections"
```

---

### Task 8: Update `milestone-check` skill

**Files:**
- Modify: `.claude/skills/milestone-check/SKILL.md`

- [ ] **Step 1: Update parsing references for H4 format**

In the SKILL.md, update the "Step 1: 读取并解析" section to reference the new format:

Replace:
```
对每个项目（H3 标题），提取：
- 项目名称和负责人
- 已有的里程碑类型列表
- 已有的里程碑日期
- TBD 标记的里程碑
- 缺失的里程碑类型（与 7 种标准类型对比）
```

With:
```
对每个项目（H3 标题），在 `#### Milestones` 下提取：
- 项目名称和负责人
- 已有的里程碑类型列表
- 已有的里程碑日期
- TBD 标记的里程碑
- 缺失的里程碑类型（与 7 种标准类型对比）

在 `#### Status` 下提取：
- status 是否存在
- summary 是否为 TBD
- last_updated 是否超过 7 天
```

- [ ] **Step 2: Add Status completeness check dimension**

Add a new section after "### 2. TBD 日期":

```markdown
### 3. Status 字段完整性

检查每个项目的 `#### Status` 部分：
- 所有必填字段是否存在（status, summary, current_phase, confidence）
- summary 是否仍为 TBD
- last_updated 是否超过 7 天（标记为 stale）
```

- [ ] **Step 3: Update the sorting priority**

In "### Step 2: 排序", add stale status projects:

```
按优先级排序项目：
1. 有 TBD 日期的项目（更紧急）
2. 仅有缺失类型的项目
3. Status stale（last_updated > 7天）的项目
4. 无缺失、无 TBD、非 stale 的项目（跳过，不询问）
```

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/milestone-check/SKILL.md
git commit -m "feat: milestone-check adds Status field completeness check"
```

---

### Task 9: Update `weekly-summary` skill

**Files:**
- Modify: `.claude/skills/weekly-summary/SKILL.md`

- [ ] **Step 1: Retarget to single file source**

Replace the "Target Files" section:

```markdown
## Target Files

- Source: `key milestone.md` (single source of truth)
- Output: `project-cockpit.html`
```

Replace the "Execution Steps" section:

```markdown
## Execution Steps

### Step 1: Render cockpit

```bash
python scripts/generate_cockpit.py "key milestone.md" project-cockpit.html
```

### Step 2: Report results

Show the user:
- Total projects counted
- Status distribution (Green/Yellow/Red)
- Number of projects flagged for weekly review
- Any validation warnings

### Step 3: Open in browser

The cockpit page can be opened directly at `project-cockpit.html`.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/weekly-summary/SKILL.md
git commit -m "feat: weekly-summary reads only key milestone.md"
```

---

### Task 10: Update `timeline-render` skill

**Files:**
- Modify: `.claude/skills/timeline-render/SKILL.md`

- [ ] **Step 1: Update markdown format reference**

Update the "Markdown Format" section:

```markdown
## Markdown Format

```markdown
## [Category Name]

### [Project Name] (Assignee)

#### Milestones
- [Go live] Date: Task name
- [SIT] Date: Task name

### [Project 2 Name] (Assignee)

#### Milestones
- [Go live] Date: Task name
```

### Parsing Rules

1. H2 (`##`) → Category
2. H3 (`###`) → Project (supports English parentheses `(name)` and Chinese parentheses `（name）`)
3. `#### Milestones` → start parsing milestone lines
4. `#### Status` → skip (not relevant for Gantt chart)
5. `- [Type] Date: Title` → Milestone under the Project
6. Each Project renders as one row with multiple milestone markers
7. TBD-date milestones are not rendered
```

- [ ] **Step 2: Update script path reference**

In the "Steps" section, update the script path from `html-update` to `timeline-render`:

```markdown
   python .claude/skills/timeline-render/scripts/generate_html.py "key milestone.md" "milestone.html"
```

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/timeline-render/SKILL.md
git commit -m "feat: timeline-render skill references H4 format"
```

---

### Task 11: Delete duplicate skills and cockpit file

**Files:**
- Delete: `.claude/skills/markdown-update/` (directory)
- Delete: `.claude/skills/markdown-check/` (directory)
- Delete: `.claude/skills/html-update/` (directory)
- Delete: `project-cockpit.md`

- [ ] **Step 1: Delete duplicate skill directories**

```bash
rm -rf .claude/skills/markdown-update
rm -rf .claude/skills/markdown-check
rm -rf .claude/skills/html-update
```

- [ ] **Step 2: Delete project-cockpit.md**

```bash
rm project-cockpit.md
```

- [ ] **Step 3: Verify no references to deleted files**

```bash
grep -r "project-cockpit\.md" --include="*.py" --include="*.md" --include="*.sh" . | grep -v ".git/" | grep -v ".claude/worktrees/" | grep -v "docs/superpowers/"
grep -r "markdown-update\|markdown-check\|html-update" --include="*.md" .claude/skills/ | grep -v "SKILL.md"
```

Expected: No relevant matches (only spec/plan docs may reference old names).

- [ ] **Step 4: Commit**

```bash
git add -A
git commit -m "chore: delete duplicate skills and project-cockpit.md"
```

---

### Task 12: Final verification

- [ ] **Step 1: Run all tests**

```bash
cd /home/gaoby3/project/ukm-tracking && python -m pytest tests/ -v
```

Expected: All tests pass.

- [ ] **Step 2: Generate both HTML outputs**

```bash
python .claude/skills/timeline-render/scripts/generate_html.py "key milestone.md" "milestone.html"
python scripts/generate_cockpit.py "key milestone.md" "project-cockpit.html"
```

Expected: Both generate without errors, verification passes.

- [ ] **Step 3: Final commit**

```bash
git add -A
git commit -m "chore: final verification — single-source milestone complete"
```
