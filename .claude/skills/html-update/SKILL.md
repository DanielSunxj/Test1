---
name: html-update
description: |
  根据 key milestone.md 生成/更新 milestone.html 甘特图。仅更新 HTML 文件，不修改 markdown 源文件。

  触发场景：
  - 用户说"更新甘特图"、"更新 HTML"、"刷新 milestone 图"
  - 用户修改了 milestone.md 后想要同步 HTML
  - 用户要求重新生成甘特图
---

# HTML Update

根据 `key milestone.md` 生成/更新 `milestone.html` 甘特图。

**重要：此 skill 仅负责更新 HTML 文件，不修改 markdown 源文件。**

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

## 执行步骤

1. 读取 `key milestone.md`
2. 解析 category、任务、日期、负责人
3. 生成 `milestone.html`（单文件，包含所有 CSS/JS）
4. 告知用户文件位置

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
