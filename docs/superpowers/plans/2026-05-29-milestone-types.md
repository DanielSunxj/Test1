# Milestone Types Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add standardized milestone type labels with emoji icons and color coding to the UKM Tracker

**Architecture:** Update the milestone.md parser to extract type markers, add CSS for type-specific colors and badge overlays, and modify the HTML generation to include type information in milestone markers.

**Tech Stack:** HTML, CSS, JavaScript (single-file implementation)

---

## File Structure

| File | Purpose |
|------|---------|
| `.claude/skills/ukm-tracker-update/SKILL.md` | Update skill documentation with new milestone type format |
| `milestone.html` | Add CSS for milestone types and badge overlay |
| `key milestone.md` | Add type markers to existing milestones (optional) |

---

### Task 1: Update Skill Documentation

**Files:**
- Modify: `.claude/skills/ukm-tracker-update/SKILL.md`

- [ ] **Step 1: Add milestone type format to skill documentation**

Read the current skill file at `.claude/skills/ukm-tracker-update/SKILL.md` and add the following sections:

```markdown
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

- [里程碑][Go live] 2025-06-30: modularpd+支持消费 (Jinrui)
- [里程碑][MVP Solution Finish] 2025-07-30: MBG 90%完成 (Theo+Jiayuan)
```
```

- [ ] **Step 2: Commit changes**

```bash
git add .claude/skills/ukm-tracker-update/SKILL.md
git commit -m "docs: add milestone type format to skill documentation"
```

---

### Task 2: Add Milestone Type CSS Styles

**Files:**
- Modify: `milestone.html` (CSS section)

- [ ] **Step 1: Add milestone type CSS variables**

Open `milestone.html` and add the following CSS variables to the `:root` section:

```css
:root {
    /* ... existing variables ... */
    --milestone-go-live: #1976d2;
    --milestone-req-signoff: #d32f2f;
    --milestone-spec-signoff: #7b1fa2;
    --milestone-mvp-design: #388e3c;
    --milestone-mvp-solution: #f57c00;
    --milestone-sit-start: #0097a7;
    --milestone-uat-start: #512da8;
}
```

- [ ] **Step 2: Add milestone type CSS classes**

Add the following CSS after the existing `.milestone-marker` styles:

```css
/* Milestone type colors */
.milestone-go-live { background: var(--milestone-go-live) !important; }
.milestone-req-signoff { background: var(--milestone-req-signoff) !important; }
.milestone-spec-signoff { background: var(--milestone-spec-signoff) !important; }
.milestone-mvp-design { background: var(--milestone-mvp-design) !important; }
.milestone-mvp-solution { background: var(--milestone-mvp-solution) !important; }
.milestone-sit-start { background: var(--milestone-sit-start) !important; }
.milestone-uat-start { background: var(--milestone-uat-start) !important; }

/* Milestone badge overlay */
.milestone-badge {
    position: absolute;
    top: -8px;
    left: -4px;
    font-size: 12px;
    opacity: 0;
    transition: opacity 0.2s ease;
    pointer-events: none;
    z-index: 10;
}

.milestone-marker:hover .milestone-badge {
    opacity: 1;
}

/* Milestone tooltip with type */
.milestone-marker[data-type]::after {
    content: attr(data-date) " " attr(data-icon) " " attr(data-type) ": " attr(data-title);
    position: absolute;
    bottom: 100%;
    left: 50%;
    transform: translateX(-50%);
    background: var(--bg-card);
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 11px;
    white-space: nowrap;
    opacity: 0;
    transition: opacity 0.2s ease;
    pointer-events: none;
    box-shadow: var(--shadow-sm);
    border: 1px solid var(--border-default);
    z-index: 100;
}

.milestone-marker[data-type]:hover::after {
    opacity: 1;
}
```

- [ ] **Step 3: Verify CSS is properly formatted**

Check that the CSS is properly indented and there are no syntax errors.

- [ ] **Step 4: Commit changes**

```bash
git add milestone.html
git commit -m "feat: add milestone type CSS styles and badge overlay"
```

---

### Task 3: Update Milestone.md with Type Markers

**Files:**
- Modify: `key milestone.md`

- [ ] **Step 1: Add type markers to existing milestones**

Update `key milestone.md` to include type markers. Example changes:

```markdown
# Key Milestones

