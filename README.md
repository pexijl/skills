# pexijl/skills

English | [简体中文](README.zh-CN.md)

Personal collection of reusable Agent Skills.

## Installation

Install with [`skills`](https://github.com/vercel-labs/skills):

```bash
# List available skills
npx skills add pexijl/skills --list

# Install interactively (global)
npx skills add pexijl/skills -g

# Install a specific skill (global)
npx skills add pexijl/skills --skill <skill-name> -g
```

To target specific agents (e.g. Claude Code, Cursor, Codex, Antigravity):

```bash
npx skills add pexijl/skills --skill note-to-audio -g -a claude-code cursor codex antigravity -y
```

## Available Skills

| Skill | Requires | Description |
| --- | --- | --- |
| [`git-commit`](./skills/git-commit/SKILL.md) | `git` | Inspect staged git changes, draft a spec-compliant commit message (repo convention first, fallback to Conventional Commits in Chinese) for user review, and commit only after explicit approval. |
| [`note-to-audio`](./skills/note-to-audio/SKILL.md) | [`tts-mcp`](https://github.com/pexijl/tts-mcp) | Rewrite Markdown notes or technical docs into spoken audio scripts (`podcast` / `brief` / `lecture`, plus `verbatim` fast-path) and synthesize local MP3 audio and optional SRT subtitles via `tts-mcp`. |

### Prerequisites

- **`note-to-audio`** requires [`tts-mcp`](https://github.com/pexijl/tts-mcp) configured in your MCP client, for example:

  ```bash
  claude mcp add tts-mcp -- uvx --from git+https://github.com/pexijl/tts-mcp tts-mcp
  ```

## Usage Examples

- `git-commit`: `"/git-commit"` or *"Draft a commit message for my staged changes."*
- `note-to-audio` (podcast + subtitles): *"Turn `./note.md` into a podcast-style audio with SRT subtitles."*
- `note-to-audio` (verbatim fast-path): *"Read `./note.md` verbatim into MP3 without rewriting."*
- `note-to-audio` (preview first): *"Rewrite `./note.md` as a brief spoken script first; don't synthesize yet."*
