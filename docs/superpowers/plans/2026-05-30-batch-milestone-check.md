# Batch Milestone Check Wizard — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the per-project milestone check workflow with a single-page browser wizard that loads all projects at once, lets the user navigate with prev/next, and submits all changes in one event.

**Architecture:** A new `milestone-batch.html` template contains all projects as JSON data. JavaScript manages wizard navigation (prev/next/skip) and accumulates selections in memory. One "Submit All" sends a single `batch_submit` event. `render-milestone.sh` gains a `--batch` flag to select the batch template. SKILL.md is updated to describe the new 3-turn workflow.

**Tech Stack:** HTML/CSS/JavaScript (browser), Bash (render script), Markdown (SKILL.md)

---

## File Map

| File | Action | Purpose |
|------|--------|---------|
| `scripts/milestone-batch.html` | **Create** | Batch wizard template with all projects, prev/next navigation, Submit All |
| `scripts/render-milestone.sh` | **Modify** | Add `--batch` flag to use `milestone-batch.html` instead of `milestone-form.html` |
| `SKILL.md` | **Modify** | Replace per-project loop workflow with batch workflow |
| `scripts/milestone-form.html` | **Keep** | Retained for single-project use cases (backward compat) |

---

### Task 1: Create `milestone-batch.html` — the batch wizard template

**Files:**
- Create: `.claude/skills/markdown-check/scripts/milestone-batch.html`

This is the core deliverable. A self-contained HTML fragment (wrapped by `frame-template.html`) that:
- Embeds ALL projects as a JSON array in `<script id="batch-data">`
- Renders one project at a time with prev/next navigation
- Accumulates user selections in JavaScript state
- Sends one `batch_submit` event on "Submit All"

- [ ] **Step 1: Create the HTML skeleton with CSS**

Create `.claude/skills/markdown-check/scripts/milestone-batch.html` with the page structure:

```html
<style>
  .batch-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem; }
  .batch-nav { display:flex; gap:0.5rem; }
  .batch-nav button { background:var(--bg-secondary); border:1px solid var(--border); border-radius:6px; padding:0.4rem 1rem; cursor:pointer; font-size:0.85rem; color:var(--text-primary); }
  .batch-nav button:hover { border-color:var(--accent); }
  .batch-nav button:disabled { opacity:0.4; cursor:default; border-color:var(--border); }
  .progress-bar { display:flex; gap:3px; margin-bottom:1.5rem; }
  .progress-dot { width:8px; height:8px; border-radius:50%; background:var(--bg-tertiary); transition:background 0.15s; }
  .progress-dot.active { background:var(--accent); }
  .progress-dot.modified { background:var(--success); }
  .project-card { background:var(--bg-secondary); border:1px solid var(--border); border-radius:12px; padding:1.5rem; }
  .ms-row { display:flex; align-items:center; gap:0.75rem; padding:0.6rem 0; border-bottom:1px solid var(--border); }
  .ms-row:last-child { border-bottom:none; }
  .date-wrap { margin-left:auto; display:flex; align-items:center; gap:0.5rem; transition:all 0.15s; }
  .date-ok { font-size:0.85rem; display:none; }
  .batch-footer { position:fixed; bottom:0; left:0; right:0; background:var(--bg-secondary); border-top:1px solid var(--border); padding:0.75rem 1.5rem; display:flex; justify-content:space-between; align-items:center; z-index:10; }
  .batch-footer .skip-btn { background:none; border:1px solid var(--border); border-radius:6px; padding:0.4rem 1rem; cursor:pointer; font-size:0.85rem; color:var(--text-secondary); }
  .batch-footer .skip-btn:hover { border-color:var(--accent); color:var(--text-primary); }
  .batch-footer .submit-btn { background:var(--accent); color:white; border:none; padding:0.6rem 2rem; border-radius:8px; font-size:0.95rem; cursor:pointer; font-weight:500; }
  .batch-footer .submit-btn:disabled { opacity:0.5; cursor:default; }
  .batch-footer .counter { font-size:0.85rem; color:var(--text-secondary); }
  #main-content { padding-bottom:4rem; }
</style>

<div class="batch-header">
  <div id="project-counter" style="font-size:0.95rem;font-weight:500"></div>
  <div class="batch-nav">
    <button id="prev-btn" onclick="goPrev()">← 上一个</button>
    <button id="next-btn" onclick="goNext()">下一个 →</button>
  </div>
</div>
<div class="progress-bar" id="progress-bar"></div>
<div id="project-card" class="project-card"></div>
<div class="batch-footer">
  <button class="skip-btn" onclick="goNext()">跳过</button>
  <div class="counter" id="modified-counter">0 个项目已修改</div>
  <button class="submit-btn" id="submit-all-btn" onclick="submitAll()">提交全部</button>
</div>
```