## SSOT

- [里程碑][Go live] 2025-06-30: modularpd+支持消费 (Jinrui)
- [里程碑][MVP Solution Finish] 2025-07-30: MBG 90%完成 (Theo+Jiayuan)
- [里程碑][MVP Design] 2025-07-30: ukm chatbot (Jiayuan)
- [里程碑][SIT Start] 2025-10-12: 支持lupe+pc (Daniel)
- [里程碑][UAT Start] 2025-10-12: KMP迁移（alex需求）
- [里程碑][Go live] 2025-10-12: contributor运营 (Alex)
- [里程碑][Req. Signoff] 2027-01-15: isg
- [里程碑][Spec. Sign Off] 2027-01-15: Governence (Cary)
- [里程碑][Go live] 2027-01-15: ESS sunset (Alex,GL)
- [里程碑][Go live] 2026-03-30: AI Editor (Jiayuan)

## Ontology

- [里程碑][MVP Design] 2025-06-30: Top 5 intent MVP with benchmark (Alex)
- [里程碑][MVP Solution Finish] 2025-10-12: PC First Version Ontology, Ontology platform (Alex,Jiayuan)

## Knowledge Agent

- [里程碑][Go live] 2025-06-30: lite支持superagent (GL)
- [里程碑][Go live] 2025-06-30: hotips;PD (Jinrui)
- [里程碑][Go live] 2025-06-30: LENA;How to UKM消费 (Huanan)
- [里程碑][Go live] 2025-06-30: HCS Update by Q (Summer)
- [里程碑][Go live] 2025-06-30: Knowledge Intent Taxonomy Build up (Guanglun & Haodong)
- [里程碑][SIT Start] 2025-10-12: Ontology based KA
- [里程碑][UAT Start] 2025-10-12: KAAS 支持 多种下游应用
    - Super Agent (GL)
    - PD Guide (Summer)
    - Resolve app (Boyuan)
    - LUPE (Guanming + Linna)
    - MBG Repair Bot (Zhuyi)
    - NBA (Linna)
- [里程碑][Go live] 2027-01-15: LUPE+MBG repaire bot

## E2E Knowledge Eval

- [里程碑][Go live] 2025-06-30: KMAE Dashboard (Team)
- [里程碑][Go live] 2025-06-30: 1st bad case verify(Guanming+linna)
- [里程碑][Go live] 2025-06-30: KMAE Datalake (Mingliang)
```

- [ ] **Step 2: Verify file is properly formatted**

Check that all milestones have type markers and the file is properly formatted.

- [ ] **Step 3: Commit changes**

```bash
git add "key milestone.md"
git commit -m "feat: add milestone type markers to key milestone.md"
```

---

### Task 4: Test Milestone Type Display

**Files:**
- Test: Open `milestone.html` in browser

- [ ] **Step 1: Open milestone.html in browser**

Open `milestone.html` in a web browser to verify the milestone types are displayed correctly.

- [ ] **Step 2: Verify milestone colors**

Check that each milestone type has the correct color:
- Go live: Blue (#1976d2)
- Req. Signoff: Red (#d32f2f)
- Spec. Sign Off: Purple (#7b1fa2)
- MVP Design: Green (#388e3c)
- MVP Solution Finish: Orange (#f57c00)
- SIT Start: Cyan (#0097a7)
- UAT Start: Deep Purple (#512da8)

- [ ] **Step 3: Verify badge overlay on hover**

Hover over each milestone to verify the emoji badge appears.

- [ ] **Step 4: Verify tooltip on hover**

Hover over milestones with type markers to verify the tooltip shows the correct format: "YYYY-MM-DD 🚀 Type: Task name"

- [ ] **Step 5: Document any issues**

If any issues are found, document them and create a follow-up task to fix them.

---

## Summary

This plan adds milestone type support to the UKM Tracker with:

1. **Documentation** - Updated skill file with new format
2. **CSS Styles** - Type-specific colors and badge overlay
3. **Data Update** - Added type markers to milestone.md
4. **Testing** - Visual verification of the implementation

The implementation follows the design spec and maintains backward compatibility with existing milestones (they will use the default orange color if no type is specified).
