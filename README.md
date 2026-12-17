# pexijl/skills

Personal collection of reusable Agent Skills.

## Installation

Install with [`skills`](https://github.com/vercel-labs/skills):

```bash
# List available skills
npx skills add pexijl/skills --list

# Install interactively (global)
npx skills add pexijl/skills -g

# Install a specific skill (global)
npx skills add pexijl/skills --skill git-commit -g
```

To target specific agents (e.g. Claude Code, Cursor, Codex):

```bash
npx skills add pexijl/skills --skill git-commit -g -a claude-code cursor codex -y
```

## Available Skills

| Skill | Description |
| --- | --- |
| [`git-commit`](./skills/git-commit/SKILL.md) | Inspect staged git changes, draft a spec-compliant commit message (repo convention first, fallback to Conventional Commits in Chinese) for user review, and commit only after explicit approval. |
| [`note-to-audio`](./skills/note-to-audio/SKILL.md) | Rewrite Markdown notes or technical docs into spoken audio scripts (podcast/brief/lecture) and synthesize local MP3 audio (plus optional SRT subtitles) via `tts-mcp`. |
