# doc-svg-diagram Diagram Archetypes & Selection Table (v1 Freeze)

First pick the diagram pattern from the **Content → Pattern** table below, then assemble primitives strictly from `references/primitives.json` (`L0` 9 items first, adding `L1` 6 items only when needed).

## Content → Pattern Selection Table

| Content Type | Recommended Pattern | Primary Primitives (`L0` + `L1`) |
| :--- | :--- | :--- |
| Request / API / ETL flow | `pipeline` (left-to-right) | `L0`: `Node`, `Arrow`, `Edge Label`, `Badge`, `Container` · `L1`: `Self-loop` (retry) |
| System / microservice overview | `architecture` (tiered) | `L0`: `Container`, `Node` (`shape`/`stack`/`external`), `Arrow`, `Elbow`, `Figure Frame` |
| Before vs. After / A vs. B | `comparison` (2-column split) | `L0`: `Node` (`pill` for Metric), `Container`, `Note / Tip`, `Figure Frame` |
| Job / connection state machine | `lifecycle` (main track + return) | `L0`: `Node` (`pill`), `Arrow`, `Elbow`, `Edge Label` · `L1`: `Status Pill`, `Self-loop` |
| Struct / packet / slice layout | `memory` (contiguous grid) | `L0`: `Arrow`, `Callout`, `Note / Tip` · `L1`: `Byte Cell` (offset + hatch) |
| Multi-service call / SSE stream | `sequence` (vertical timeline) | `L0`: `Container` (loop/alt frame), `Arrow`, `Edge Label` · `L1`: `Actor` |

## 2-Tier Primitive Hierarchy (Synced with `references/primitives.json` · 15 Items)

- **`L0` Core Atoms & Document Framing (9)** — Always load: `node` (incl. `rect`, `pill`/Metric, `diamond`, `cylinder`, `queue`, `external`, `stack`), `container`, `badge`, `arrow` (4 semantics + bidirectional), `elbow`, `edge-label`, `callout`, `figure-frame` (title/caption/source/legend), `note-box`.
- **`L1` Extensions & Domain Packs (6)** — Load as needed: `status-pill`, `self-loop`, `actor`, `swimlane`, `timeline`, `byte-cell`.

## 6 Archetype Recipes

### 1. Request Pipeline (`pipeline`)
- Left-to-right main spine aligned on one horizontal midline.
- Critical path: `inkPrimary` solid (`1.75px`–`2px`, `#arrow-primary`); optional/async path: muted dashed (`5 4`); error/fallback: solid `danger` (`#arrow-danger`) + `!` badge.
- Number key steps with `neutral` `Badge` circles; wrap sub-stages in dashed `Container`.

### 2. Layered Architecture (`architecture`)
- 3 to 4 horizontal tiers or left-to-right columns (`Container` per layer) with uniform `16px`–`24px` inner padding.
- Map roles cleanly: `external` (dashed pill/rect) → `primary` services → `data` stores/replicas (`cylinder` / `stack`).
- Route inter-tier links along spaced orthogonal `Elbow` tracks (`6px` `Q` bends) using multi-slot anchors (`0.25`, `0.5`, `0.75`).

### 3. Side-by-Side Comparison (`comparison`)
- Balanced 2-column split with a vertical dashed center divider.
- Left column (`Before`) stays predominantly `neutral`; Right column (`After`) highlights improvements with `primary`.
- Add 2 to 3 `Node` (`shape="pill"`) metric delta pills along the bottom strip.

### 4. State Machine / Lifecycle (`lifecycle`)
- Horizontal happy path using adaptive-width `Node` (`shape="pill"`) ending in `primary` (`strong`) terminal state.
- Exception states use `danger`; route retries via `Elbow` or `Self-loop` cleanly outside intermediate nodes with concise `Edge Label` triggers.

### 5. Data Structure / Memory Layout (`memory`)
- Contiguous `Byte Cell` grid (or equal-width array slots) with index/offset labels aligned to slot centers.
- Highlight pointer fields with `data` role and edge origin dot (`r=2.5`); mark padding/reserved slots with 45° `hatch` pattern.
- For ring-buffer wrap-around Bezier arcs, route beneath or reserve `>= 80px` clearance above pointer boxes.

### 6. Sequence Diagram (`sequence`)
- Equal-spaced `Actor` header boxes centered strictly on vertical dashed lifelines (`strokeMuted`, `4 3`).
- Place `loop` / `alt` frames (`Container` with muted tint fill) **behind** lifelines, arrows, and labels in SVG painter order.
- Solid arrows for sync calls/pushes; dashed arrows for async returns or streamed chunks.
