# pexijl/skills

[English](README.md) | 简体中文

个人可复用的 Agent Skills 集合。

## 安装

通过 [`skills`](https://github.com/vercel-labs/skills) 安装：

```bash
# 查看可用技能列表
npx skills add pexijl/skills --list

# 交互式安装（全局）
npx skills add pexijl/skills -g

# 安装指定技能（全局）
npx skills add pexijl/skills --skill <skill-name> -g
```

安装到指定客户端（如 Claude Code、Cursor、Codex、Antigravity）：

```bash
npx skills add pexijl/skills --skill note-to-audio -g -a claude-code cursor codex antigravity -y
```

## 可用技能

| 技能 | 前置依赖 | 说明 |
| --- | --- | --- |
| [`doc-svg-diagram`](./skills/doc-svg-diagram/SKILL.md) | `python3`（可选：Edge/Chrome/`resvg`/`cairosvg`） | 为技术文档与 Markdown 笔记生成基于语义角色令牌的干净矢量 SVG 配图，内置 WCAG 对比度检查、静态 lint 校验与 2x PNG 视觉自检循环。 |
| [`git-commit`](./skills/git-commit/SKILL.md) | `git` | 检查 Git 工作区全部变更，排除敏感文件与临时/构建/超大未跟踪文件，必要时按文件粒度拆分为多个原子提交，按仓库约定（默认回退中文 Conventional Commits）起草提交信息并直接提交，无需等待人工确认。 |
| [`note-to-audio`](./skills/note-to-audio/SKILL.md) | [`tts-mcp`](https://github.com/pexijl/tts-mcp) | 将 Markdown 笔记或技术文档改写为口语播报稿（支持 `podcast` / `brief` / `lecture` 及 `verbatim` 原文直读），并通过 `tts-mcp` 合成 MP3 音频（由 `tts-mcp` 默认同步生成 `.srt` 字幕）。 |

### 前置配置

- **`note-to-audio`** 需在 MCP 客户端中先接入 [`tts-mcp`](https://github.com/pexijl/tts-mcp)，例如：

  ```bash
  claude mcp add tts-mcp -- uvx --from git+https://github.com/pexijl/tts-mcp tts-mcp
  ```

## 使用示例

- `doc-svg-diagram`：`"/doc-svg-diagram"` 或 *“给这段 Markdown 笔记画一张分层架构 SVG 配图”*
- `git-commit`：`"/git-commit"` 或 *“帮我根据当前改动生成提交信息并提交”*
- `note-to-audio`（播客风）：*“把 `./note.md` 改成播客版语音”*
- `note-to-audio`（原文直读快路径）：*“不用改写，直接把 `./note.md` 转成 MP3”*
- `note-to-audio`（先预览稿件）：*“先把 `./note.md` 改写成精简播报稿给我看，先别合成”*
