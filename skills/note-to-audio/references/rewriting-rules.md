# Spoken Rewriting Rules

Rules and Bad-vs-Good examples for converting visual Markdown technical notes into linear, TTS-ready spoken prose.

## 1. Hard Output Rules

- **Speakable plain text only:** Strip all `#`, `**`, `*`, `` ` ``, `>`, `---`, Markdown links `[label](url)`, and HTML tags.
- **No stage directions:** Never emit `(pause 2s)`, `[laughs]`, `【重点】`, or `BGM`—TTS reads bracketed text literally. Control pacing solely through commas, periods, em-dashes, and blank lines between paragraphs.
- **Strict factual fidelity:** Never invent numbers, benchmarks, or claims absent from the source. If a point relies purely on an undescribed image, skip it or mention the takeaway in one sentence.

## 2. Element Translation (Bad vs Good)

### YAML Frontmatter, Archive Logs & Obsidian Syntax
- Drop `--- ... ---` frontmatter, archive banners (e.g., `> 2026-10-29 自 00-Inbox/ 整理归档`), and raw tag lists.
- Flatten `[[wikilinks]]` and `[[target|alias]]` to natural inline text using the display alias.
- Turn Obsidian callouts (`> [!warning]`, `> [!tip]`) into spoken cues ("Here is a common pitfall..." / "这里有个容易踩坑的地方...").

### Visual Pointers
- Bad: "As shown in the flowchart below, we can compare both options in the table above and check the code snippet."
- Good: "Let's walk through the execution order step by step, then compare the trade-offs between the two approaches."

### Comparison Tables
- Bad: "Row one, dimension session state, traditional Session is server memory or Redis, stateless JWT is client self-contained token; row two, horizontal scaling..."
- Good: "Compared with traditional Sessions, JWT moves login state from server memory or Redis into a self-contained client token. That makes multi-node scaling effortless and avoids database lookups per request, at the cost of larger tokens and losing instant server-side revocation."

### Code Blocks & Structural Schemas
- Bad: "Define `async def text_to_speech`, parameter `text` colon `str` pipe `None` equals `None`..."
- Good: "This defines an async synthesis tool that accepts either inline text or a local file path to save context, and writes the result to an MP3 file."
- Bad: "A complete JWT is less-than Header greater-than dot less-than Payload greater-than dot less-than Signature greater-than."
- Good: "A JWT joins three Base64URL strings with dots: header, payload, and signature."

### Mermaid Flowcharts & Architecture Diagrams
- Bad: "Node A original array points to Node B input array with arrow rotate 3 times, B points to C left segment ascending..."
- Good: "Rotating a strictly ascending array splits it into two ascending segments with a single drop point in between, and the element right after that drop is the minimum."

### Math, Complexity & Array Examples
- Bad: "Requires O open-paren log n close-paren time, 1 less-than-or-equal n less-than-or-equal 5000, compare nums bracket mid bracket with nums bracket right bracket."
- Good: "The problem requires logarithmic time for up to five thousand elements. Comparing the middle element against the right boundary tells you which half holds the drop point."
- For lists of test cases, verbalize one representative example naturally instead of reading every array aloud.

### Acronyms, Versions & File Paths
- Keep common spoken tech terms natural (`API`, `JWT`, `Redis`, `HTTP`, `SQL`, `JSON`), briefly glossing less common acronyms on first mention.
- Versions: `v2.1.0` -> "version 2.1" / "2点1版本".
- Paths & commands: `~/.config/app.yaml`, `src/utils/auth.ts` -> describe by role ("the user config file", "the auth utility") unless exact path spelling is requested.
- Symbolic connectors: `A / B` -> "A or B"; `A -> B` -> "from A to B" / "which leads to B"; `1 ~ n` -> "one to n".

## 3. Rhythm & Pacing

- **Short sentences:** Aim for 15-25 characters (Chinese) or 12-20 words (English) per sentence; split heavy clauses into two direct sentences.
- **Explicit signposts:** Introduce each major section with a brief spoken transition ("First, let's look at why this matters", "Now for the trade-offs", "To wrap up").
- **Paragraph breathing room:** Separate modules with a blank line so TTS inserts natural breath pauses.
