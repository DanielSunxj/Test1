# Project-Based Milestone Structure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restructure milestone data from flat list to project-based hierarchy, update both skills to support the new format, and regenerate the gantt chart.

**Architecture:** Add H3-level "project" grouping to markdown. Each project contains one or more milestones. HTML renders one row per project with multiple timeline markers. Both skills updated to handle the new parsing and CRUD operations.

**Tech Stack:** Markdown, HTML/CSS/JS (single-file gantt chart), Claude Code skills (markdown files)

---

## File Map

| File | Action | Purpose |
|------|--------|---------|
| `key milestone.md` | Modify | Convert to H3 project format |
| `.claude/skills/markdown-update/SKILL.md` | Modify | Add project-level CRUD operations |
| `.claude/skills/html-update/SKILL.md` | Modify | Update parsing for H3 projects, render multi-marker rows |
| `milestone.html` | Regenerate | Rebuild gantt chart from new data |

---

### Task 1: Convert `key milestone.md` to Project Format

**Files:**
- Modify: `key milestone.md`

- [ ] **Step 1: Read current file**

Read `key milestone.md` to confirm current content.

- [ ] **Step 2: Convert SSOT section**

Replace the SSOT section. Each standalone milestone becomes its own H3 project:

```markdown
## SSOT

### modularpd+支持消费 (Jinrui)
- [里程碑][Go live] 2026-06-30: Go live

### MBG 90%完成 (Theo+Jiayuan)
- [里程碑][Go live] 2026-07-30: Go live

### ukm chatbot (Jiayuan)
- [里程碑][Go live] 2026-07-30: Go live

### 支持lupe+pc (Daniel)
- [里程碑][Go live] 2026-10-12: Go live

### KMP迁移（alex需求）
- [里程碑][Go live] 2026-10-12: Go live

### contributor运营 (Alex)
- [里程碑][Go live] 2026-10-12: Go live

### isg
- [里程碑][Go live] 2027-01-15: Go live

### Governence (Cary)
- [里程碑][Go live] 2027-01-15: Go live

### ESS sunset (Alex,GL)
- [里程碑][Go live] 2027-01-15: Go live

### AI Editor (Jiayuan)
- [里程碑][Go live] 2027-03-30: Go live
```

- [ ] **Step 3: Convert Ontology section**

```markdown
## Ontology

### Top 5 intent MVP with benchmark (Alex)
- [里程碑][Go live] 2026-06-30: Go live

### PC First Version Ontology, Ontology platform (Alex,Jiayuan)
- [里程碑][Go live] 2026-10-12: Go live
```

- [ ] **Step 4: Convert Knowledge Agent section**

Group existing multi-milestone items under H3 projects. Standalone items become single-milestone projects:

```markdown
## Knowledge Agent

### lite支持superagent (GL)
- [里程碑][Go live] 2026-06-30: Go live

### hotips;PD (Jinrui)
- [里程碑][Go live] 2026-06-30: Go live

### LENA;How to UKM消费 (Huanan)
- [里程碑][Go live] 2026-06-30: Go live

### HCS Update by Q (Summer)
- [里程碑][Go live] 2026-06-30: Go live

### Knowledge Intent Taxonomy Build up (Guanglun & Haodong)
- [里程碑][Go live] 2026-06-30: Go live

### Ontology based KA
- [里程碑][Go live] 2026-10-12: Go live

### Super Agent (GL)
- [里程碑][Ontology MVP 5 Intent] 2026-06-15: MVP
- [里程碑][Ontology离线验证方案] 2026-06-15: Ontology离线验证
- [里程碑][SIT] TBD: SIT
- [里程碑][UAT] 2026-09-16: UAT
- [里程碑][Go live] 2026-10-12: Go live

### PD Guide (Summer)
- [里程碑][Ontology MVP 5 Intent] 2026-06-15: MVP
- [里程碑][Ontology离线验证方案] 2026-06-15: Ontology离线验证
- [里程碑][SIT] TBD: SIT
- [里程碑][UAT] 2026-09-16: UAT
- [里程碑][Go live] 2026-10-12: Go live

### Resolve App (Boyuan)
- [里程碑][Ontology MVP 5 Intent] 2026-06-15: MVP
- [里程碑][Ontology离线验证方案] 2026-06-15: Ontology离线验证
- [里程碑][SIT] TBD: SIT
- [里程碑][UAT] 2026-09-16: UAT
- [里程碑][Go live] 2026-10-12: Go live

### LUPE (Guanming/Linna)
- [里程碑][Ontology MVP 5 Intent] 2026-08-14: MVP
- [里程碑][SIT] 2027-01-15: SIT
- [里程碑][UAT] 2027-01-15: UAT
- [里程碑][Go live] 2027-01-15: Go live

### MBG Repair Bot (Zhuyi)
- [里程碑][Ontology MVP 5 Intent] 2026-08-14: MVP
- [里程碑][SIT] 2027-01-15: SIT
- [里程碑][UAT] 2027-01-15: UAT
- [里程碑][Go live] 2027-01-15: Go live
```