- [ ] **Step 2: Create the JavaScript data layer and navigation**

Add `<script>` block with data loading and navigation logic. The `__DATA__` placeholder will be replaced by `render-milestone.sh` with a JSON array.

```html
<script id="batch-data" type="application/json">__DATA__</script>
<script>
(function() {
  var allProjects = JSON.parse(document.getElementById('batch-data').textContent);
  var state = { current: 0, selections: {} };

  function renderProgressBar() {
    var bar = document.getElementById('progress-bar');
    bar.innerHTML = '';
    allProjects.forEach(function(_, i) {
      var dot = document.createElement('div');
      dot.className = 'progress-dot' + (i === state.current ? ' active' : '') + (state.selections[i] ? ' modified' : '');
      dot.onclick = function() { goTo(i); };
      dot.style.cursor = 'pointer';
      bar.appendChild(dot);
    });
  }

  function renderCard() {
    var p = allProjects[state.current];
    var existing = p.existing.map(function(m) {
      return '<div style="display:flex;justify-content:space-between;padding:0.4rem 0;border-bottom:1px solid var(--border)"><span>' + m.icon + ' ' + m.type + '</span><span style="color:var(--text-secondary)">' + m.date + '</span></div>';
    }).join('') || '<div style="color:var(--text-tertiary);font-size:0.85rem">无</div>';

    var saved = state.selections[state.current] || [];
    var savedMap = {};
    saved.forEach(function(s) { savedMap[s.type] = s.date; });

    var milestones = p.milestones.map(function(m, i) {
      var isTbd = m.source === 'TBD';
      var hasSaved = savedMap[m.type];
      var checked = hasSaved || isTbd ? ' checked' : '';
      var dateVal = hasSaved || '';
      var showDate = hasSaved || isTbd ? '' : 'display:none';
      var okShow = dateVal && /^\d{4}-\d{2}-\d{2}$/.test(dateVal) ? 'inline' : 'none';
      return '<div class="ms-row">' +
        '<input type="checkbox" id="ms' + i + '" data-type="' + m.type + '"' + checked + ' onchange="onCheck(' + i + ',\'' + m.type + '\',this.checked)" style="width:18px;height:18px;cursor:pointer;flex-shrink:0">' +
        '<label for="ms' + i + '" style="cursor:pointer;flex-shrink:0;font-size:0.9rem">' + m.icon + ' ' + m.type + '</label>' +
        '<span style="color:var(--text-tertiary);font-size:0.8rem">' + (isTbd ? '(当前 TBD)' : '缺失') + '</span>' +
        '<div class="date-wrap" id="dw' + i + '" style="' + showDate + '">' +
        '<input type="text" id="date' + i + '" value="' + dateVal + '" placeholder="YYYY-MM-DD" oninput="onDateInput(' + i + ')" style="width:140px;padding:0.35rem 0.5rem;border:1px solid var(--border);border-radius:6px;font-size:0.85rem;background:var(--bg-primary);color:var(--text-primary)">' +
        '<span class="date-ok" id="ok' + i + '" style="display:' + okShow + '">✓</span>' +
        '</div></div>';
    }).join('');

    if (!p.milestones.length) milestones = '<div style="color:var(--success);font-size:0.85rem">所有里程碑已完整</div>';

    document.getElementById('project-card').innerHTML =
      '<h3 style="margin-bottom:0.5rem">' + p.name + '</h3>' +
      '<div style="margin-bottom:1rem"><div class="label">已有里程碑</div>' + existing + '</div>' +
      '<div><div class="label">需要补充</div>' + milestones + '</div>';

    document.getElementById('project-counter').textContent = '项目 ' + (state.current + 1) + '/' + allProjects.length;
    document.getElementById('prev-btn').disabled = state.current === 0;
    document.getElementById('next-btn').disabled = state.current === allProjects.length - 1;
    renderProgressBar();
    updateCounter();
  }

  // Expose to onclick handlers
  window.goTo = function(i) { state.current = i; renderCard(); };
  window.goNext = function() { if (state.current < allProjects.length - 1) goTo(state.current + 1); };
  window.goPrev = function() { if (state.current > 0) goTo(state.current - 1); };

  window.onCheck = function(idx, type, checked) {
    var dw = document.getElementById('dw' + idx);
    dw.style.display = checked ? 'flex' : 'none';
    if (!checked) {
      document.getElementById('date' + idx).value = '';
      document.getElementById('ok' + idx).style.display = 'none';
    }
    saveSelection();
  };

  window.onDateInput = function(idx) {
    var val = document.getElementById('date' + idx).value.trim();
    var ok = document.getElementById('ok' + idx);
    ok.style.display = (/^\d{4}-\d{2}-\d{2}$/.test(val) && val.substring(0,4) >= '2026' && val.substring(0,4) <= '2027') ? 'inline' : 'none';
    saveSelection();
  };

  function saveSelection() {
    var p = allProjects[state.current];
    var sels = [];
    p.milestones.forEach(function(m, i) {
      var cb = document.getElementById('ms' + i);
      if (cb && cb.checked) {
        var v = document.getElementById('date' + i).value.trim();
        if (v) sels.push({ type: m.type, date: v });
      }
    });
    if (sels.length) state.selections[state.current] = sels;
    else delete state.selections[state.current];
    updateCounter();
    renderProgressBar();
  }

  function updateCounter() {
    var count = Object.keys(state.selections).length;
    document.getElementById('modified-counter').textContent = count + ' 个项目已修改';
  }

  window.submitAll = function() {
    var projects = [];
    Object.keys(state.selections).forEach(function(idx) {
      projects.push({ project: allProjects[idx].name, selections: state.selections[idx] });
    });
    if (!projects.length) {
      document.getElementById('modified-counter').textContent = '请至少修改一个项目';
      return;
    }
    window.brainstorm.send({ type: 'batch_submit', projects: projects });
    document.getElementById('submit-all-btn').disabled = true;
    document.getElementById('submit-all-btn').style.opacity = '0.5';
    document.getElementById('modified-counter').innerHTML = '<span style="color:var(--success)">已提交 ' + projects.length + ' 个项目</span> — 请返回终端继续';
  };

  // Keyboard navigation
  document.addEventListener('keydown', function(e) {
    if (e.key === 'ArrowLeft') goPrev();
    else if (e.key === 'ArrowRight') goNext();
  });

  renderCard();
})();
</script>
```

