---
name: note-to-audio
description: >
  Rewrite Markdown notes, technical docs, or articles into spoken audio scripts
  and synthesize local MP3 audio via tts-mcp.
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
- `mode`: `rewrite` (default, visual-to-spoken rewrite) | `verbatim` (user asks to read the original file as-is without rewriting).
- `style`: `podcast` (default, natural conversational flow) | `brief` (2-3 min executive recap) | `lecture` (structured deep walkthrough).
- `voice`: Omit to use `tts-mcp` default. When the user gives a vague preference (e.g., "male voice", "warm tone", "English"), call `tts-mcp:list_voices(locale, gender, query, provider)` first to pick an exact `short_name`.
- `rate`: `"+0%"` (`tts-mcp` percentage string, e.g. `"+10%"`, `"-15%"`; convert multipliers like "1.2x" to `"+20%"`).
- `pitch` / `volume`: Default `"+0Hz"` / `"+0%"`; pass only when explicitly requested.
- `provider`: Omit to use `TTS_PROVIDER` (`edge` by default); accepts `"edge"` | `"azure"` | `"qwen"` | `"auto"`.
- `instruction`: Omit by default; pass a natural-language style or dialect prompt only when `provider` is `"qwen"`.
- `output_path`: Pass through when specified. If omitted and no output directory has been chosen yet in this session, ask once via Step 0 before writing files or calling `tts-mcp`.
- `dry_run`: `false` (set `true` when the user asks to review the script before synthesis).

## 2. Load Reference Rules

When `mode` is `rewrite`, before drafting the spoken script:
- Always read [references/rewriting-rules.md](references/rewriting-rules.md) for visual-to-spoken translation, symbol/code/diagram handling, and prosody rules.
- Read [references/style-presets.md](references/style-presets.md) when calibrating structure, target length, pacing, or `qwen` style instructions for `podcast`, `brief`, or `lecture`.

## 3. Workflow

### Step 0: Resolve Output Directory (Ask Once if Unspecified)
Skip this step if the user already specified `output_path` or already selected an output folder earlier in the same session (reuse that folder with a fresh `YYYYMMDD-<topic-slug>.mp3` filename).

