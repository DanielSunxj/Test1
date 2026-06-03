# UKM Tracking — Project Cockpit

A lightweight project management cockpit for weekly review, cross-team coordination, and milestone tracking. Built as a set of Claude Code skills that maintain markdown data files and generate HTML visualizations.

## Architecture

```
project-cockpit.md          ← 项目状态数据（status, risk, dependency）
        ↓
  generate_cockpit.py       → project-cockpit.html   (管理卡片 + 紧凑时间线)

key milestone.md            ← 里程碑时间线数据 + Tracking + Completion
        ↓
  generate_html.py          → milestone.html          (独立甘特图 + 完成状态标记)
```

两个数据源通过**项目名称**关联（自动去除负责人后缀后匹配）。

## 数据文件

### `project-cockpit.md`

项目状态的唯一数据源。每个项目包含：

| 字段 | 说明 |
|------|------|
| owner | 负责人 |
| collaborating_teams | 协作团队 |
| status | Green / Yellow / Red |
| last_updated | 最后更新日期 |
| summary | 一句话状态判断 |
| this_week | 本周进展 |
| next_week | 下周重点 |
| current_phase | Planning / Build / Delivery |
| next_milestone | 下一个关键节点 |
| top_risk | 主要风险 |
| dependency | 外部依赖 |
| support_needed | 需要的支持 |
| confidence | High / Medium / Low |
| weekly_review | 是否需要周会讨论 |

### `key milestone.md`

里程碑时间线数据。格式：

```markdown
## Category

### Project Name (Owner)

#### Milestones
- [Type] YYYY-MM-DD: Title

#### Status
- status: Green
- ...

#### Tracking (可选)
- [Type] status: delayed | original: YYYY-MM-DD | current: YYYY-MM-DD | actual: -
  - delay#N: record_date | old_date → new_date | reason

#### Completion (可选)
- [Type] status: completed | date: YYYY-MM-DD | on_time: true | late_days: -
```

`#### Tracking` 区域可选，用于追踪里程碑的 on-time/delay 状态。支持记录原始计划日期、当前预计日期、实际完成日期，以及每次 delay 的变更历史。

`#### Completion` 区域可选，用于追踪里程碑的完成状态（`not_started` / `completed` / `overdue`），与 Tracking 独立维护。

## Skills

### 项目驾驶舱（Project Cockpit）

| Skill | 触发词 | 功能 |
|-------|--------|------|
| `project-intake` | "新建项目"、"add a new project" | 在 project-cockpit.md 中创建新项目条目 |
| `project-status-update` | "更新项目状态"、"update project status" | 更新状态、摘要、本周/下周进展 |
| `weekly-summary` | "weekly summary"、"周会准备" | 生成 project-cockpit.html 管理视图 |

### 里程碑管理（Milestone）

| Skill | 触发词 | 功能 |
|-------|--------|------|
| `milestone-update` | "加一个里程碑"、"修改 milestone"、"record actual" | 在 key milestone.md 中增删改查里程碑，自动追踪 delay/on-time |
| `milestone-completion` | "mark done"、"scan"、"completion report" | 管理里程碑完成状态，扫描逾期，生成完成度报告 |
| `milestone-check` | "检查 milestone 完整性"、"哪些项目缺了关键时间点" | 批量检查里程碑类型是否完整，TBD 日期提醒 |
| `timeline-render` | "update Gantt chart"、"刷新时间线" | 生成 milestone.html 甘特图 |

## 典型工作流

### 周会前准备

```
1. 更新项目状态
   → /project-status-update
   → 更新各项目的 status / summary / this_week / next_week

2. 检查里程碑完整性
   → /milestone-check
   → 批量检查哪些项目缺少关键节点或有 TBD 日期

3. 生成周会视图
   → /weekly-summary
   → 生成 project-cockpit.html，按 Red > Yellow > Green 排序
```

### 日常维护

```
新增项目 → /project-intake
修改里程碑 → /milestone-update
刷新甘特图 → /timeline-render
```

### 完成状态追踪

```
1. 扫描逾期
   → /milestone-completion scan
   → 自动检测所有到期未完成的 milestone

2. 标记完成
   → /milestone-completion mark done "Req. lock" 2026-06-14
   → 自动判定 on_time / late

3. 查看报告
   → /milestone-completion report
   → 输出各项目完成度和逾期列表
```

## 页面说明

### `project-cockpit.html`（主页面）

周会用的主视图，包含：

1. **顶部汇总栏** — Green/Yellow/Red 项目数量 + 周会讨论数 + 全局里程碑完成度
2. **项目管理卡片** — 每个项目的完整状态摘要
3. **紧凑时间线** — 辅助查看里程碑节奏
4. **完成度条** — 每个分类底部的 milestone 完成进度

项目按管理优先级排序：Red 优先，其次是 Yellow，最后是 Green。

### `milestone.html`（辅助页面）

独立的里程碑甘特图，按分类展示所有项目的时间线。已完成的 milestone 显示绿色/橙色 ✓ badge，逾期的显示红色虚线标记。

## 本地运行

```bash
# 生成管理视图
python .claude/skills/weekly-summary/scripts/generate_cockpit.py "key milestone.md" project-cockpit.html

# 生成甘特图
python .claude/skills/timeline-render/scripts/generate_html.py "key milestone.md" milestone.html
```

## 测试

```bash
pytest tests/ -v
```