- [ ] **Step 3: Verify the template renders correctly**

Test by manually calling render with a small JSON array:

```bash
cd /home/gaoby3/project/ukm-tracking/.claude/worktrees/batch-milestone-check
SKILL_DIR=".claude/skills/markdown-check"
# Start server
$SKILL_DIR/scripts/start-server.sh --project-dir .
# Get screen_dir from output, then render:
$SKILL_DIR/scripts/render-milestone.sh "$SCREEN_DIR" --batch '[{"name":"Test Project","existing":[{"type":"Go live","date":"2026-06-30","icon":"🚀"}],"milestones":[{"type":"SIT","icon":"🧪","source":"TBD"},{"type":"Req. lock","icon":"🔑","source":"missing"}]}]'
```

Open the URL, verify:
- Project title shows "Test Project"
- Progress bar shows 1 dot
- TBD milestone (SIT) is pre-checked with date input visible
- Missing milestone (Req. lock) is unchecked with date input hidden
- Checking Req. lock shows the date input
- Typing a valid date shows the checkmark
- Prev is disabled (first project), Next is disabled (only project)
- Submit All sends the batch_submit event

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/markdown-check/scripts/milestone-batch.html
git commit -m "feat: add batch milestone check wizard template"
```

---

### Task 2: Modify `render-milestone.sh` to support `--batch` flag

**Files:**
- Modify: `.claude/skills/markdown-check/scripts/render-milestone.sh`

The script currently always uses `milestone-form.html`. Add a `--batch` flag that switches to `milestone-batch.html`. Backward compatible: without `--batch`, behavior is unchanged.

- [ ] **Step 1: Update render-milestone.sh**

Replace the current script content:

```bash
#!/usr/bin/env bash
# Render milestone form HTML from JSON data
# Usage: render-milestone.sh <screen_dir> [--batch] <json_data>
#
# Without --batch: renders single-project form (milestone-form.html)
# With --batch: renders all-project wizard (milestone-batch.html)

