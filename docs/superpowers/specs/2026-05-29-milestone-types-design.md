# Milestone Types Design Spec

## Overview

为 UKM Tracker 的 milestone 添加标准化类型标签，使用不同的 Emoji 图标和颜色区分不同阶段。

## Design Decision

- **Only milestones** - 不使用时间段（time ranges），只保留里程碑
- **Badge overlay** - 类型标签作为徽章叠加在菱形标记上
- **Hover display** - 完整类型文字只在悬停时显示

## Milestone Types

| Type | Icon | Color | Background |
|------|------|-------|------------|
| Go live | 🚀 | #1976d2 | #e3f2fd |
| Req. Signoff | 📋 | #d32f2f | #fce4ec |
| Spec. Sign Off | ✅ | #7b1fa2 | #f3e5f5 |
| MVP Design | 🎨 | #388e3c | #e8f5e9 |
| MVP Solution Finish | ⚡ | #f57c00 | #fff3e0 |
| SIT Start | 🔧 | #0097a7 | #e0f7fa |
| UAT Start | 👥 | #512da8 | #ede7f6 |

## Milestone.md Format

### Current Format
```markdown
- [里程碑] 2025-06-30: 任务名称 (负责人)
```

### New Format
```markdown
- [里程碑][Go live] 2025-06-30: 任务名称 (负责人)
```

### Type Markers
- `[Go live]` - 上线发布
- `[Req. Signoff]` - 需求确认
- `[Spec. Sign Off]` - 规格确认
- `[MVP Design]` - MVP 设计
- `[MVP Solution Finish]` - MVP 方案完成
- `[SIT Start]` - 系统集成测试开始
- `[UAT Start]` - 用户验收测试开始

## HTML Structure

### Milestone Marker with Badge
```html
<div class="milestone-marker milestone-go-live" title="2025-06-30">
    <span class="milestone-badge">🚀</span>
</div>
```

### CSS Classes
```css
.milestone-marker {
    position: absolute;
    top: 6px;
    width: 16px;
    height: 16px;
    background: var(--accent-orange);
    transform: rotate(45deg);
    cursor: pointer;
    border-radius: 2px;
}

.milestone-badge {
    position: absolute;
    top: -8px;
    left: -4px;
    font-size: 12px;
    opacity: 0;
    transition: opacity 0.2s;
}

.milestone-marker:hover .milestone-badge {
    opacity: 1;
}

/* Type-specific colors */
.milestone-go-live { background: #1976d2; }
.milestone-req-signoff { background: #d32f2f; }
.milestone-spec-signoff { background: #7b1fa2; }
.milestone-mvp-design { background: #388e3c; }
.milestone-mvp-solution { background: #f57c00; }
.milestone-sit-start { background: #0097a7; }
.milestone-uat-start { background: #512da8; }
```

## Visual Design

### Diamond Marker
- Size: 16x16px
- Shape: Rotated 45deg square
- Border radius: 2px
- Color: Based on milestone type

### Badge Overlay
- Position: Top-left of diamond
- Size: 12px font
- Display: Hidden by default, visible on hover
- Content: Emoji icon

### Tooltip
- Shows on hover
- Displays: Date + Type + Task name
- Format: "2025-06-30 🚀 Go live: 任务名称"

## Implementation Notes

1. **Parsing** - 在解析 milestone.md 时，提取 `[Type]` 标记
2. **CSS Classes** - 根据类型添加对应的 CSS 类
3. **Badge Rendering** - 在 milestone-marker 内部添加 badge 元素
4. **Hover Effect** - 使用 CSS :hover 伪类显示 badge

## Examples

### Before
```markdown
## SSOT

- [里程碑] 2025-06-30: modularpd+支持消费 (Jinrui)
- [里程碑] 2025-07-30: MBG 90%完成 (Theo+Jiayuan)
```

### After
```markdown
## SSOT

- [里程碑][Go live] 2025-06-30: modularpd+支持消费 (Jinrui)
- [里程碑][MVP Solution Finish] 2025-07-30: MBG 90%完成 (Theo+Jiayuan)
```
