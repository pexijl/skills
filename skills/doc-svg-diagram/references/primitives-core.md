# doc-svg-diagram Core Primitives (`primitives-core.md`)

Reusable, offline-safe SVG 1.1 `<g>` templates and geometry rules for the **v1 Freeze · Semantic Role Tokens** system. Always load this file in Step 2 alongside `tokens.json`, `themes.json`, and `design-system.md`.

All templates use explicit `{{token}}` placeholders instead of CSS variables so output renders identically across Obsidian, Typora, VS Code, and static viewers. Substitute exact hex values from `references/themes.json` (WCAG-verified `light` / `dark` palettes).

## Placeholder Token Map

| Placeholder | Light | Dark |
| :--- | :--- | :--- |
| `{{canvasBg}}` | `#FFFFFF` | `#141414` |
| `{{canvasBorder}}` | `#D4D4D4` | `#333333` |
| `{{cardFill}}` | `#FFFFFF` | `#1E1E1E` |
| `{{cardBorder}}` | `#CCCCCC` | `#3D3D3D` |
| `{{inkPrimary}}` | `#1A1A1A` | `#F2F2F2` |
| `{{inkSecondary}}` | `#515151` | `#B5B5B5` |
| `{{strokeMuted}}` | `#767676` | `#8C8C8C` |
| `{{primaryFill}}` / `{{primaryStroke}}` / `{{primaryText}}` | `#E1F5EE` / `#0F6E56` / `#085041` | `#16332A` / `#3DA586` / `#A7E3CE` |
| `{{dataFill}}` / `{{dataStroke}}` / `{{dataText}}` | `#EEEDFE` / `#534AB7` / `#3C3489` | `#23213D` / `#837CE0` / `#CECBFA` |
| `{{decisionFill}}` / `{{decisionStroke}}` / `{{decisionText}}` | `#FAEEDA` / `#854F0B` / `#633806` | `#332815` / `#C7933E` / `#F5DCB0` |
| `{{dangerFill}}` / `{{dangerStroke}}` / `{{dangerText}}` | `#FDECEB` / `#B42318` / `#7A271A` | `#3B1D1B` / `#E06C65` / `#F7C6C3` |
| `{{neutralFill}}` / `{{neutralStroke}}` / `{{neutralText}}` | `#EFEFEF` / `#5E5E5E` / `#3A3A3A` | `#2B2B2B` / `#808080` / `#D4D4D4` |
| `{{statusOkDot}}` / `{{statusWarnDot}}` / `{{statusErrorDot}}` / `{{statusIdleDot}}` | `#15803D` / `#B45309` / `#B91C1C` / `#737373` | `#4ADE80` / `#FBBF24` / `#F87171` / `#A3A3A3` |

*(Border weight shorthand: `{{bw}}` = `0.5` in light theme, `0.75` in dark theme. `muted` emphasis uses solid lines from `themes.json`, never dashed.)*

---

## Quick Index

| Group | Primitive | Typical Use |
| :--- | :--- | :--- |
| Skeleton | `canvas-defs` | 3 open-chevron arrow markers (`#arrow`, `#arrow-primary`, `#arrow-danger`) |
| Skeleton | `canvas-frame` | Standalone clean rounded canvas (`rx="8"`) |
| Node | `node-compact` | Single-line rounded node (`size=S`, `h=44`, `rx="8"`, centered baseline) |
| Node | `node-dual` | Two-line node (`size=M`, `h=56`, `rx="8"`, title + subtitle) |
| Node | `node-eyebrow` | Architecture card with optional `10px` top-left role micro-tag (`GATEWAY`, `SPI`) |
| Node | `node-external` | Dashed pill (`h=44`, `rx="22"`) for external clients / actors / third-party APIs |
| Node | `node-container` | Dashed grouping container (`rx="8"`, `5 4` dash) + inner label |
| Node | `node-badge` | Standalone numbered step circle (`r=12`, `neutral` role) |
| Edge | `arrow-line` | Critical (`inkPrimary`), normal (`strokeMuted`), optional (dashed), danger (solid `danger`) |
| Edge | `edge-elbow` | Orthogonal path with **`6px` `Q` rounded corners** bypassing sibling nodes |
| Edge | `edge-label` | Canvas-colored knockout `<rect>` + centered text along straight segment |
| Annotation | `callout` | Anchor dot (`r=2.5`) + fine dashed leader (`4 3`) + short label |
| Annotation | `legend-swatch` | `12x12 rx="2"` category color swatch + label |
| Document | `figure-frame` | Document-level outer frame: title, caption, optional source |
| Document | `note-box` | Inline callout box (`note` / `tip` / `warning`) with `3px` accent bar |

---

## 1. Canvas Skeleton