BATCH_MODE=false
SCREEN_DIR=""
JSON_DATA=""

# Parse arguments
while [[ $# -gt 0 ]]; do
  case "$1" in
    --batch) BATCH_MODE=true; shift ;;
    *) 
      if [[ -z "$SCREEN_DIR" ]]; then
        SCREEN_DIR="$1"
      elif [[ -z "$JSON_DATA" ]]; then
        JSON_DATA="$1"
      fi
      shift ;;
  esac
done

if [[ -z "$SCREEN_DIR" || -z "$JSON_DATA" ]]; then
  echo "Usage: render-milestone.sh <screen_dir> [--batch] <json_data>"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if [[ "$BATCH_MODE" == "true" ]]; then
  TEMPLATE="$SCRIPT_DIR/milestone-batch.html"
else
  TEMPLATE="$SCRIPT_DIR/milestone-form.html"
fi

# Generate unique filename
FILE="milestones-$(date +%s).html"

# Use Python for reliable string replacement (sed breaks on JSON special chars)
python3 -c "
import sys
with open(sys.argv[1]) as f:
    html = f.read()
html = html.replace('__DATA__', sys.argv[2])
with open(sys.argv[3], 'w') as f:
    f.write(html)
" "$TEMPLATE" "$JSON_DATA" "$SCREEN_DIR/$FILE"

echo "{\"type\":\"rendered\",\"file\":\"$FILE\",\"screen_dir\":\"$SCREEN_DIR\"}"
```

- [ ] **Step 2: Verify backward compatibility**

Test single-project mode still works:

```bash
$SKILL_DIR/scripts/render-milestone.sh "$SCREEN_DIR" '{"project":"Test","existing":[],"milestones":[]}'
# Should output rendered JSON with milestone-form.html content
```

Test batch mode:

```bash
$SKILL_DIR/scripts/render-milestone.sh "$SCREEN_DIR" --batch '[{"name":"Test","existing":[],"milestones":[]}]'
# Should output rendered JSON with milestone-batch.html content
```

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/markdown-check/scripts/render-milestone.sh
git commit -m "feat: add --batch flag to render-milestone.sh"
```

---

### Task 3: Update SKILL.md for batch workflow

**Files:**
- Modify: `.claude/skills/markdown-check/SKILL.md`

Replace the per-project loop (Step 3) with the batch workflow. Update JSON format, event format, and output examples.

- [ ] **Step 1: Update the "设计目标" section**

Change from:
```markdown
- **逐项目 check**：每个项目独立处理
- **单次交互**：一个项目一次完成所有操作
- **输入即更新**：有输入就更新，没输入就跳过
- **TBD 优先**：有 TBD 的项目先处理
```

