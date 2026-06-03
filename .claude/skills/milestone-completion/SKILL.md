---
name: milestone-completion
description: >
  管理 key milestone.md 中里程碑的完成状态。支持标记完成/未完成、扫描逾期、查看完成报告。
  当用户提到以下场景时触发此 skill：
  - "mark done"、"标记完成"、"完成了"、"搞定了"
  - "mark undone"、"取消完成"、"还没完成"、"没做完"
  - "scan"、"扫描逾期"、"检查完成状态"、"看看哪些过期了"
  - "list overdue"、"逾期列表"、"哪些没完成"、"过期任务"
  - "list completed"、"已完成列表"、"做完了哪些"
  - "completion report"、"完成度报告"、"完成率"
  - "这个 milestone 完成了吗"、"XX 项目进度怎么样"
---

# Milestone Completion — 完成状态管理

管理 `key milestone.md` 中各里程碑的完成状态（`#### Completion` 区域），支持标记完成/未完成、自动扫描逾期、生成完成度报告。

## 目标文件

`key milestone.md` — 项目唯一的里程碑数据源（SSOT）。

## 数据格式

`#### Completion` 区域位于每个项目的 `#### Status`（或 `#### Tracking`）之后：

```markdown
#### Completion
- [Req. lock] status: completed | date: 2026-06-14 | on_time: true | late_days: -
- [Req. Spec Sign off] status: overdue | date: - | on_time: - | late_days: -
- [Go live] status: not_started | date: - | on_time: - | late_days: -
```

### 字段说明

| 字段 | 含义 | 取值 |
|------|------|------|
| `status` | 完成状态 | `not_started` / `completed` / `overdue` |
| `date` | 实际完成日期 | YYYY-MM-DD，未完成时为 `-` |
| `on_time` | 是否按时完成 | `true` / `false` / `-`（未完成） |
| `late_days` | 延迟天数 | 数字或 `-` |

### 与 Milestones 的匹配

- Completion 条目按里程碑类型（`[Type]`）匹配 `#### Milestones` 中的条目
- 同类型里程碑按出现顺序一一对应（与 Tracking 匹配规则相同）

## 操作类型

### 1. mark done — 标记完成

用户说 "mark done Req. lock 6月14号" 时：

1. 模糊匹配目标 milestone（按类型、项目名搜索）
2. 如果不确定目标项目，用 AskUserQuestion 让用户选择
3. 比较 actual date vs milestone date → 自动计算 `on_time` 和 `late_days`
4. 如果 `on_time: false`，检查 Tracking 区域是否有 delay 记录
   - 无 delay 记录 → 用 AskUserQuestion 询问是否需要补录 delay 历史（可跳过）
5. 创建或更新 Completion 条目
6. 展示变更 → 用户确认 → 执行 → git commit

**on_time 判定规则：**
- actual date ≤ milestone date → `on_time: true`，`late_days: -`
- actual date > milestone date → `on_time: false`，`late_days: (actual - milestone) 天数`

### 2. mark undone — 取消完成

用户说 "mark undone Req. lock" 时：

1. 模糊匹配 Completion 条目
2. 将 status 重置为 `not_started`，date/on_time/late_days 重置为 `-`
3. 展示变更 → 用户确认 → 执行 → git commit

### 3. scan — 扫描逾期

用户说 "scan" 时：

1. 解析所有项目的所有 milestone
2. 逐条检查：
   - 无 Completion 条目 + date < today → 创建 `status: overdue`
   - 无 Completion 条目 + date >= today → 创建 `status: not_started`
   - 已有条目 + status: not_started + date < today → 更新为 `overdue`
   - 已有条目 + status: completed → 跳过
3. 输出摘要：
   ```
   📋 Completion 扫描完成
   - 共扫描 X 个项目，Y 个 milestone
   - N 个 completed
   - M 个 overdue（其中 K 个新发现）
   - L 个 not_started
   ```
4. 展示所有变更的计划 → 用户确认 → 执行 → git commit

### 4. list overdue / list completed

用户说 "list overdue" 或 "list completed" 时：

1. 读取 `key milestone.md`
2. 解析 `#### Completion` 区域
3. 按项目分组列出匹配的条目
4. 输出表格，无需修改文件

**overdue 输出示例：**
```
⚠ Overdue Milestones (逾期未完成)

| Project | Milestone | Due Date | Days Overdue |
|---------|-----------|----------|-------------|
| KMP Migration | Req. Spec Sign off | 2026-06-30 | 5 |
| Super Agent | MVP Finish | TBD | — |
```

### 5. report — 完成度报告

用户说 "report" 或 "完成度报告" 时：

1. 读取所有项目，计算每个项目的 completion_stats
2. 按完成率从低到高排序
3. 输出表格，无需修改文件

```
📊 Milestone Completion Report

| Project | Total | Done | Overdue | Not Started | Rate |
|---------|-------|------|---------|-------------|------|
| KMP Migration | 3 | 1 | 1 | 1 | 33% |
| Super Agent | 5 | 2 | 0 | 3 | 40% |
...

Global: 15/68 completed (22%), 5 overdue
```

## 执行步骤

### Step 0: 创建 Todo List

使用 TodoWrite 创建任务清单，第一个任务永远是"与用户澄清操作"。

### Step 1: 读取并解析

读取 `key milestone.md`，解析目标项目和 milestone。

### Step 2: 展示变更计划

向用户展示将要执行的变更，等待确认。

### Step 3: 执行

使用 Edit 工具精确修改 `#### Completion` 区域：
- 如果项目没有 `#### Completion` 区域，在 `#### Status`（或 `#### Tracking`）之后创建
- 新增/修改/删除对应的 Completion 条目

### Step 4: 验证

读取修改后的内容，确认格式正确。

### Step 5: Git commit and push

```bash
git add "key milestone.md" && git commit -m "$(cat <<'EOF'
update milestone completion: <简述操作>
EOF
)" && git push
```

## 注意事项

- Completion 区域与 Tracking 区域独立维护，互不依赖
- mark done 时自动判断 on_time，无需用户手动指定
- scan 只创建/更新 Completion 条目，不修改 Milestones 日期
- 只读操作（list/report）不修改文件，不需要 commit
- 与 milestone-update 协作：新增/删除 milestone 时，同步管理 Completion 条目