Otherwise, inspect the workspace layout first (top-level directories, existing `audio/`/`media/`/`assets/` folders, `.gitignore`, and any repo conventions such as `AGENTS.md` or numbered PARA folders) and prepare concrete, structure-aware options:
- `(Recommended)` Best-fitting folder for this project/vault (e.g., an existing audio/media/assets folder, a subfolder matching the repo's convention such as `<system_or_resources_dir>/audio/`, or `<workspace>/audio/` only when no stronger convention exists) + `/YYYYMMDD-<topic-slug>.mp3`
- `<note_dir>/YYYYMMDD-<topic-slug>.mp3` (include only when `source` is a local file)
- `tts-mcp` default `TTS_OUTPUT_DIR` (omit `output_path`)

Present the choice using a two-tier strategy and wait for the user's answer:
1. **Interactive UI first**: When the client provides a multiple-choice question tool (e.g., `ask_question` or `AskUserQuestion`), use it to show the options above (rely on the UI's built-in "Other" for custom paths).
2. **Markdown fallback**: When no interactive question tool is available, ask in plain text with a numbered list (including a "Custom path" item) and a `➡️` recommended default worded so `"yes"` accepts Option 1.

Choosing an absolute path co-locates `.mp3` and `.script.txt` in the same folder; choosing `TTS_OUTPUT_DIR` omits `output_path` (if a `.script.txt` is needed, write it to the system temp directory).

**Completion criterion:** Output target is settled (concrete absolute `output_path` or explicit `TTS_OUTPUT_DIR` default).

### Fast-Path: Verbatim Read (`mode: verbatim`)
When the user explicitly asks to read a local `.md`/`.txt` file as-is without rewriting:
- Skip reading the file into context and skip rewriting.
- Call `tts-mcp:text_to_speech(input_file=<source_path>, strip_markdown=true, ...)` directly with any requested `output_path`, `voice`, `rate`, `pitch`, `volume`, `provider`, or `instruction`.

### Step 1: Extract & Outline
Read the source note and extract its logical spine (`core thesis -> key modules -> takeaways`). Strip YAML frontmatter, archive logs, tables of contents, decorative rules, bare URLs, and layout-only metadata.

**Completion criterion:** Core argument, section order, and key facts are captured with no factual omissions.

### Step 2: Draft Spoken Script (Write-Once Rule)
Rewrite the note into pure speakable prose following `references/rewriting-rules.md` and the chosen `style`:
- Match the source note's primary language (unless the user requests translation).
- Eliminate visual references ("see diagram below", "in the table above", "the following code") in favor of linear spoken transitions.
- Summarize code blocks by intent and data flow; distill tables and Mermaid diagrams into spoken comparisons or step sequences; verbalize math and complexity notation naturally.
- Output plain speakable text only: short 15-25 word/character sentences, natural punctuation and paragraph breaks for pacing, zero Markdown syntax or stage directions (such as `[pause]` or `(laughs)`).
- Add a brief intro hook, explicit section signposts, and a concise closing recap while staying strictly faithful to the source facts.

**Write-Once token discipline (never emit the full script twice):**
- **Short one-shot synthesis** (`dry_run: false`, estimated script <= 2,500 Chinese chars / ~1,500 English words, and no saved script requested): emit the rewritten script directly inside the `text` parameter of `tts-mcp:text_to_speech` in Step 4; do not print the full script in chat or write an intermediate file.
- **Preview, long script, or saved script** (`dry_run: true`, script > 2,500 Chinese chars / ~1,500 English words, or user wants to keep/iterate on the script): write the script **once** to `<output_path_stem>.script.txt` (next to `output_path`), and never echo the full script in chat.

**Completion criterion:** The script exists in its single target sink (`text` argument or `<output_path_stem>.script.txt`) with zero leftover markup, visual pointers, or unreadable symbol strings.

### Step 3: Preview Gate (Conditional)
If `dry_run` is `true`, or the saved script exceeds 2,500 Chinese characters (~1,500 English words) and the user has not asked to synthesize immediately, pause before calling `tts-mcp`: share only the link to `<output_path_stem>.script.txt`, estimated duration (~260-300 Chinese chars/min or ~150 English words/min), and 3-5 bullet takeaways. Wait for user approval or edits.

### Step 4: Synthesize via `tts-mcp`
- Call `tts-mcp:text_to_speech` (`text` and `input_file` are mutually exclusive):
  - If `<output_path_stem>.script.txt` was written in Step 2, pass `input_file="<output_path_stem>.script.txt"` directly **without re-reading the script file into context**.
  - Otherwise (short one-shot), pass the spoken script directly via `text`.
  - Pass `output_path`, `voice`, `rate`, `pitch`, `volume`, `provider`, and `instruction` only when non-empty or non-default.
- Rely on `tts-mcp`'s built-in sentence-boundary chunking; only split into separate files when the user explicitly asks for per-chapter audio files.

**Completion criterion:** `tts-mcp:text_to_speech` returns `audio_path` and synthesis metadata (`provider`, `voice`, `bytes_written`, `chunks_count`, and `subtitle_path` when generated by `tts-mcp`).

## 4. Delivery & Error Handling

- **On success:** Reply concisely without printing the full script (unless requested):
  - Audio file path (plus `subtitle_path` / `.script.txt` paths if generated)
  - Style, provider, voice, and rate used
  - 3-5 bullet takeaways
  - For follow-up tweaks (rate, voice, or paragraph edits): if `<output_path_stem>.script.txt` exists, apply targeted edits to it if needed and re-call `tts-mcp:text_to_speech(input_file=...)` directly without re-reading the whole script or re-rewriting the source note.
- **On failure:** If `tts-mcp` is unavailable, unauthenticated, or errors out, report the exact error without fabricating any file path; if `<output_path_stem>.script.txt` was written, point to that file, otherwise output the rewritten plain-text script so the user can reuse it manually.
