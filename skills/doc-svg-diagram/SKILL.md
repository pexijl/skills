---
name: doc-svg-diagram
description: Generate clean, modern vector SVG diagrams for technical documentation and local Markdown notes (Obsidian, Typora, VS Code) with a built-in Python static verification and PNG visual self-check loop. Use when the user invokes /doc-svg-diagram, asks to draw or illustrate an architecture, request pipeline, comparison, state machine, or data/memory layout in SVG, or wants to turn technical notes or code into a clean diagram.
---
# doc-svg-diagram

Create clean, rounded-card SVG diagrams with soft semantic category tints and crisp `0.5px` strokes for technical documentation and local Markdown notes, verified through a local Python static check and 2x PNG visual inspection loop.

## When to Use

- The user invokes `/doc-svg-diagram` or asks for an SVG diagram, architecture figure, flow chart, comparison diagram, state machine, or memory/data layout.
- The user provides a Markdown note section, RFC, README, or code snippet and wants an explanatory SVG illustration.
- The user wants to refine, restyle, or switch light/dark theme on an existing documentation SVG.

## Architecture and Extensibility

This skill separates core workflow from reusable visual presets:

- `SKILL.md`: End-to-end drafting, generation, verification, and Markdown insertion workflow.
- `references/tokens.json`: Non-color layout & typography tokens (`fontFamily`, `fontSizes` 14/12, `strokeWidths` 1/1.5/2, `radii` Node=8/Elbow=6, `nodeSizes` S=44/M=56/padX=12, `minSpacing`, `anchorSlots` 25%/50%/75%, `charWidth`).
- `references/themes.json`: Semantic role palettes (`primary` / `data` / `decision` / `danger` / `neutral`) with explicit WCAG-verified `muted` (solid line), `normal`, and `strong` values for both `light` and `dark`, plus independent `status` channel dots (`ok` / `warn` / `error` / `idle`).
- `references/primitives.json`: Frozen v1 single source of truth for the 15-item 3-column catalog (`L0` 9 items incl. `Figure Frame` & `Note / Tip`; `L1` 6 items incl. `Status Pill`, `Self-loop`, `Actor`, `Swimlane`, `Timeline`, `Byte Cell`; `Metric` merged into `Node` `pill` variant) with multi-slot anchors.
- `references/design-system.md`: Role-based color rules, independent status channel, strict dashed/arrow semantics, text-fit formula, and anchor routing rules.
- `references/archetypes.md`: **Content → Pattern** selection table and layout recipes for 6 core technical diagram archetypes (`pipeline`, `architecture`, `comparison`, `lifecycle`, `memory`, `sequence`).
- `scripts/render_specimen.py`: Zero-dependency generator rendering `assets/specimen.svg`, `assets/specimen-dark.svg` (both with `--spec` multi-slot anchor overlay), `assets/matrix.svg`, and `assets/matrix-dark.svg` (5×3 Node matrix + shapes/anchors + Light/Dark + Status swatch table).
- `scripts/verify_svg.py`: Zero-dependency static validator (XML, `viewBox` incl. `<path>`/`<ellipse>`/`<polygon>`/`<polyline>` + `translate()` transforms, `url(#id)`, Liang-Barsky line/curve/Bezier node crossings, node-node overlap, connector-text collision, technical `monospace` whitelist, 2-tier font cap, ≤3 semantic color cap, `--strict`), WCAG 2.1 contrast checker (`--check-tokens`), optional browser `getBBox()` text probe (`--measure-text`), and 2x PNG renderer.
- `scripts/test_verify.py`: Zero-dependency automated regression test suite for all repo assets, WCAG tokens, and negative geometry/collision cases.

To support additional styles in the future, add new preset files under `references/` and route to them in Step 2 without altering the core verification loop.

## Workflow

### Step 1: Output a 5-Line Composition Draft (When Complex)

Before writing SVG code, read the user's request or referenced note/code and distill the essential structure (trim noise to 5–8 core elements):

- **Skip waiting for simple diagrams**: If the diagram has ≤ 5 nodes, follows a single unambiguous archetype, or the user asks to generate immediately, proceed straight to Step 2.
- **Draft & confirm for complex diagrams**: For multi-layer architectures, dense comparisons, or ambiguous requirements, output a concise **≤ 5-line** composition draft first and wait for confirmation:

- **图型 (Archetype)**: Chosen archetype from `references/archetypes.md`.
- **主题 (Theme)**: `light` (default) or `dark`, plus semantic roles (`primary` / `data` / `decision` / `danger` / `neutral`, max 3 active roles per diagram).
- **核心节点 (Nodes)**: Grouped list of key components and containers.
- **视觉重点 (Focal Point)**: The primary component, step badge, or critical path highlighted with `decision` / `primary` role contrast.
- **落盘路径 (Output)**: Target `.svg` path (default `./assets/<slug>.svg`).

### Step 2: Load Design Rules, Primitives, and Archetype Recipe

Read the reference files before drafting SVG coordinates so tokens, geometry, and contrast stay consistent:

- Read `references/tokens.json`, `references/themes.json` & `references/design-system.md` for geometry/typography tokens, WCAG-verified role palettes (`muted` is always solid line, never dashed), strict dashed/arrow rules (`critical` / `normal` / `optional` / `danger`), 2-tier typography (`14px` / `12px`), and text-fit formulas.
- Read `references/primitives.json` & `references/primitives-core.md` (`L0` 9 items incl. `Figure Frame`, `Note / Tip`, and multi-slot anchors `25%`/`50%`/`75%`).
- Read `references/primitives-ext.md` (`L1` 6 items: `Status Pill`, `Self-loop`, `Actor`, `Swimlane`, `Timeline`, `Byte Cell`) **only when needed**.
- Read `references/archetypes.md` to pick the pattern from the Content → Pattern selection table.

