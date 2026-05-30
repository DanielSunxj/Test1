---
name: markdown-check
description: >
  检查 key milestone.md 中各项目是否缺少关键里程碑类型，逐项目 check 并更新。
  当用户提到以下场景时触发此 skill：
  - "检查一下 milestone 有没有漏的"
  - "看看哪些项目缺了关键时间点"
  - "帮我 check 一下里程碑完整性"
  - "哪些项目还没定 SIT/UAT 时间"
  - "milestone 有没有 TBD 的"
  - "帮我 review 一下里程碑"
  即使用户没有明确说"检查"，只要意图是审查里程碑完整性、查找缺失项或 TBD，都应触发此 skill。
---

# Markdown Check — 里程碑完整性检查

检查 `key milestone.md` 中各项目的里程碑类型是否完整，逐项目 check 并更新。

## 设计目标

- **逐项目 check**：每个项目独立处理
- **单次交互**：一个项目一次完成所有操作
- **输入即更新**：有输入就更新，没输入就跳过
- **TBD 优先**：有 TBD 的项目先处理

## 规范：标准里程碑类型

所有项目应参考以下 7 种里程碑类型（按流程顺序）：

| 序号 | 类型 | 图标 | 说明 |
|------|------|------|------|
| 1 | Req. lock | 🔑 | 需求锁定 |
| 2 | Req. Spec Sign off | ✍️ | 需求规格签署 |
| 3 | MVP Design | 🎯 | MVP 设计完成 |
| 4 | MVP Finish | 🏆 | MVP 开发完成 |
| 5 | SIT | 🧪 | 系统集成测试 |
| 6 | UAT | ✅ | 用户验收测试 |
| 7 | Go live | 🚀 | 上线 |

**并非每个项目都必须包含全部 7 种类型。** 简单项目可能只需要 Go live，复杂项目则需要完整的流程。检查的目的是帮助用户发现可能遗漏的关键时间点，由用户决定哪些需要补充。

## 目标文件

`key milestone.md` — 项目唯一的里程碑数据源（SSOT）。

## Visual Companion 集成

使用 brainstorming visual companion 的浏览器界面进行里程碑输入，解决 `AskUserQuestion` 多选+输入框的 UX 限制。

### 核心思路

AI 不生成 HTML，只调用 `render-milestone.sh` 传入 JSON 数据，由固定模板渲染表单。节省 token。

### 服务器生命周期

- **Step 3 开始前**：启动 visual companion server（`--project-dir` 指向项目根目录）
- **逐项目循环**：每个项目调用 render 脚本写 HTML，用户在浏览器交互后，下一 turn 读取 `state_dir/events`
- **Step 4 结束后**：停止 server

### JSON 数据格式

调用 `render-milestone.sh` 时传入的 JSON：

```json
{
  "project": "Ontology based KA Support Super Agent (GL)",
  "existing": [
    {"type":"MVP Design","date":"2026-06-15","icon":"🎯"},
    {"type":"UAT","date":"2026-09-16","icon":"✅"},
    {"type":"Go live","date":"2026-10-12","icon":"🚀"}
  ],
  "milestones": [
    {"type":"MVP Finish","icon":"🏆","source":"TBD"},
    {"type":"SIT","icon":"🧪","source":"TBD"},
    {"type":"Req. lock","icon":"🔑","source":"missing"},
    {"type":"Req. Spec Sign off","icon":"✍️","source":"missing"}
  ]
}
```

### 事件格式

用户提交表单后，`state_dir/events` 包含：

```json
{"type":"milestone_submit","project":"项目名称","selections":[{"type":"MVP Finish","date":"2026-08-01"},{"type":"SIT","date":"2026-08-15"}]}
```


## 检查维度

### 1. 里程碑类型完整性

对每个项目，检查其拥有的里程碑类型 vs 完整的 7 种类型，列出缺失项。

### 2. TBD 日期

检查是否有里程碑的日期为 `TBD`（未确定），这些是需要确认的时间点。

## 执行步骤

### Step 1: 读取并解析

读取 `key milestone.md`，解析所有项目：

对每个项目（H3 标题），提取：
- 项目名称和负责人
- 已有的里程碑类型列表
- 已有的里程碑日期
- TBD 标记的里程碑
- 缺失的里程碑类型（与 7 种标准类型对比）