### `canvas-defs`
```xml
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 2 1 L 8 5 L 2 9" fill="none" stroke="{{strokeMuted}}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
  </marker>
  <marker id="arrow-primary" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 2 1 L 8 5 L 2 9" fill="none" stroke="{{inkPrimary}}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" />
  </marker>
  <marker id="arrow-danger" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 2 1 L 8 5 L 2 9" fill="none" stroke="{{dangerStroke}}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
  </marker>
</defs>
```

### `canvas-frame`
```xml
<rect x="0.5" y="0.5" width="{{W-1}}" height="{{H-1}}" rx="8" fill="{{canvasBg}}" stroke="{{canvasBorder}}" stroke-width="{{bw}}" />
```

---

## 2. Core Nodes

### `node-compact` (Single-Line Node, Size S)
Geometry: Standard height `44px`, `rx="8"`, `padX=12`. Use `dominant-baseline="central"` at `y + 22`.

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="44" rx="8" fill="{{fill}}" stroke="{{stroke}}" stroke-width="{{bw}}" />
  <text x="{{x+w/2}}" y="{{y+22}}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{text}}" stroke="none">{{title}}</text>
</g>
```

### `node-dual` (Two-Line Node, Size M)
Geometry: Standard height `56px`, `rx="8"`, `padX=12`. Title at `y + 20`, subtitle at `y + 39`.

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="56" rx="8" fill="{{fill}}" stroke="{{stroke}}" stroke-width="{{bw}}" />
  <text x="{{x+w/2}}" y="{{y+20}}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{titleColor}}" stroke="none">{{title}}</text>
  <text x="{{x+w/2}}" y="{{y+39}}" font-size="12" font-weight="400" text-anchor="middle" dominant-baseline="central" fill="{{subColor}}" stroke="none">{{subtitle}}</text>
</g>
```

### `node-eyebrow` (Architecture Card with Optional `10px` Role Tag)
Use on-demand in layered architecture diagrams when scanning component roles (`CALLER`, `CONTROL`, `GATEWAY`, `RESOLVER`, `SPI`) helps readers orient quickly. Height `76px`–`88px`, `rx="8"`, eyebrow pill uses the controlled `10px` micro tier.

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="80" rx="8" fill="{{fill}}" stroke="{{stroke}}" stroke-width="{{bw}}" />
  <rect x="{{x+12}}" y="{{y+10}}" width="{{tagW}}" height="18" rx="4" fill="{{canvasBg}}" stroke="{{stroke}}" stroke-width="0.5" stroke-opacity="0.5" />
  <text x="{{x+12+tagW/2}}" y="{{y+19}}" font-size="10" font-weight="500" letter-spacing="0.4" text-anchor="middle" dominant-baseline="central" fill="{{text}}" stroke="none">{{eyebrow}}</text>
  <text x="{{x+w/2}}" y="{{y+44}}" font-size="14" font-weight="600" text-anchor="middle" dominant-baseline="central" fill="{{inkPrimary}}" stroke="none">{{title}}</text>
  <text x="{{x+w/2}}" y="{{y+64}}" font-size="12" font-weight="400" text-anchor="middle" dominant-baseline="central" fill="{{inkSecondary}}" stroke="none">{{subtitle}}</text>
</g>
```

### `node-external` (External Actor / Client Pill)
Visually distinguishes external users, browsers, or third-party systems from internal service cards using a dashed pill (`h=44`, `rx="22"`).

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="44" rx="22" fill="{{cardFill}}" stroke="{{strokeMuted}}" stroke-width="1" stroke-dasharray="4 3" />
  <text x="{{x+w/2}}" y="{{y+22}}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{inkPrimary}}" stroke="none">{{title}}</text>
</g>
```

### `node-container` (Dashed Grouping Zone)
```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="{{h}}" rx="8" fill="none" stroke="{{strokeMuted}}" stroke-width="1" stroke-dasharray="5 4" />
  <text x="{{x+12}}" y="{{y+16}}" font-size="12" fill="{{inkSecondary}}" stroke="none">{{label}}</text>
</g>
```

### `node-badge` (Standalone Step Number Badge)
Defaults to `neutral` role so `decision` emphasis stays reserved for decisions.

```xml
<g id="{{id}}">
  <circle cx="{{cx}}" cy="{{cy}}" r="12" fill="{{neutralFill}}" stroke="{{neutralStroke}}" stroke-width="{{bw}}" />
  <text x="{{cx}}" y="{{cy}}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{neutralText}}" stroke="none">{{num}}</text>
</g>
```

---

## 3. Connectors, Labels, Callouts, and Legend

### `arrow-line` (Critical / Standard / Optional / Danger)
Dashed lines are **only** for boundary, external, or optional paths. Alert/error/retry paths use **solid** `danger` plus a `!` badge or label.

