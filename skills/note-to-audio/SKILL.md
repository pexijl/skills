---
name: note-to-audio
description: >
  将 Markdown 笔记、技术文档或文章改写为适合听觉接收的口语播报稿，再调用 tts-mcp 合成为本地 MP3 音频（及可选 SRT 字幕）。
  当用户要求把笔记转语音、读给我听、生成音频笔记、做成播客版或调用 /note-to-audio 时触发。
  仅在用户明确需要生成音频或收听时使用；若仅要求文字总结、润色或提炼大纲，不要触发。
---

# Note to Audio

将视觉阅读型笔记转化为线性听觉播报稿，并通过 `tts-mcp` 输出音频文件。

## 1. 参数解析与默认值

从用户请求中提取以下参数，未指定时使用默认值：

- `source`：笔记正文、本地 Markdown 路径，或笔记标题（路径直接读取；仅给标题时在当前工作区或用户指定笔记目录定位）。
- `style`：`podcast`（默认，自然对谈感）| `brief`（精简速览，约 2~3 分钟）| `lecture`（结构化精讲）。
- `voice`：留空走 `tts-mcp` 默认音色。若用户给出模糊描述（如“男声”“温柔一点”“英文”），先调用 `tts-mcp:list_voices(locale, gender, query, provider)` 选定具体 `short_name`。
- `rate`：`"+0%"`（`tts-mcp` 百分比字符串，如 `"+10%"`、`"-15%"`；用户说“1.2 倍速”换算为 `"+20%"`）。
- `pitch` / `volume`：默认 `"+0Hz"` / `"+0%"`，仅在用户明确要求时调整。
- `provider`：留空走 `TTS_PROVIDER` 默认值（`edge`）；可选 `"edge"` | `"azure"` | `"qwen"` | `"auto"`。
- `instruction`：留空；仅在使用 `qwen` 引擎且用户指定语气或方言时传入自然语言指令（如 `"用沉稳克制的语气朗读"`）。
- `output_path`：用户指定路径时透传；未指定时按场景生成规范 `.mp3` 路径（如笔记同目录或相对文件名 `YYYYMMDD-<主题简写>.mp3`，相对路径由 `tts-mcp` 解析到 `TTS_OUTPUT_DIR`）。
- `generate_subtitles`：`false`（用户要求同步生成字幕 / `.srt` 时设为 `true`，仅 `edge` 引擎支持）。
- `dry_run`：`false`（用户说“先看稿子”“先别合成”时设为 `true`）。

## 2. 按需加载参考规范

开始改稿前，读取以下参考文档：

- 必读：[references/rewriting-rules.md](references/rewriting-rules.md) — 视觉元素口语转译、中英混排读法、标点韵律与正反例。
- 按需读取：[references/style-presets.md](references/style-presets.md) — 需校准 `podcast` / `brief` / `lecture` 的结构节奏与篇幅目标时查阅。

## 3. 执行流程

### 步骤 1：读取与结构梳理
获取笔记原文，提取「核心主题 → 关键模块 → 结论」。剔除 YAML Frontmatter、归档记录、目录、装饰分割线、裸 URL 和纯排版元信息。

**完成标准**：已明确原文核心论点、主干逻辑顺序，且无遗漏关键事实。

### 步骤 2：听觉化改稿
严格按 `references/rewriting-rules.md` 与选定 `style` 改写为纯口语播报稿：
- 全文使用线性听觉表达，消除“如下图”“见上表”“上述代码”等视觉指代。
- 代码块讲意图与数据流，表格与 Mermaid 图提炼为口语对比或步骤结论，公式与复杂度转为自然中文读法。
- 输出纯可朗读文本：使用 15~25 字短句、自然标点与段落换行控制停顿，不含任何 Markdown 符号或舞台提示（如 `[停顿]`、`（笑）`）。
- 补齐简短开场导语、章节过渡语和结尾复盘；忠实于原文，不编造原文没有的数据或结论。

**完成标准**：通读全文可直接由 TTS 原样念出，无残留标记、无视觉指代、无难读符号串。

### 步骤 3：预览确认门禁（条件触发）
当 `dry_run` 为 `true`，或改写后的播报稿超过 2500 字且用户未明确要求“直接生成”时，暂停合成：展示完整朗读稿与预估时长（按每分钟约 260~300 字估算），询问用户确认或提出修改意见后再进入步骤 4。

### 步骤 4：调用 `tts-mcp` 合成
- 调用 `tts-mcp:text_to_speech`：
  - 传入改写后的纯文本 `text`（注意 `text` 与 `input_file` 二选一；若用户要求保留播报稿文件，或稿件极长需要复用，可先将纯文本稿落盘为 `.txt` 再通过 `input_file` 传入）。
  - 透传 `output_path`、`voice`、`rate`、`pitch`、`volume`、`provider`、`generate_subtitles`、`instruction`（仅传入非空/非默认需要指定的参数）。
- `tts-mcp` 内置长文本按句分段与连续 `.srt` 时间轴拼接，无需手动切分后多次合成，除非用户明确要求按章节拆成多个独立音频文件。

**完成标准**：收到 `tts-mcp:text_to_speech` 返回的 `audio_path` 与元数据（`provider`、`voice`、`bytes_written`、`chunks_count`，以及启用字幕时的 `subtitle_path`）。

## 4. 交付格式与异常兜底

- **成功交付**：简洁输出以下信息，避免把几千字朗读全文直接刷屏（除非用户要求查看全文）：
  - 音频文件路径（及 `.srt` 路径，如有）
  - 使用的风格、引擎、音色与语速
  - 3~5 条核心内容提纲
  - 若用户随后要求调语速、换音色或微调某一段，直接基于已生成的朗读稿修改并重新调用 `tts-mcp:text_to_speech`，不必重读原文从头改写。
- **异常处理**：若 `tts-mcp` 不可用、鉴权失败或调用报错，如实说明错误原因，不得编造音频路径，并将已改写好的纯文本朗读稿完整输出给用户以便手动复用。
