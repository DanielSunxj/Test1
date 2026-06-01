---
name: milestone-check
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

- **批量 check**：所有项目一次加载，在浏览器中逐个填写
- **一次提交**：所有修改一次性提交，agent 一次处理全部更新
- **TBD 优先**：有 TBD 的项目排在前面
- **最少交互**：agent 只需 3 次交互（渲染 → 用户操作 → 读取+更新）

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
- **批量渲染**：一次调用 render 脚本，传入所有项目数据，用户在浏览器中逐个填写后统一提交
- **Step 4 结束后**：停止 server

### JSON 数据格式

调用 `render-milestone.sh` 时传入的 JSON（批量模式，数组格式）：

```json
[
  {
    "name": "Ontology based KA Support Super Agent (GL)",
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
]
```

渲染命令使用 `--batch` 标志：

```bash
$SKILL_DIR/scripts/render-milestone.sh "$SCREEN_DIR" --batch '<JSON数组数据>'
```

### 事件格式

用户提交表单后，`state_dir/events` 包含：

```json
{"type":"batch_submit","projects":[{"project":"Ontology based KA Support Super Agent (GL)","selections":[{"type":"MVP Finish","date":"2026-08-01"},{"type":"SIT","date":"2026-08-15"}]},{"project":"另一个项目","selections":[{"type":"UAT","date":"2026-10-01"}]}]}
```


## 检查维度

### 1. 里程碑类型完整性

对每个项目，检查其拥有的里程碑类型 vs 完整的 7 种类型，列出缺失项。

### 2. TBD 日期

检查是否有里程碑的日期为 `TBD`（未确定），这些是需要确认的时间点。

### 3. Status 字段完整性

检查每个项目的 `#### Status` 部分：
- 所有必填字段是否存在（status, summary, current_phase, confidence）
- summary 是否仍为 TBD
- last_updated 是否超过 7 天（标记为 stale）

## 执行步骤

### Step 1: 读取并解析

读取 `key milestone.md`，解析所有项目：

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

### Step 2: 排序

按优先级排序项目：
1. 有 TBD 日期的项目（更紧急）
2. 仅有缺失类型的项目
3. Status stale（last_updated > 7天）的项目
4. 无缺失、无 TBD、非 stale 的项目（跳过，不询问）

### Step 3: 批量 check

#### 3.1 启动 server

```bash
SKILL_DIR="<skill-base-dir>/.claude/skills/milestone-check"
$SKILL_DIR/scripts/start-server.sh --project-dir /path/to/project
# 记录返回的 screen_dir 和 state_dir
```

#### 3.2 渲染所有项目

将所有需要处理的项目组装成 JSON 数组，一次性调用渲染：

```bash
$SKILL_DIR/scripts/render-milestone.sh "$SCREEN_DIR" --batch '<JSON数组数据>'
```

JSON 数组格式见上方 "JSON 数据格式" 章节。每个元素包含 `name`、`existing`、`milestones` 字段。

输出格式（告知用户）：
```
📋 里程碑批量检查 (共 X 个项目)

请在浏览器中逐个填写各项目的里程碑日期，完成后点击提交
→ [URL]
```

#### 3.3 用户在浏览器中操作（0 agent turns）

用户在浏览器界面中逐个项目填写日期、勾选里程碑，最后统一点击提交。此过程无需 agent 交互。

#### 3.4 读取事件并批量更新

用户提交后，读取 `$STATE_DIR/events`：

```bash
cat "$STATE_DIR/events"
```

解析 `batch_submit` 事件，遍历所有 projects：

```python
for each project in event.projects:
  for each selection in project.selections:
    if valid_date_format(selection.date):
      call markdown_update(project.name, selection.type, selection.date)
      display_success("已更新: [里程碑][{project.name}][{type}] {date}")
    else:
      display_error("日期格式错误: {date}，已跳过")
```

如果 events 为空或无 batch_submit 事件，跳过本次更新。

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
📋 里程碑批量检查 (共 23 个项目，3 个有 TBD，20 个仅有缺失类型)

请在浏览器中逐个填写各项目的里程碑日期，完成后点击提交
→ http://localhost:52341

（用户在浏览器中逐个填写所有项目，统一提交）

读取事件，批量更新中...

→ 已更新: [里程碑][Ontology based KA Support Super Agent (GL)][MVP Finish] 2026-08-01
→ 已更新: [里程碑][Ontology based KA Support Super Agent (GL)][SIT] 2026-08-15
→ 已更新: [里程碑][Ontology based KA Support PD Guide (Summer)][UAT] 2026-10-01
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
- **与 milestone-update 协作**：如果用户确认要补充，使用 milestone-update skill 的格式规范来添加
- **Git commit and push**：所有更新完成后，在 Step 4 最终检查通过后，执行：

```bash
git add "key milestone.md" && git commit -m "$(cat <<'EOF'
update milestone completeness check results
EOF
)" && git push
```

如果 push 失败（如网络问题），告知用户手动 `git push`
- **TBD 优先级高于缺失类型**：已有 TBD 的里程碑比完全缺失的类型更紧急，应优先排序
- **输入即更新**：用户勾选并输入日期才更新，没勾选或没输入日期就跳过
- **日期格式验证**：支持 YYYY-MM-DD 格式，验证日期合理性（2026-2027）
- **保持 TodoWrite 实时更新**