```xml
<!-- Primary critical path (inkPrimary, solid) -->
<line x1="{{x1}}" y1="{{y1}}" x2="{{x2}}" y2="{{y2}}" stroke="{{inkPrimary}}" stroke-width="1.75" marker-end="url(#arrow-primary)" />

<!-- Standard sync path (strokeMuted, solid) -->
<line x1="{{x1}}" y1="{{y1}}" x2="{{x2}}" y2="{{y2}}" stroke="{{strokeMuted}}" stroke-width="1.5" marker-end="url(#arrow)" />

<!-- Optional / async path (strokeMuted, dashed) -->
<line x1="{{x1}}" y1="{{y1}}" x2="{{x2}}" y2="{{y2}}" stroke="{{strokeMuted}}" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#arrow)" />

<!-- Alert / Error / Retry path (danger, solid) -->
<line x1="{{x1}}" y1="{{y1}}" x2="{{x2}}" y2="{{y2}}" stroke="{{dangerStroke}}" stroke-width="1.5" marker-end="url(#arrow-danger)" />
```

### `edge-elbow` (Rounded `6px` `Q` Orthogonal Bypass)
Always round orthogonal bends with a `6px` quadratic curve (`Q`) and stop `2px` short of the destination border.

```xml
<path d="M {{x1}},{{y1}} L {{x1}},{{y2-6}} Q {{x1}},{{y2}} {{x1+6}},{{y2}} L {{x2-2}},{{y2}}" fill="none" stroke="{{strokeMuted}}" stroke-width="1.5" marker-end="url(#arrow)" />
```

### `edge-label` (Inline Knockout Label)
Center over a straight connector segment (never overlapping a `Q` bend). Size `kw = ceil(estTextWidth + 12)`.

```xml
<g>
  <rect x="{{cx-kw/2}}" y="{{cy-9}}" width="{{kw}}" height="18" fill="{{canvasBg}}" />
  <text x="{{cx}}" y="{{cy}}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{{inkSecondary}}" stroke="none">{{label}}</text>
</g>
```

### `callout` (Leader Line + Note)
```xml
<g id="{{id}}">
  <line x1="{{ax}}" y1="{{ay}}" x2="{{tx}}" y2="{{ty}}" stroke="{{strokeMuted}}" stroke-width="0.5" stroke-dasharray="4 3" />
  <circle cx="{{ax}}" cy="{{ay}}" r="2.5" fill="{{strokeMuted}}" />
  <text x="{{tx+4}}" y="{{ty+4}}" font-size="12" fill="{{inkSecondary}}" stroke="none">{{note}}</text>
</g>
```

### `legend-swatch` (Category Color Key)
```xml
<g>
  <rect x="{{x}}" y="{{y}}" width="12" height="12" rx="2" fill="{{fill}}" stroke="{{stroke}}" stroke-width="{{bw}}" />
  <text x="{{x+20}}" y="{{y+6}}" font-size="12" dominant-baseline="central" fill="{{inkSecondary}}" stroke="none">{{label}}</text>
</g>
```

---

## 4. Document-Level Primitives

### `figure-frame` (Title, Caption, Optional Source)
Wraps the diagram inside an opaque rounded canvas (`rx="8"`, `pad=32`) with a `14px` title header and `12px` bottom caption / source line.

```xml
<g id="{{id}}">
  <rect x="0.5" y="0.5" width="{{W-1}}" height="{{H-1}}" rx="8" fill="{{canvasBg}}" stroke="{{canvasBorder}}" stroke-width="{{bw}}" />
  <text x="32" y="34" font-size="14" font-weight="600" fill="{{inkPrimary}}" stroke="none">{{title}}</text>
  <!-- Diagram content sits inside [32, 52] .. [W-32, H-44] -->
  <text x="32" y="{{H-18}}" font-size="12" fill="{{inkSecondary}}" stroke="none">{{caption}}</text>
  <text x="{{W-32}}" y="{{H-18}}" font-size="12" text-anchor="end" fill="{{inkSecondary}}" stroke="none">{{source}}</text>
</g>
```

### `note-box` (`note` / `tip` / `warning`)
Compact inline documentation callout (`rx="6"`, `barW=3`). Use `neutral` for `note`, `primary` for `tip`, and `danger` (or `decision` for caution) for `warning`.

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="{{h}}" rx="6" fill="{{fill}}" stroke="{{stroke}}" stroke-width="{{bw}}" />
  <rect x="{{x}}" y="{{y}}" width="3" height="{{h}}" rx="1.5" fill="{{stroke}}" />
  <text x="{{x+14}}" y="{{y+h/2}}" font-size="12" dominant-baseline="central" fill="{{text}}" stroke="none">{{text}}</text>
</g>
```
