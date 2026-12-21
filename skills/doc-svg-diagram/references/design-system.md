# doc-svg-diagram Design System (v1 Freeze · Semantic Role Tokens)

Single source of truth lives in `references/tokens.json` (geometry, typography, spacing, anchor slots), `references/themes.json` (WCAG-verified light/dark color palettes & `status` dots), and `references/primitives.json` (15-item 3-column catalog). This document summarizes the rules humans and agents follow.

## 1. Semantic Role Colors (Not Color Names)

Always assign colors by **semantic role** so themes (`light`, `dark`, future blueprints) swap cleanly without rewriting diagram logic:

| Role | Light (`fill` / `stroke` / `text`) | Dark (`fill` / `stroke` / `text`) | Default Usage |
| :--- | :--- | :--- | :--- |
| `primary` | `#E1F5EE` / `#0F6E56` / `#085041` | `#16332A` / `#3DA586` / `#A7E3CE` | Services, queues, healthy states, KPI gains |
| `data` | `#EEEDFE` / `#534AB7` / `#3C3489` | `#23213D` / `#837CE0` / `#CECBFA` | Data stores, API/dual-line modules, pointers, replicas |
| `decision` | `#FAEEDA` / `#854F0B` / `#633806` | `#332815` / `#C7933E` / `#F5DCB0` | Decisions |
| `danger` | `#FDECEB` / `#B42318` / `#7A271A` | `#3B1D1B` / `#E06C65` / `#F7C6C3` | Errors, alerts, failed states, circuit breakers |
| `neutral` | `#EFEFEF` / `#5E5E5E` / `#3A3A3A` | `#2B2B2B` / `#808080` / `#D4D4D4` | Step badges, generic steps, timeline milestones, swimlane headers, sub-modules |

- **Cap semantic fills at ≤ 3 active roles per diagram** (calibration sheets intentionally display all 5).
- **Avoid color collisions**:
  - `Badge` defaults to `neutral` (never dilute `emphasis`).
  - `Byte Cell` pointer defaults to `data` (never dilute `emphasis`).
  - Critical-path arrows use `inkPrimary` (`#1A1A1A` / `#F2F2F2`), never colliding with `primary` service nodes.

## 2. Strict Line & Arrow Semantics

Never overload dashed lines across unrelated meanings:

| Style | Meaning | Marker |
| :--- | :--- | :--- |
| Solid `inkPrimary` (`1.75px`) | Critical / primary path | `#arrow-primary` |
| Solid `strokeMuted` (`1.5px`) | Standard sync connection | `#arrow` |
| **Dashed** `strokeMuted` (`5 4` / `4 3`) | **Only**: boundary (`Container`), external (`External`), or optional path | `#arrow` |
| Solid `danger` (`1.5px`) + `!` badge/label | Error, alert, failure, retry | `#arrow-danger` |

- Orthogonal elbows always use **`6px` quadratic (`Q`) bends** and end `2px` short of the target anchor.
- Inline edge labels sit over straight segments on a borderless canvas/card knockout `<rect>`.

## 3. Unified `node` Modifiers & Independent Status Channel

- **Unified `node` model**: Instead of proliferating duplicate shapes, compose `node` using `shape` (`rect` | `pill` | `diamond` | `cylinder` | `queue`), `role` (`primary` | `data` | `decision` | `danger` | `neutral`), `emphasis` (`muted` | `normal` | `strong`), `size` (`S=44px` | `M=56px`, `padX=12px`), `external` (dashed pill modifier), and `stack` (offset replica backplates).
- **Emphasis styling**: `muted` (**solid line**, softer WCAG-verified fill/stroke/text from `themes.json` — never dashed) · `normal` (`0.5px` solid) · `strong` (`1.5px` solid, `font-weight="600"`).
- **Timeline ticks**: Use `neutral` strokes/dots, never `decision` amber.
- **Independent Status Channel**: Never confuse service role with runtime status. `status-pill` always renders as a **neutral capsule (`h=22`, `rx="11"`) + colored dot** (`ok`, `warn`, `error`, `idle`).

## 4. Two-Tier Typography (+ Controlled `10px` Micro) & Text-Fit Rule

Enforce **2 standard font sizes** (`14px` / `12px`) on `<text>` across every diagram, plus **1 controlled micro tier (`10px`)** reserved strictly for optional uppercase node eyebrow tags (`GATEWAY`, `RESOLVER`, `SPI`):

- **Title tier (`14px`)**: Diagram title, node titles, badge numbers.
- **Body tier (`12px`)**: Subtitles, edge labels, container captions, callouts, legends, byte offsets.
- **Micro tier (`10px`, optional)**: Uppercase role eyebrow pill inside architecture cards only (never for body prose or edge labels).
- **Single font stack**: `'Inter', 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif`. Exception whitelist: technical literals (IP addresses, ports, memory offsets, CLI flags) may use `monospace` when explicitly requested or needed for alignment.
- **Vertical centering**: Use `dominant-baseline="central"` inside boxes, pills, circles, and legend rows.
- **Reader-facing labels only**: Never leak internal skill/token names into rendered text (no `doc-svg-diagram`, `预览版`, or parenthesized role tokens like `（primary）` / `(data)` in titles or legends).
- **Step labels over bare numbers**: On main flow connectors, prefer concise `序号 + 动作动词` edge labels (e.g. `1. Parse`, `2. Cache`, `3. Route`); use standalone numbered badges (`①`) only in tight spaces with no room for text.
- **Tight knockout boxes**: Size label knockout `<rect>` tightly to `estTextWidth + 12px`–`16px` (`padX=6`–`8`) so container/edge labels never leave wide blank gaps.

### Text-Fit Formula (Prevent Overflow)

Before sizing any box, verify: `estimated_width + 2 * padX <= box_width`.

| Font Size | CJK / Full-width (`1.0×`) | Latin / Digit (`0.58×`) | Space (`0.32×`) | Min Horizontal Pad |
| :--- | :--- | :--- | :--- | :--- |
| `14px` | `14.0px` / char | `8.1px` / char | `4.5px` | `12px` each side (`24px` total) |
| `12px` | `12.0px` / char | `7.0px` / char | `3.8px` | `12px` each side (`24px` total) |

## 5. Anchors & Routing Rule

- **Multi-slot anchors**: `rect` / `queue` / `container` expose 3 slots per edge (`0.25`, `0.5`, `0.75`); `diamond` uses 4 vertices; `cylinder` uses top/bottom ellipse midpoints and side midpoints; `stack` attaches strictly to the **front card**.
- **Hard routing rule**: Connectors (including curved Bezier `<path>` wrap-around arcs) must **never pass through the interior or corners of unrelated nodes**. When a pointer box sits above an array/queue, route wrap-around arcs below or reserve `>= 80px` top clearance.

## 6. Dual-Theme & Transparent Embed Caveat

- `prefers-color-scheme: dark` tracks the **OS theme**, not the hosting page background. A transparent SVG using `@media (prefers-color-scheme: dark)` will turn invisible (white text on white background) when OS dark mode meets a light Markdown preview.
- Default to **opaque rounded-canvas static files** (`light` and/or `dark` variants resolved from `themes.json`). Only emit a transparent `prefers-color-scheme` SVG when the user explicitly requests it or the host guarantees theme parity.
