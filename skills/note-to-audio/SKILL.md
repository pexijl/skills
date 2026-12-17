---
name: note-to-audio
description: >
  Rewrite Markdown notes, technical docs, or articles into spoken audio scripts
  and synthesize local MP3 audio (with optional SRT subtitles) via tts-mcp.
  Use when the user asks to turn a note into audio, read a note aloud, create an
  audio/podcast version of a note ("把笔记转成语音", "读给我听", "生成音频笔记",
  "做成播客版"), or invokes /note-to-audio.
  Only trigger when audio synthesis or listening is explicitly requested; do not
  use for text-only summaries, polishing, or outlining.
---

# Note to Audio

Transform visual-reading Markdown notes into linear spoken scripts and synthesize audio through `tts-mcp`.

## 1. Parse Parameters & Defaults

Extract parameters from the user's request, falling back to these defaults:

- `source`: Note text, local Markdown path, or note title (read directly if a path; locate in the active workspace or user-specified notes directory if a title).
- `style`: `podcast` (default, natural conversational flow) | `brief` (2-3 min executive recap) | `lecture` (structured deep walkthrough).
- `voice`: Omit to use `tts-mcp` default. When the user gives a vague preference (e.g., "male voice", "warm tone", "English"), call `tts-mcp:list_voices(locale, gender, query, provider)` first to pick an exact `short_name`.
- `rate`: `"+0%"` (`tts-mcp` percentage string, e.g. `"+10%"`, `"-15%"`; convert multipliers like "1.2x" to `"+20%"`).
- `pitch` / `volume`: Default `"+0Hz"` / `"+0%"`; pass only when explicitly requested.
- `provider`: Omit to use `TTS_PROVIDER` (`edge` by default); accepts `"edge"` | `"azure"` | `"qwen"` | `"auto"`.
- `instruction`: Omit by default; pass a natural-language style or dialect prompt only when `provider` is `"qwen"`.
- `output_path`: Pass through when specified; otherwise construct a clean `.mp3` path (e.g., sibling to the note or a relative filename `YYYYMMDD-<topic-slug>.mp3`, which `tts-mcp` resolves under `TTS_OUTPUT_DIR`).
- `generate_subtitles`: `false` (set `true` when the user asks for `.srt` subtitles; supported by `edge` only).
- `dry_run`: `false` (set `true` when the user asks to review the script before synthesis).

## 2. Load Reference Rules

Before drafting the spoken script:
- Always read [references/rewriting-rules.md](references/rewriting-rules.md) for visual-to-spoken translation, symbol/code/diagram handling, and prosody rules.
- Read [references/style-presets.md](references/style-presets.md) when calibrating structure, target length, pacing, or `qwen` style instructions for `podcast`, `brief`, or `lecture`.

## 3. Workflow

### Step 1: Extract & Outline
Read the source note and extract its logical spine (`core thesis -> key modules -> takeaways`). Strip YAML frontmatter, archive logs, tables of contents, decorative rules, bare URLs, and layout-only metadata.

**Completion criterion:** Core argument, section order, and key facts are captured with no factual omissions.

### Step 2: Draft Spoken Script
Rewrite the note into pure speakable prose following `references/rewriting-rules.md` and the chosen `style`:
- Match the source note's primary language (unless the user requests translation).
- Eliminate visual references ("see diagram below", "in the table above", "the following code") in favor of linear spoken transitions.
- Summarize code blocks by intent and data flow; distill tables and Mermaid diagrams into spoken comparisons or step sequences; verbalize math and complexity notation naturally.
- Output plain speakable text only: short 15-25 word/character sentences, natural punctuation and paragraph breaks for pacing, zero Markdown syntax or stage directions (such as `[pause]` or `(laughs)`).
- Add a brief intro hook, explicit section signposts, and a concise closing recap while staying strictly faithful to the source facts.

**Completion criterion:** The entire script can be fed verbatim to TTS with zero leftover markup, visual pointers, or unreadable symbol strings.

### Step 3: Preview Gate (Conditional)
If `dry_run` is `true`, or the script exceeds 2,500 Chinese characters (~1,500 English words) and the user has not asked to synthesize immediately, pause before calling `tts-mcp`: present the full script and estimated duration (~260-300 Chinese chars/min or ~150 English words/min), and wait for user approval or edits.

### Step 4: Synthesize via `tts-mcp`
- Call `tts-mcp:text_to_speech`:
  - Pass the rewritten script via `text` (`text` and `input_file` are mutually exclusive; if the user wants the script saved to disk or the script is very long and likely to be iterated on, write it to a `.txt` file first and pass `input_file`).
  - Pass `output_path`, `voice`, `rate`, `pitch`, `volume`, `provider`, `generate_subtitles`, and `instruction` only when non-empty or non-default.
- Rely on `tts-mcp`'s built-in sentence-boundary chunking and continuous `.srt` timeline; only split into separate files when the user explicitly asks for per-chapter audio files.

**Completion criterion:** `tts-mcp:text_to_speech` returns `audio_path` and synthesis metadata (`provider`, `voice`, `bytes_written`, `chunks_count`, and `subtitle_path` if requested).

## 4. Delivery & Error Handling

- **On success:** Reply concisely without dumping the entire script (unless requested):
  - Audio file path (and `.srt` path if generated)
  - Style, provider, voice, and rate used
  - 3-5 bullet takeaways
  - For follow-up tweaks (faster rate, different voice, or editing one paragraph), modify the existing spoken script and re-run `tts-mcp:text_to_speech` directly instead of re-reading and rewriting from scratch.
- **On failure:** If `tts-mcp` is unavailable, unauthenticated, or errors out, report the exact error without fabricating any file path, and output the complete rewritten plain-text script so the user can reuse it manually.