To:
```markdown
- **批量 check**：所有项目一次加载，在浏览器中逐个填写
- **一次提交**：所有修改一次性提交，agent 一次处理全部更新
- **TBD 优先**：有 TBD 的项目排在前面
- **最少交互**：agent 只需 3 次交互（渲染 → 用户操作 → 读取+更新）
```

- [ ] **Step 2: Update the "JSON 数据格式" section**

Replace the single-project JSON with the batch format:

```markdown
### JSON 数据格式

调用 `render-milestone.sh --batch` 时传入的 JSON（数组格式）：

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
  },
  {
    "name": "90% of MBG Onboarding (Theo+Jiayuan)",
    "existing": [
      {"type":"Go live","date":"2026-07-30","icon":"🚀"}
    ],
    "milestones": [
      {"type":"Req. lock","icon":"🔑","source":"missing"},
      {"type":"Req. Spec Sign off","icon":"✍️","source":"missing"},
      {"type":"MVP Design","icon":"🎯","source":"missing"},
      {"type":"MVP Finish","icon":"🏆","source":"missing"},
      {"type":"SIT","icon":"🧪","source":"missing"},
      {"type":"UAT","icon":"✅","source":"missing"}
    ]
  }
]
```
```

- [ ] **Step 3: Update the "事件格式" section**

Replace single-project event with batch event:

```markdown
### 事件格式

用户在浏览器中完成所有项目并点击"提交全部"后，`state_dir/events` 包含：

```json
{"type":"batch_submit","projects":[{"project":"Ontology based KA Support Super Agent (GL)","selections":[{"type":"MVP Finish","date":"2026-08-01"},{"type":"SIT","date":"2026-08-15"}]},{"project":"90% of MBG Onboarding (Theo+Jiayuan)","selections":[{"type":"Req. lock","date":"2026-06-15"}]}]}
```
```

- [ ] **Step 4: Rewrite "Step 3: 批量 check" section**

Replace the entire per-project loop with:

```markdown
### Step 3: 批量 check

启动 visual companion server（后台运行），然后一次性渲染所有项目：

```bash
# 启动 server（执行一次）
SKILL_DIR="<skill-base-dir>/.claude/skills/markdown-check"
$SKILL_DIR/scripts/start-server.sh --project-dir /path/to/project
# 记录返回的 screen_dir 和 state_dir
```

#### 3.1 渲染所有项目（Visual Companion）

组装所有需要检查的项目为 JSON 数组，调用 render 脚本：

```bash
$SKILL_DIR/scripts/render-milestone.sh "$SCREEN_DIR" --batch '<JSON数组数据>'
```

JSON 数组格式见上方 "JSON 数据格式" 章节。TBD 项目排在前面。

输出格式（告知用户）：
```
📋 里程碑完整性检查 — 批量模式

共 X 个项目需要检查
请在浏览器中逐个填写里程碑日期，完成后点击"提交全部"
→ [URL]
```

#### 3.2 用户在浏览器中操作（0 agent turns）

用户在浏览器中：
- 使用 ← 上一个 / 下一个 → 导航项目
- 勾选需要补充的里程碑，输入日期
- 点击"跳过"跳过当前项目
- 完成所有项目后点击"提交全部"

此过程不需要 agent 参与，浏览器端 JavaScript 管理所有状态。

#### 3.3 读取事件并处理（下一 turn）

用户提交后，读取 `$STATE_DIR/events`：

```bash
cat "$STATE_DIR/events"
```

解析 `batch_submit` 事件，对每个 project 的每个 selection：

```python
for each project in event.projects:
  for each selection in project.selections:
    if valid_date_format(selection.date):
      call markdown_update(project.name, selection.type, selection.date)
      display_success("已更新: [{project.name}][{selection.type}] {selection.date}")
    else:
      display_error("日期格式错误: {selection.date}，已跳过")
```

