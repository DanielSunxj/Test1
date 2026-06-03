---
name: milestone-update
description: >
  更新 key milestone.md 中的里程碑条目。支持新增、修改、删除、移动操作，以及变更日志自动记录。
  当用户提到以下场景时触发此 skill：
  - "加一个里程碑"、"添加一个 milestone"、"新增一个任务"
  - "修改里程碑"、"改一下日期"、"更新任务名称"
  - "删除里程碑"、"去掉 XX"
  - "移动条目"、"把这个移到 XX 分类下"
  - "帮我在 milestone 里加一条"、"更新一下 key milestone"
  - "更新项目状态"、"更新 status"、"this week update"
  - "delay"、"延期"、"推迟"、"延后"、"改期"、"delay 到"
  即使用户没有明确说"更新 markdown"，只要意图是修改 key milestone.md 的内容，都应触发此 skill。
---

# Markdown Update — key milestone.md 条目管理

根据用户输入，对 `key milestone.md` 进行增删改查操作，保持格式一致性。

## 目标文件

`key milestone.md` — 项目唯一的里程碑数据源（SSOT）。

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

当前分类：`SSOT`、`Ontology`、`Knowledge Agent`、`E2E Knowledge Eval`

### 项目格式

H3 项目标题格式：
```
### 项目名称 (负责人)
```

- `###` — 三级标题，表示项目
- `(负责人)` — 括号包裹，可选

### 里程碑格式

每条里程碑必须严格遵循以下格式（在 `#### Milestones` 下）：

```
- [Type] YYYY-MM-DD: Task name
```

Type 可选值：Go live, MVP Design, MVP Finish, Req. lock, Req. Spec Sign off, SIT, UAT, POC

里程碑必须在某个 H3 项目的 `#### Milestones` 下，不能独立存在于分类中。

### Status 字段格式

在 `#### Status` 下，每条状态字段格式为：

```
- key: value
```

可编辑的字段：status, summary, this_week, next_week, current_phase, next_milestone, top_risk, dependency, support_needed, confidence, weekly_review

### Tracking 字段格式

在 `#### Tracking` 下，每条里程碑追踪格式为：

```
#### Tracking
- [Type] status: pending | original: YYYY-MM-DD | current: YYYY-MM-DD | actual: -
- [Type] status: delayed | original: YYYY-MM-DD | current: YYYY-MM-DD | actual: -
  - delay#N: record_date | old_date → new_date | reason
```

- `status`: `pending`（未到截止日）/ `on_time`（按时完成）/ `delayed`（已延期）
- `original`: 最初计划日期
- `current`: 当前预计日期
- `actual`: 实际完成日期，`-` 表示未完成
- delay 子条目仅在 delay 时存在，记录每次日期变动的详细信息
- 里程碑类型（`[Type]`）用于匹配 `#### Milestones` 中的条目；同类型里程碑按出现顺序匹配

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
4. 如果项目已有 `#### Completion` 区域，询问用户是否同步创建 `not_started` Completion 条目
   - 默认创建，用户可选择跳过

**示例：**
- 用户：给 Super Agent 加个 UAT milestone，9月16号
- 匹配项目：`### Super Agent (GL)`
- 插入：`- [里程碑][UAT] 2026-09-16: UAT`

### 3. 修改里程碑

用户说"修改 XX"时：

1. 模糊匹配找到目标里程碑（支持按任务名、负责人、日期搜索）
2. 确认要修改的字段
3. **如果是修改日期，先记录旧日期**，再原地修改为新日期
4. **日期变更后自动检测 delay**：
   - 新日期 > 旧日期（延期）：
     a. 检查项目下是否存在 `#### Tracking` 区域，不存在则在 `#### Status` 之后创建
     b. 按里程碑类型 + 出现顺序匹配 tracking 条目
     c. 已有条目：更新 `current` 为新日期，追加 `delay#N` 子条目
     d. 无条目：新建 tracking 条目（status: delayed, original=旧日期, current=新日期, actual=-），追加 `delay#1` 子条目
     e. 用 AskUserQuestion 询问用户是否现在补充 delay 原因（可跳过）
   - 新日期 ≤ 旧日期（提前或不变）：
     a. 如果有 tracking 条目，同步更新 `current` 字段
     b. 不触发 delay 记录
5. **日期变更后检查 Completion**：
   - 如果 Completion 条目存在且 status: not_started，且新日期 < today → 提示用户是否标记 overdue
   - 如果 Completion 条目存在且 status: completed，且新日期改变 → 提示 on_time 可能需要重新计算

### 4. 删除里程碑

用户说"删除 XX"时：

1. 模糊匹配找到目标里程碑
2. 确认删除（显示将要删除的完整行，如存在对应的 tracking 条目也一并展示）
3. 删除该里程碑行
4. 如果存在对应的 tracking 条目，同步删除（含 delay 子条目）；如果删除后 Tracking 区域为空，可选择是否移除整个 `#### Tracking` 区域；如果存在对应的 Completion 条目，同步删除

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

### 7. 更新 Status 字段

用户说"更新项目状态"、"this week update"时：