### Step 3: Write the SVG File

Generate a self-contained, standards-compliant SVG 1.1 file and save it to the target path (creating `./assets/` if it does not exist). Enforce these craft rules:

- **Soft semantic palette**: Keep backgrounds crisp white (`#FFFFFF`) or charcoal (`#1E1E1E` dark), and assign `primary` / `data` / `decision` / `danger` / `neutral` role tints purposefully by category (pair with a compact `legend-swatch` key when 2+ categories appear).
- **Crisp hairline craft**: Use `0.5px` strokes (`0.75px` in dark mode) for cards and nodes, `1px` dashed (`5 4`) for containers, `1.5px`–`1.75px` for connectors (`#arrow` / `#arrow-primary` / `#arrow-danger` with `6px` `Q` rounded elbows; dashed lines are **only** for boundary/external/optional, alerts are solid `danger`), and `0.5px` dashed (`4 3`) for callout leader lines.
- **Unified typography**: Use the single offline sans-serif stack from `references/design-system.md` across all Chinese and English text (`14px` title / `12px` body, plus optional `10px` micro strictly for uppercase node eyebrow tags; `monospace` is allowed only for whitelisted technical literals such as IP/port, `0x` offsets, CLI flags, and API paths).
- **Reader-facing copy & step labels**: Never put internal token/skill names (like `doc-svg-diagram`, `预览版`, or `（primary）` / `(data)`) in visible diagram text. On main flows, prefer concise `1. Parse` / `2. Cache` action labels on `edge-label` over bare numbered badges.
- **Standalone canvas**: Always draw the outer rounded canvas (`rx="8"`) so the SVG remains legible in both light and dark local Markdown themes (omit only if the user explicitly requests a transparent background).
- **Editable metadata comment**: Add a brief top XML comment summarizing nodes, edges, categories, and theme so future edits do not require reverse-engineering coordinates.

### Step 4: Run Python Static Check and 2x PNG Visual Self-Check

Execute the bundled zero-dependency Python script against the saved SVG:

```bash
python3 scripts/verify_svg.py <path/to/diagram.svg>
```

1. **Fix all static Errors immediately**: XML syntax issues, missing/invalid `viewBox`, undefined `url(#id)` references, or out-of-bounds geometry must be resolved before visual inspection.
2. **Inspect the rendered 2x PNG**: Open the temporary PNG path printed by `PNG_PATH=...` and verify four items:
   - Text clearance: No clipped, crowded, or tofu-rendered Chinese/English characters.
   - Connector hygiene: No lines or arrowheads crossing text labels or unrelated cards.
   - Visual balance: Even outer margins, crisp alignment, clear hierarchy.
   - Theme contrast: In `dark` mode, canvas, cards, and semantic tints remain distinctly separated.
3. **Exit on verification pass**: Stop refining as soon as static checks show `errors=0` and the PNG passes all 4 visual checks (cap at 3 rounds as a safety guard against infinite loops).
4. **Controlled archetype exceptions**: When justified (e.g., IP/port/memory literals needing `monospace`, security/matrix figures needing > 3 semantic fills, or dense specs needing a 3rd label size), document the exception briefly in the top XML comment instead of forcing awkward layout compromises.
5. **Clean up temporary PNG**: Remove the temporary PNG once verification passes (pass `--cleanup <png_path>` or delete it directly) so only the clean `.svg` remains.

### Step 5: Deliver Output and Markdown Embed

- Return the saved `.svg` path and a ready-to-paste Markdown image link: `![图标题](./assets/<slug>.svg)`.
- If the user named a target `.md` note, offer or insert the embed directly beneath the relevant section.

## Gotchas

- **CJK width underestimation**: Chinese characters measure roughly `1.0 * fontSize` while Latin characters measure `0.58 * fontSize`. Always size containers using the formula in `references/design-system.md` with at least `12px` horizontal padding on each side (`padX: 12` in `tokens.json`).
- **Vertical centering**: Use `dominant-baseline="central"` inside rounded boxes, circles, and legend swatch labels so Chinese and English share exact midline alignment.
- **Missing renderer fallback**: If no local browser (`msedge`/`chrome`/`chromium`), `resvg`, or `cairosvg` is available, `verify_svg.py` still completes static validation and reports `RENDER_SKIPPED`. Inform the user briefly and rely on strict static checks.
- **Dual-theme transparent SVG trap**: `@media (prefers-color-scheme: dark)` follows the OS theme rather than the viewer's page background, so transparent SVGs can render white text on a white page when OS is dark. Default to opaque rounded-canvas `light`/`dark` static files; use transparent `prefers-color-scheme` only when explicitly requested.
- **Technical monospace exception**: Prefer the unified sans-serif stack, but allow `monospace` for IP addresses, ports, memory offsets, or CLI literals when requested.
- **Curved wrap-around clearance**: `verify_svg.py` now parses and checks `<path>` `Q`/`C`/`S`/`T` Bezier crossings and `translate()` transforms automatically; still reserve `>= 80px` clearance (or route beneath) when looping over top-mounted pointer labels like `write_idx` for visual breathing room.
