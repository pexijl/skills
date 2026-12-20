# doc-svg-diagram Core Primitives (`primitives-core.md`)

Reusable, offline-safe SVG 1.1 `<g>` templates and geometry rules for the **Clean Soft Cards** visual system. Always load this file in Step 2 alongside `design-system.md`.

All templates use explicit `{{token}}` placeholders instead of CSS variables so output renders identically across Obsidian, Typora, VS Code, and static viewers. Substitute exact hex values from `references/design-system.md`.

## Placeholder Token Map

| Placeholder | Light | Dark |
| :--- | :--- | :--- |
| `{{canvasBg}}` | `#FFFFFF` | `#141414` |
| `{{canvasBorder}}` | `#D4D4D4` | `#333333` |
| `{{cardFill}}` | `#FFFFFF` | `#1E1E1E` |
| `{{cardBorder}}` | `#CCCCCC` | `#3D3D3D` |
| `{{inkPrimary}}` | `#1A1A1A` | `#F2F2F2` |
| `{{inkSecondary}}` | `#515151` | `#B5B5B5` |
| `{{strokeMuted}}` | `#878787` | `#8C8C8C` |
| `{{mintFill}}` / `{{mintStroke}}` / `{{mintText}}` | `#E1F5EE` / `#0F6E56` / `#085041` | `#16332A` / `#3DA586` / `#A7E3CE` |
| `{{irisFill}}` / `{{irisStroke}}` / `{{irisText}}` | `#EEEDFE` / `#534AB7` / `#3C3489` | `#23213D` / `#837CE0` / `#CECBFA` |
| `{{amberFill}}` / `{{amberStroke}}` / `{{amberText}}` | `#FAEEDA` / `#854F0B` / `#633806` | `#332815` / `#C7933E` / `#F5DCB0` |
| `{{coralFill}}` / `{{coralStroke}}` / `{{coralText}}` | `#FDECEB` / `#B42318` / `#7A271A` | `#3B1D1B` / `#E06C65` / `#F7C6C3` |
| `{{grayFill}}` / `{{grayStroke}}` / `{{grayText}}` | `#EFEFEF` / `#5E5E5E` / `#444444` | `#2B2B2B` / `#7A7A7A` / `#D4D4D4` |

*(Border weight shorthand: `{{bw}}` = `0.5` in light theme, `0.75` in dark theme.)*

---

## Quick Index

| Group | Primitive | Typical Use |
| :--- | :--- | :--- |
| Skeleton | `canvas-defs` | 3 open-chevron arrow markers (`#arrow`, `#arrow-primary`, `#arrow-alert`) |
| Skeleton | `canvas-frame` | Standalone clean rounded canvas (`rx="8"`) |
| Node | `node-compact` | Single-line rounded node (`h=32`, centered baseline) |
| Node | `node-dual` | Two-line node (`h=48`, title + subtitle) |
| Node | `node-external` | Dashed pill (`rx="16"`) for external clients / actors / third-party APIs |
| Node | `node-container` | Dashed grouping container (`rx="8"`, `5 4` dash) + inner label |
| Node | `node-badge` | Standalone numbered step circle (`r=12`) |
| Edge | `arrow-line` | Straight solid / dashed / primary / alert connector |
| Edge | `edge-elbow` | Orthogonal path with **`6px` `Q` rounded corners** bypassing sibling nodes |
| Edge | `edge-label` | Canvas-colored knockout `<rect>` + centered text along straight segment |
| Annotation | `callout` | Anchor dot (`r=2.5`) + fine dashed leader (`4 3`) + short label |
| Annotation | `legend-swatch` | `12x12 rx="2"` category color swatch + label |

---

## 1. Canvas Skeleton

### `canvas-defs`
```xml
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 2 1 L 8 5 L 2 9" fill="none" stroke="{{strokeMuted}}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
  </marker>
  <marker id="arrow-primary" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 2 1 L 8 5 L 2 9" fill="none" stroke="{{mintStroke}}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
  </marker>
  <marker id="arrow-alert" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 2 1 L 8 5 L 2 9" fill="none" stroke="{{coralStroke}}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
  </marker>
</defs>
```

### `canvas-frame`
```xml
<rect x="0.5" y="0.5" width="{{W-1}}" height="{{H-1}}" rx="8" fill="{{canvasBg}}" stroke="{{canvasBorder}}" stroke-width="{{bw}}" />
```

---

## 2. Core Nodes

### `node-compact` (Single-Line Node)
Geometry: Standard height `32px`, `rx="6"`. Use `dominant-baseline="central"` at `y + 16`.

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="32" rx="6" fill="{{fill}}" stroke="{{stroke}}" stroke-width="{{bw}}" />
  <text x="{{x+w/2}}" y="{{y+16}}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{text}}" stroke="none">{{title}}</text>
</g>
```

### `node-dual` (Two-Line Node)
Geometry: Standard height `48px`, `rx="6"`. Title at `y + 17`, subtitle at `y + 34`.

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="48" rx="6" fill="{{fill}}" stroke="{{stroke}}" stroke-width="{{bw}}" />
  <text x="{{x+w/2}}" y="{{y+17}}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{titleColor}}" stroke="none">{{title}}</text>
  <text x="{{x+w/2}}" y="{{y+34}}" font-size="12" font-weight="400" text-anchor="middle" dominant-baseline="central" fill="{{subColor}}" stroke="none">{{subtitle}}</text>
</g>
```

### `node-external` (External Actor / Client Pill)
Visually distinguishes external users, browsers, or third-party systems from internal service cards using a dashed pill (`rx="16"`, `h=32`).

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="32" rx="16" fill="{{cardFill}}" stroke="{{strokeMuted}}" stroke-width="1" stroke-dasharray="4 3" />
  <text x="{{x+w/2}}" y="{{y+16}}" font-size="13" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{inkPrimary}}" stroke="none">{{title}}</text>
</g>
```

### `node-container` (Dashed Grouping Zone)
```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="{{h}}" rx="8" fill="none" stroke="{{strokeMuted}}" stroke-width="1" stroke-dasharray="5 4" />
  <text x="{{x+10}}" y="{{y+15}}" font-size="12" fill="{{inkSecondary}}" stroke="none">{{label}}</text>
</g>
```

### `node-badge` (Standalone Step Number Badge)
```xml
<g id="{{id}}">
  <circle cx="{{cx}}" cy="{{cy}}" r="12" fill="{{amberFill}}" stroke="{{amberStroke}}" stroke-width="{{bw}}" />
  <text x="{{cx}}" y="{{cy}}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{amberText}}" stroke="none">{{num}}</text>
</g>
```

---

## 3. Connectors, Labels, Callouts, and Legend

### `arrow-line` (Standard / Primary / Alert / Dashed)
```xml
<!-- Primary critical path (Mint) -->
<line x1="{{x1}}" y1="{{y1}}" x2="{{x2}}" y2="{{y2}}" stroke="{{mintStroke}}" stroke-width="1.75" marker-end="url(#arrow-primary)" />

<!-- Standard path (Neutral) -->
<line x1="{{x1}}" y1="{{y1}}" x2="{{x2}}" y2="{{y2}}" stroke="{{strokeMuted}}" stroke-width="1.5" marker-end="url(#arrow)" />

<!-- Alert / Retry / Error path (Coral, dashed) -->
<line x1="{{x1}}" y1="{{y1}}" x2="{{x2}}" y2="{{y2}}" stroke="{{coralStroke}}" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#arrow-alert)" />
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
