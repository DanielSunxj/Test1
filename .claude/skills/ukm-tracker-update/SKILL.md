---
name: ukm-tracker-update
description: |
  将 milestone.md 转换为交互式 HTML 甘特图。当用户提到 milestone、甘特图、项目时间线、UKM tracker、进度跟踪时使用此 skill。

  触发场景：
  - 用户说"更新甘特图"、"生成 milestone 图"、"把 milestone 转成 HTML"
  - 用户修改了 milestone.md 后想要可视化展示
  - 用户询问项目时间线或进度
  - 用户想要查看或编辑项目里程碑
---

# UKM Tracker Update

将 `milestone.md` 转换为交互式 HTML 甘特图。

## Milestone.md 格式规范

### 结构

```markdown
# Key Milestones

## [Category 名称]

- [里程碑] 日期: 任务名称 (负责人)
- [时间段] 开始日期-结束日期: 任务名称 (负责人) [状态]
- [里程碑] 日期: 父任务名称
    - 子任务1 (负责人)
    - 子任务2 (负责人)
```

### 日期格式

使用标准日期格式 `YYYY-MM-DD`：
- `2026-06-30` = 2026年6月30日
- `2026-07-30` = 2026年7月30日
- `2026-10-12` = 2026年10月12日
- `2027-01-15` = 2027年1月15日
- `2027-03-30` = 2027年3月30日

### 类型标记

- `[里程碑]` - 时间点，用菱形 ◆ 显示
- `[时间段]` - 时间段，用方块条显示

### 状态标记（可选）

- `[延迟]` - 延期
- `[完成]` - 已完成
- `[进行中]` - 正在进行
- 无标记 = 正常进行

### 类型标记（可选）

在 `[里程碑]` 后添加类型标记：

- `[Go live]` - 上线发布 🚀
- `[Req. Signoff]` - 需求确认 📋
- `[Spec. Sign Off]` - 规格确认 ✅
- `[MVP Design]` - MVP 设计 🎨
- `[MVP Solution Finish]` - MVP 方案完成 ⚡
- `[SIT Start]` - 系统集成测试开始 🔧
- `[UAT Start]` - 用户验收测试开始 👥

### 示例

```markdown
## SSOT

- [里程碑][Go live] 2026-06-30: modularpd+支持消费 (Jinrui)
- [里程碑][MVP Solution Finish] 2026-07-30: MBG 90%完成 (Theo+Jiayuan)
- [里程碑][MVP Design] 2026-07-30: ukm chatbot (Jiayuan)
- [里程碑][SIT Start] 2026-10-12: 支持lupe+pc (Daniel)
- [里程碑][UAT Start] 2026-10-12: KMP迁移（alex需求）
- [里程碑][Go live] 2026-10-12: contributor运营 (Alex)
- [里程碑][Req. Signoff] 2027-01-15: isg
- [里程碑][Spec. Sign Off] 2027-01-15: Governence (Cary)
- [里程碑][Go live] 2027-01-15: ESS sunset (Alex,GL)
- [里程碑][Go live] 2027-03-30: AI Editor (Jiayuan)

## Knowledge Agent

- [里程碑][Go live] 2026-06-30: lite支持superagent (GL)
- [里程碑][SIT Start] 2026-10-12: Ontology based KA
- [里程碑][UAT Start] 2026-10-12: KAAS 支持 多种下游应用
    - Super Agent (GL)
    - PD Guide (Summer)
```

## 转换流程

1. 读取 `milestone.md`
2. 解析 category、任务、类型、日期、负责人、状态
3. 生成 HTML 甘特图

## HTML 输出要求

### 布局
- 按 category 分组，每组有彩色标题栏
- 每个任务单独一行
- 横向时间轴（YYYY-MM 格式，如 2025-06、2025-07）
- 今日红色垂直线贯穿整个甘特图（从顶部到底部）

### 视觉区分
- **里程碑**：菱形 ◆ 标记（旋转45度的方块），标签显示 MM-DD 格式（如 06-30、10-12）
- **时间段**：圆角方块条
- **状态颜色**：
  - 正常：绿色系
  - 延迟：红色/橙色
  - 完成：灰色/绿色
  - 进行中：蓝色
- **负责人**：悬停时显示，多个 owner 使用换行分隔显示为独立标签

### 交互功能
- 每行末尾有 "+" 按钮，可添加新的时间段或里程碑
- 点击已有条目可编辑名称、日期、负责人
- 支持拖拽调整时间段的开始/结束日期
- 鼠标悬停在行上显示负责人
- 红色垂直线标记今天日期，标签显示 "今天 YYYY-MM-DD"

### 图例
页面顶部显示图例，说明：
- ◆ = 里程碑
- ▬ = 时间段
- 颜色含义

### 时间轴
- 时间轴范围：2026-05 至 2027-03（11个月）
- 月份标签使用 YYYY-MM 格式（如 2026-05、2026-06）
- 今日标记线使用 `position: absolute` 贯穿整个甘特图
- 今日标签显示 "今天 YYYY-MM-DD" 格式

## 执行步骤

1. 检查当前目录是否有 `key milestone.md`（注意文件名有空格）
2. 读取并解析文件内容
3. 生成 `milestone.html`（单文件，包含所有 CSS/JS）
4. 告知用户文件位置

## 输出文件

生成单个 HTML 文件：`milestone.html`，包含：
- 内联 CSS 样式
- 内联 JavaScript 交互逻辑
- 无需外部依赖，可直接在浏览器打开

## HTML 实现要点

### Grid 布局
```css
grid-template-columns: 240px 1fr 60px;
```
- 第一列：任务名称（240px）
- 第二列：时间轴（1fr）
- 第三列：操作按钮（60px）

### 今日标记线
```html
<div class="gantt-wrapper" style="position: relative;">
    <div class="gantt-today-line" style="left: 264px; position: absolute; top: 0; bottom: 0;"></div>
    <div class="gantt-today-label" style="left: 264px;">今天 2026-05-29</div>
    <!-- 其他内容 -->
</div>
```
- 位置：`left: 264px`（240px 任务名列 + 24px 左侧 padding）
- 高度：`top: 0; bottom: 0` 贯穿整个甘特图
- z-index：15（高于 timeline-header 的 10）

### 负责人悬停显示
```html
<div class="task-row" data-assignee="Theo&#10;Jiayuan">
```
```css
.task-row[data-assignee]::after {
    content: attr(data-assignee);
    white-space: pre-line; /* 支持换行显示 */
    opacity: 0;
}
.task-row[data-assignee]:hover::after {
    opacity: 1;
}
```
- 多个 owner 使用 `&#10;`（换行符）分隔
- 悬停时显示为独立行
