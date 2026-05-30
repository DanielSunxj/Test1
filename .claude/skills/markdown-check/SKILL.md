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

对每个需要处理的项目执行：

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

#### 3.2 AskUserQuestion 交互

使用多选模式，每个选项包含输入框：

```json
{
  "question": "需要补充哪些里程碑？（勾选后在输入框中输入日期）",
  "multiSelect": true,
  "options": [
    {
      "label": "里程碑类型",
      "description": "类型说明 → 输入日期",
      "inputPlaceholder": "YYYY-MM-DD"
    }
  ]
}
```

选项包括：
- 缺失的里程碑类型
- TBD 标记的里程碑（标注"当前 TBD"）

#### 3.3 处理用户输入

```python
for each selected_milestone in user_selections:
  if user_input_date is not empty:
    # 验证日期格式
    if not valid_date_format(user_input_date):
      display_error("日期格式错误（应为 YYYY-MM-DD），已跳过该项")
      continue
    
    # 调用 markdown-update 更新
    call markdown_update(project, milestone_type, user_input_date)
    display_success("已更新: [里程碑][类型] 日期: 描述")
  else:
    # 不更新
    skip
```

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
- 6 个项目有 TBD 日期（优先处理）
- 17 个项目仅有缺失类型
- 0 个项目完整

开始逐项目 check...

📋 项目 check (1/23): Ontology based KA Support Super Agent (GL)

已有里程碑：
  MVP Design: 2026-06-15
  UAT: 2026-09-16
  Go live: 2026-10-12

需要补充：
  - Req. lock (缺失)
  - Req. Spec Sign off (缺失)
  - MVP Finish (TBD)
  - SIT (TBD)

→ 用户选择: MVP Finish, SIT
→ 用户输入: MVP Finish = 2026-08-01, SIT = 2026-08-15
→ 已更新: [里程碑][MVP Finish] 2026-08-01: Ontology离线验证
→ 已更新: [里程碑][SIT] 2026-08-15: SIT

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