- [ ] **Step 5: Convert E2E Knowledge Eval section**

```markdown
## E2E Knowledge Eval

### KMAE Dashboard (Team)
- [里程碑][Go live] 2026-06-30: Go live

### 1st bad case verify (Guanming+linna)
- [里程碑][Go live] 2026-06-30: Go live

### KMAE Datalake (Mingliang)
- [里程碑][Go live] 2026-06-30: Go live
```

- [ ] **Step 6: Verify file**

Read the converted file and confirm:
- Every milestone is under an H3 project
- H3 format: `### Project Name (Owner)`
- Milestone format unchanged: `- [里程碑][Type] date: name`
- No standalone milestones outside H3

- [ ] **Step 7: Commit**

```bash
git add "key milestone.md"
git commit -m "refactor: convert milestones to project-based H3 structure"
```

---

### Task 2: Update `markdown-update` Skill

**Files:**
- Modify: `.claude/skills/markdown-update/SKILL.md`

- [ ] **Step 1: Update format specification section**

Replace the format specification section in the skill file. The new format adds H3 project level:

```markdown
## 格式规范

### 分类结构

文件使用 H2 标题作为分类，H3 标题作为项目：

```markdown
# Key Milestones

## SSOT

### Project Name (Owner)
- [里程碑][Go live] 2026-06-30: Go live

### Another Project (Owner2)
- [里程碑][Go live] 2026-07-30: Task name
- [里程碑][SIT] 2026-09-01: SIT
```

当前分类：`SSOT`、`Ontology`、`Knowledge Agent`、`E2E Knowledge Eval`

### 项目格式

H3 项目标题格式：
```
### 项目名称 (负责人)
```

- `###` — 三级标题，表示项目
- `(负责人)` — 括号包裹，可选

### 里程碑格式

每条里程碑必须严格遵循以下格式：

```
- [里程碑][Type] YYYY-MM-DD: Task name (Owner)
```

里程碑必须在某个 H3 项目下，不能独立存在于分类中。
```

- [ ] **Step 2: Update operation types**

Replace the operation types section with project-aware operations:

```markdown
## 操作类型

### 1. 新增项目

用户说"加一个项目"时：

1. 确认以下信息：
   - 项目名称
   - 负责人（可选）
   - 所属分类（默认最后）
   - 第一个里程碑（可选，可后续添加）
2. 插入 H3 标题到正确位置

**示例：**
- 用户：在 SSOT 下加个项目，AI Editor，Jiayuan负责
- 输出：
  ```
  ### AI Editor (Jiayuan)
  - [里程碑][Go live] YYYY-MM-DD: Go live
  ```

### 2. 新增里程碑

用户说"加一个里程碑"时：

1. 确认目标项目（如果用户未指定，问用户加到哪个项目）
2. 确认里程碑信息（类型、日期、名称）
3. 插入到项目 H3 下，按日期排序

**示例：**
- 用户：给 Super Agent 加个 UAT milestone，9月16号
- 匹配项目：`### Super Agent (GL)`
- 插入：`- [里程碑][UAT] 2026-09-16: UAT`

### 3. 修改里程碑

用户说"修改 XX"时：

1. 模糊匹配找到目标里程碑（支持按任务名、负责人、日期搜索）
2. 确认要修改的字段
3. 原地修改，保持格式不变

### 4. 删除里程碑

用户说"删除 XX"时：

1. 模糊匹配找到目标里程碑
2. 确认删除（显示将要删除的完整行）
3. 删除该行

### 5. 删除项目

用户说"删除 XX 项目"时：

1. 找到目标 H3
2. 确认删除（显示项目名和所有里程碑）
3. 删除 H3 及其所有里程碑

### 6. 移动里程碑

用户说"把这个移到 XX"时：

1. 找到源里程碑
2. 确认目标项目
3. 从原项目删除，插入到目标项目的正确位置（按日期排序）
```

- [ ] **Step 3: Update execution steps**

Replace the execution steps section:

```markdown
## 执行步骤

1. **读取文件** — 读取 `key milestone.md` 的完整内容
2. **理解意图** — 分析用户输入，确定操作类型
3. **定位目标** — 找到目标项目（H3）和/或里程碑
4. **确认操作** — 向用户展示将要执行的变更，等待确认
5. **执行变更** — 使用 Edit 工具精确修改文件
6. **验证结果** — 读取修改后的文件，确认格式正确
```

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/markdown-update/SKILL.md
git commit -m "feat: update markdown-update skill with project-level structure"
```