### Step 2: 排序

按优先级排序项目：
1. 有 TBD 日期的项目（更紧急）
2. 仅有缺失类型的项目
3. 无缺失、无 TBD 的项目（跳过，不询问）

### Step 3: 逐项目 check

启动 visual companion server（后台运行），然后对每个需要处理的项目执行：

```bash
# 启动 server（在 Step 3 开始前执行一次）
SKILL_DIR="<skill-base-dir>/.claude/skills/markdown-check"
$SKILL_DIR/scripts/start-server.sh --project-dir /path/to/project
# 记录返回的 screen_dir 和 state_dir
```

#### 3.1 展示项目信息

输出格式：
```
📋 项目 check (X/Y): 项目名称 (负责人)

已有里程碑：
  类型1: 日期1
  类型2: 日期2

需要补充：
  - 类型A (缺失/TBD)
  - 类型B (缺失/TBD)
```

#### 3.2 渲染表单（Visual Companion）

调用 render 脚本生成 HTML 表单：

```bash
.claude/skills/markdown-check/scripts/render-milestone.sh "$SCREEN_DIR" '<JSON数据>'
```

JSON 数据格式见上方 "JSON 数据格式" 章节。AI 只需组装 JSON，不写 HTML。

输出格式（告知用户）：
```
📋 项目 check (X/Y): 项目名称 (负责人)
请在浏览器中填写里程碑日期，完成后点击提交
→ [URL]
```

#### 3.3 读取事件并处理（下一 turn）

用户在浏览器提交后，读取 `$STATE_DIR/events`：

```bash
cat "$STATE_DIR/events"
```

解析 `milestone_submit` 事件，对每个 selection：

```python
for each selection in event.selections:
  if valid_date_format(selection.date):
    call markdown_update(project, selection.type, selection.date)
    display_success("已更新: [里程碑][{type}] {date}")
  else:
    display_error("日期格式错误: {date}，已跳过")
```

如果 events 为空或无 milestone_submit 事件，跳过该项目。

#### 3.4 继续下一个项目

处理完当前项目后，继续下一个，直到所有项目处理完毕。

### Step 4: 最终检查

全部项目处理完后，重新读取 `key milestone.md`，检查并展示最终状态：

```
全部完成！

最终检查结果：
- 共 X 个项目
- Y 个项目有 TBD 日期
- Z 个项目缺失关键里程碑类型
- 所有项目里程碑完整 ✓（如果 Y=0 且 Z=0）
```

## 输出示例

```
📋 里程碑完整性检查

共 23 个项目
- 3 个项目有 TBD 日期（优先处理）
- 20 个项目仅有缺失类型
- 0 个项目完整

开始逐项目 check...
启动 visual companion server...

📋 项目 check (1/23): Ontology based KA Support Super Agent (GL)
请在浏览器中填写里程碑日期，完成后点击提交
→ http://localhost:52341

（用户在浏览器中勾选 MVP Finish、SIT，输入日期，点击提交）

→ 已更新: [里程碑][MVP Finish] 2026-08-01
→ 已更新: [里程碑][SIT] 2026-08-15

继续下一个项目...

📋 项目 check (2/23): Ontology based KA Support PD Guide (Summer)
...

全部完成！

最终检查结果：
- 共 23 个项目
- 0 个项目有 TBD 日期
- 0 个项目缺失关键里程碑类型
- 所有项目里程碑完整 ✓
```

## 注意事项

- **不强制补全**：检查的目的是发现可能的遗漏，不是要求所有项目都有 7 种类型。简单项目（如只做运维、迁移）可能只需要 Go live
- **尊重用户判断**：用户可能知道某些类型对特定项目不适用，不要反复追问
- **与 markdown-update 协作**：如果用户确认要补充，使用 markdown-update skill 的格式规范来添加
- **TBD 优先级高于缺失类型**：已有 TBD 的里程碑比完全缺失的类型更紧急，应优先排序
- **输入即更新**：用户勾选并输入日期才更新，没勾选或没输入日期就跳过
- **日期格式验证**：支持 YYYY-MM-DD 格式，验证日期合理性（2026-2027）
- **保持 TodoWrite 实时更新**