1. 找到目标项目的 `#### Status` 部分
2. 确认要修改的字段和新值
3. 原地修改 `- key: value` 行
4. 自动更新 `last_updated` 为今天日期

### 8. 追踪管理（Tracking）

当用户修改里程碑日期、记录实际完成时间、或补充 delay 原因时触发。

#### 新增操作

| 用户指令 | 行为 |
|---------|------|
| "record actual [type] [date]" | 设置 `actual` 字段，根据 actual vs original 自动判定 `on_time` 或 `delayed` |
| "explain delay [type] [delay#N] [原因]" | 更新对应 delay 子条目的原因字段 |
| "mark on_time [type] [日期]" | 手动标记按时完成，设置 actual=日期, status=on_time |

#### 注意事项

- 当删除里程碑时，同时删除对应的 tracking 条目
- 当新增里程碑时，可选择是否同时创建 pending 状态的 tracking 条目（默认不创建）
- Tracking 条目按里程碑类型匹配，同类型按出现顺序对应
- `#### Tracking` 区域是可选的，没有 tracking 数据的项目不影响正常使用

## 执行步骤

### Step 0: 创建 Todo List

收到用户请求后，立即用 TodoWrite 创建任务清单。第一个任务永远是"与用户澄清修改方式"。这让用户清楚地看到你打算做什么，也确保不会跳过澄清环节。

```
TodoWrite([
  { content: "与用户澄清修改方式", status: "in_progress", activeForm: "与用户澄清修改方式" },
  { content: "读取 key milestone.md", status: "pending", activeForm: "读取 key milestone.md" },
  { content: "执行修改操作", status: "pending", activeForm: "执行修改操作" },
  { content: "验证结果", status: "pending", activeForm: "验证结果" }
])
```

根据操作复杂度，可以增减任务项。比如批量导入表格数据时，可以拆分为"逐项确认"、"逐项执行"等子任务。

### Step 1: 与用户澄清修改方式

这是最关键的一步。在读取文件或做任何修改之前，先和用户确认以下信息：

**必须澄清的：**
- 操作类型（新增/修改/删除/移动/批量导入）
- 目标条目（如果是修改/删除/移动）
- 具体变更内容

**批量导入时特别需要澄清的：**
- 数据来源格式与 markdown 格式的映射关系
- 缺失字段的默认处理方式（跳过？用占位符？问用户？）
- 冲突处理（同名条目已存在时怎么办）
- 日期格式的解读（短格式 615 对应哪个年月）

**澄清方式：**
- 用 AskUserQuestion 逐个确认关键问题，不要一次性问太多
- 先确认大方向（操作类型），再确认细节（具体字段）
- 对于模糊信息，列出你的理解和备选方案让用户选择

### Step 2: 读取文件

- 读取 `key milestone.md` 的完整内容
- 分析当前结构，找到目标位置

### Step 3: 展示变更计划

向用户展示将要执行的变更，等待确认后再动手：
- 新增：展示将要添加的完整条目
- 修改：展示 diff（旧 → 新）
- 删除：展示将要删除的完整行
- 批量操作：用表格列出所有变更项

### Step 4: 执行变更

- 使用 Edit 工具精确修改文件
   - **如果本次修改涉及日期变更且新日期 > 旧日期**，紧跟着执行 tracking 更新：
     1. 读取目标项目区域的 `#### Tracking` 是否存在
     2. 不存在 → 在 `#### Status` 之后创建 `#### Tracking` 区域
     3. 按类型+位置匹配 tracking 条目
     4. 创建/更新 tracking 条目 + delay 子条目
     5. 用 AskUserQuestion 询问 delay 原因（提供"跳过"选项）
- 每次修改后更新 TodoWrite 状态

### Step 5: 验证结果

- 读取修改后的文件，确认格式正确
- 检查是否有遗漏或错误
- 更新 TodoWrite 为全部完成

### Step 6: Git commit and push

验证通过后，提交并推送变更：

```bash
git add "key milestone.md" && git commit -m "$(cat <<'EOF'
update key milestone: <简述本次操作>
EOF
)" && git push
```

- `<简述本次操作>` 替换为本次操作的实际描述，例如 "add SIT milestone for Super Agent"、"update UAT date for KMAE"、"remove deprecated project" 等
- 如果 push 失败（如网络问题），告知用户手动 `git push`

## 注意事项

- **澄清优先于执行**：永远不要在没有和用户确认的情况下直接修改文件。即使你觉得自己理解了用户的意图，也要先展示变更计划等用户确认
- 每次操作前必须先读取当前文件内容，不要基于缓存
- 修改时使用 Edit 工具的精确替换，不要重写整个文件
- 新增条目后，同一分类内的条目按日期升序排列
- 保持文件末尾有一个换行符
- 如果用户输入模糊（如同名多条），列出匹配项让用户选择
- 日期必须是合法日期，不合法时提示用户
- 保持 TodoWrite 实时更新，让用户随时了解进度
- **与 milestone-completion 协作**：新增/删除/修改 milestone 时，注意同步 Completion 区域。使用 milestone-completion skill 的格式规范