---

### Task 3: Update `html-update` Skill

**Files:**
- Modify: `.claude/skills/html-update/SKILL.md`

- [ ] **Step 1: Update data source format specification**

Replace the markdown format section in the skill:

```markdown
## 数据源

读取 `key milestone.md`（注意文件名有空格）作为数据源。

### Markdown 格式

```markdown
## [Category 名称]

### [Project 名称] (负责人)
- [里程碑][Go live] 日期: Task name
- [里程碑][SIT] 日期: Task name

### [Project 2 名称] (负责人)
- [里程碑][Go live] 日期: Task name
```

### 解析规则

1. H2 (`##`) → Category
2. H3 (`###`) → Project（包含项目名和负责人）
3. `- [里程碑]...` → Project 下的 Milestone
4. 每个 Project 渲染为一行，包含多个 milestone marker
```

- [ ] **Step 2: Update HTML output spec for multi-marker rows**

Add/replace the milestone marker and project row sections:

```markdown
## HTML 输出规范

### 布局
- Grid: `grid-template-columns: 240px 1fr 60px`
- 按 category 分组，每组有彩色标题栏
- 横向时间轴：2026-05 至 2027-03（11个月）
- 今日红色垂直线贯穿整个甘特图

### 项目行（Project Row）

每个 H3 project 渲染为一个 `task-row`：
- `task-name` 显示项目名称和负责人
- `task-timeline` 包含该 project 的所有 milestone markers
- `data-assignee` 属性存储项目负责人

```html
<div class="task-row" data-assignee="GL">
    <div class="task-name">Super Agent</div>
    <div class="task-timeline">
        <!-- 多个 milestone marker -->
    </div>
    <div class="task-actions">
        <button class="btn-add" onclick="addTask(this)">+</button>
    </div>
</div>
```

### 里程碑标记（多 marker）

同一行内多个 marker 各自按日期定位：

```html
<div class="milestone-marker" style="left: 5.45%;" data-date="2026-06-15" data-icon="🚀" data-type="Ontology MVP 5 Intent" data-title="MVP"></div>
<div class="milestone-label" style="left: calc(5.45% + 24px);">Ontology MVP 5 Intent<br>2026-06-15</div>

<div class="milestone-marker" style="left: 49.09%;" data-date="2026-10-12" data-icon="🚀" data-type="Go live" data-title="Go live"></div>
<div class="milestone-label" style="left: calc(49.09% + 24px);">Go live<br>2026-10-12</div>
```

### 行高自适应

多 milestone 项目的 `task-timeline` 使用 `min-height` 根据 milestone 数量自动调整：
- 1 milestone: 28px（保持现有）
- 2-3 milestones: 56px
- 4+ milestones: 84px

Milestone label 使用 `top` 偏移避免重叠，按顺序错开排列。

### 负责人
使用 `data-assignee` 属性，多个 owner 用 `&#10;` 分隔，悬停时显示。

### 今日标记线
动态计算位置：`(todayOffset / totalMonths) * monthsAreaWidth`

### 图例
仅显示当前数据中存在的里程碑类型图标。

### 交互
- 每行末尾 "+" 按钮
- 折叠/展开 category
- 悬停显示负责人和里程碑详情
```

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/html-update/SKILL.md
git commit -m "feat: update html-update skill with project-based multi-marker rendering"
```

---

### Task 4: Regenerate `milestone.html`

**Files:**
- Regenerate: `milestone.html`

- [ ] **Step 1: Read converted markdown**

Read `key milestone.md` to get the new project-based data.

- [ ] **Step 2: Read updated html-update skill**

Read `.claude/skills/html-update/SKILL.md` to confirm the rendering spec.

- [ ] **Step 3: Regenerate HTML**

Follow the html-update skill instructions to regenerate `milestone.html`:
- Parse H2 categories, H3 projects, and milestones
- Render one `task-row` per project
- Each project row's `task-timeline` contains all its milestone markers
- Calculate marker positions using existing percentage formula
- Handle label overlap for multi-milestone rows
- Keep all existing CSS/JS styles unchanged
- Update stats bar counts

- [ ] **Step 4: Open and verify**

Open `milestone.html` in browser and verify:
- All projects render as single rows
- Multi-milestone projects show multiple markers on the same timeline
- Markers are correctly positioned by date
- Labels don't overlap (or are offset correctly)
- Category collapse/expand works
- Today line is correct
- Hover shows assignee and milestone details

- [ ] **Step 5: Commit**

```bash
git add milestone.html
git commit -m "feat: regenerate gantt chart with project-based multi-marker layout"
```