如果 events 为空或无 batch_submit 事件，输出"无更新"。
```

- [ ] **Step 5: Update the "输出示例" section**

Replace the old example with:

```markdown
## 输出示例

```
📋 里程碑完整性检查 — 批量模式

共 23 个项目需要检查
请在浏览器中逐个填写里程碑日期，完成后点击"提交全部"
→ http://localhost:52574

（用户在浏览器中逐个检查，勾选并输入日期，最后点击提交全部）

→ 已更新: [Ontology based KA Support Super Agent (GL)][SIT] 2026-09-01
→ 已更新: [90% of MBG Onboarding (Theo+Jiayuan)][Req. lock] 2026-06-15
→ 已更新: [90% of MBG Onboarding (Theo+Jiayuan)][Req. Spec Sign off] 2026-06-30
...

全部完成！

最终检查结果：
- 共 23 个项目
- 10 个项目已更新
- 13 个项目无变更
```
```

- [ ] **Step 6: Commit**

```bash
git add .claude/skills/markdown-check/SKILL.md
git commit -m "feat: update SKILL.md for batch milestone check workflow"
```

---

### Task 4: Integration test — end-to-end batch flow

**Files:**
- Test: run the full flow manually

- [ ] **Step 1: Start server and render batch with 3 test projects**

```bash
cd /home/gaoby3/project/ukm-tracking/.claude/worktrees/batch-milestone-check
SKILL_DIR=".claude/skills/markdown-check"
$SKILL_DIR/scripts/start-server.sh --project-dir .
# Capture SCREEN_DIR and STATE_DIR from output
```

```bash
$SKILL_DIR/scripts/render-milestone.sh "$SCREEN_DIR" --batch '[
  {"name":"Project A (Alice)","existing":[{"type":"Go live","date":"2026-06-30","icon":"🚀"}],"milestones":[{"type":"SIT","icon":"🧪","source":"TBD"},{"type":"Req. lock","icon":"🔑","source":"missing"}]},
  {"name":"Project B (Bob)","existing":[{"type":"MVP Design","date":"2026-08-14","icon":"🎯"},{"type":"Go live","date":"2027-01-15","icon":"🚀"}],"milestones":[{"type":"Req. lock","icon":"🔑","source":"missing"},{"type":"Req. Spec Sign off","icon":"✍️","source":"missing"}]},
  {"name":"Project C (Carol)","existing":[{"type":"Go live","date":"2026-10-12","icon":"🚀"}],"milestones":[{"type":"SIT","icon":"🧪","source":"missing"},{"type":"UAT","icon":"✅","source":"missing"}]}
]'
```

- [ ] **Step 2: Verify in browser**

Open the URL. Verify:
- Shows "项目 1/3 — Project A (Alice)"
- Progress bar has 3 dots, first is active
- SIT is pre-checked (TBD), date input visible
- Req. lock is unchecked, date input hidden
- Navigate to Project B, then Project C
- Go back to Project A, modify a selection
- Modified dots turn green in progress bar
- Counter shows "N 个项目已修改"

- [ ] **Step 3: Submit and verify events file**

Click "Submit All", then check:

```bash
cat "$STATE_DIR/events"
```

Verify the event contains all modified projects with correct selections.

- [ ] **Step 4: Clean up**

```bash
$SKILL_DIR/scripts/stop-server.sh .
```

- [ ] **Step 5: Commit any test artifacts (if any)**

No test files to commit — this is a manual integration test.

---

## Self-Review Checklist

- [x] **Spec coverage:** All spec requirements map to tasks:
  - Batch wizard template → Task 1
  - render-milestone.sh modification → Task 2
  - SKILL.md workflow update → Task 3
  - Integration test → Task 4
- [x] **Placeholder scan:** No TBD/TODO in plan steps
- [x] **Type consistency:** `batch_submit` event type used consistently across template, SKILL.md, and test
- [x] **Backward compatibility:** `milestone-form.html` preserved, `render-milestone.sh` without `--batch` works as before
