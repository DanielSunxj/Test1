# Markdown Check: Visual Companion Self-Containment

## Problem

markdown-check skill 的里程碑输入依赖 superpowers 插件的 visual companion server。如果 superpowers 未安装，skill 无法使用浏览器表单。

## Solution

将 superpowers visual companion 的 5 个核心文件复制到 skill 的 `scripts/` 目录，使 skill 完全自包含。

## Changes

### Copied files (no modifications)

- `scripts/server.cjs` — WebSocket + HTTP 服务器
- `scripts/helper.js` — 客户端事件捕获
- `scripts/frame-template.html` — CSS 主题 + UI 框架
- `scripts/start-server.sh` — 启动脚本
- `scripts/stop-server.sh` — 停止脚本

### Modified files

- `SKILL.md` — 移除 Fallback 章节，启动命令改为引用本地 `scripts/` 目录

## Trade-offs

- **Pro**: Skill 完全自包含，无外部依赖
- **Con**: 丢失 superpowers 插件的上游更新（但该 server 代码稳定，变动极少）
