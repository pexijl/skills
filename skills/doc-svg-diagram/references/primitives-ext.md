# doc-svg-diagram Extended Primitives (`primitives-ext.md`)

On-demand SVG 1.1 `<g>` templates for specialized diagram elements beyond `primitives-core.md`. Load this file in Step 2 only when your diagram needs queues, storage cylinders, status pills, replica stacks, decision diamonds, bidirectional arrows, metric pills, swimlanes, timelines, or memory/byte layouts.

Uses the exact same semantic-role `{{token}}` placeholders defined in `references/primitives-core.md` and `references/themes.json`. All `<text>` elements strictly stay on the two-tier `14px` / `12px` typography scale.

## Quick Index

| Primitive | Typical Use |
| :--- | :--- |
| `node-queue` | `primary`-role buffered queue / stream card with 3 stepped vertical bars |
| `node-storage` | Database / object storage cylinder (`data` role) with subtle mid-tier curve |
| `node-status-pill` | Independent status channel: **neutral capsule** (`h=22`, `rx="11"`) + colored dot |
| `node-replica-stack` | Offset stacked cards representing N replicas / stateless cluster |
| `node-decision` | Conditional branch / router diamond (`decision` role) |
| `edge-bidirectional` | Full-duplex sync / RPC / replication connector |
| `node-metric` | Compact KPI / before-vs-after delta pill (`rx="16"`) |
| `layout-swimlane` | Horizontal lane header + track divider for cross-actor flows |
| `layout-timeline` | Horizontal axis with alternating above/below `neutral` milestone stems |
| `pattern-hatch` | Subtle 45° hatch fill for padding / reserved slots |
| `node-byte-cell` | Contiguous struct / packet field cell (`data` role) with `0x00` offset tick & pointer dot |
| `annotation-bracket` | Horizontal span bracket labeling array or field ranges |
| `edge-self-loop` | Retry / self-transition loop arrow (`bendR=6`, `right` or `top` side) |
| `node-actor` | Sequence diagram actor header box (`h=30`, `rx="6"`) + dashed vertical lifeline |

---

## 1. Queue, Storage, Status Pill, and Replica Stack

### `node-queue`
Uses the `primary` role fill (`{{primaryFill}}`), `rx="8"`, with 3 stepped vertical bars on the left.

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="{{h}}" rx="8" fill="{{primaryFill}}" stroke="{{primaryStroke}}" stroke-width="{{bw}}" />
  <rect x="{{x+8}}" y="{{y+8}}" width="2" height="{{h-16}}" fill="{{primaryStroke}}" fill-opacity="1" />
  <rect x="{{x+13}}" y="{{y+8}}" width="2" height="{{h-16}}" fill="{{primaryStroke}}" fill-opacity="0.6" />
  <rect x="{{x+18}}" y="{{y+8}}" width="2" height="{{h-16}}" fill="{{primaryStroke}}" fill-opacity="0.3" />
  <text x="{{x+(w+20)/2}}" y="{{y+h/2}}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{primaryText}}" stroke="none">{{title}}</text>
</g>
```

### `node-storage`
Refined cylinder proportions (`data` role) with a subtle middle tier arc (`stroke-opacity="0.35"`) to read immediately as a database/disk stack.

```xml
<g id="{{id}}">
  <path d="M {{cx-rx}} {{cy}} L {{cx-rx}} {{cy+bodyH}} A {{rx}} {{ry}} 0 0 0 {{cx+rx}} {{cy+bodyH}} L {{cx+rx}} {{cy}} Z" fill="{{cardFill}}" stroke="{{dataStroke}}" stroke-width="{{bw}}" />
  <path d="M {{cx-rx}} {{cy+bodyH*0.48}} A {{rx}} {{ry}} 0 0 0 {{cx+rx}} {{cy+bodyH*0.48}}" fill="none" stroke="{{dataStroke}}" stroke-width="{{bw}}" stroke-opacity="0.35" />
  <ellipse cx="{{cx}}" cy="{{cy}}" rx="{{rx}}" ry="{{ry}}" fill="{{dataFill}}" stroke="{{dataStroke}}" stroke-width="{{bw}}" />
  <text x="{{cx}}" y="{{cy+bodyH*0.65}}" font-size="12" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{dataText}}" stroke="none">{{label}}</text>
</g>
```

### `node-status-pill`
Independent status channel: always a **neutral capsule** (`h=22`, `rx="11"`) pairing a `3px` status dot (`status.ok` / `status.warn` / `status.error` / `status.idle` from `themes.json`) so runtime health never collides with service roles.

```xml
<!-- Healthy / Running -->
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="22" rx="11" fill="{{neutralFill}}" stroke="{{neutralStroke}}" stroke-width="{{bw}}" />
  <circle cx="{{x+11}}" cy="{{y+11}}" r="3" fill="{{statusOkDot}}" />
  <text x="{{x+19}}" y="{{y+11}}" font-size="12" font-weight="500" dominant-baseline="central" fill="{{neutralText}}" stroke="none">{{label}}</text>
</g>

<!-- Error / Failed -->
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="22" rx="11" fill="{{neutralFill}}" stroke="{{neutralStroke}}" stroke-width="{{bw}}" />
  <circle cx="{{x+11}}" cy="{{y+11}}" r="3" fill="{{statusErrorDot}}" />
  <text x="{{x+19}}" y="{{y+11}}" font-size="12" font-weight="500" dominant-baseline="central" fill="{{neutralText}}" stroke="none">{{label}}</text>
</g>
```

### `node-replica-stack`
Two subtle offset backplates (`+6, -6` and `+3, -3`) behind a standard card (`rx="8"`) convey multiple stateless replicas or worker pods. Attach connectors strictly to the **front card**.

```xml
<g id="{{id}}">
  <rect x="{{x+6}}" y="{{y-6}}" width="{{w}}" height="{{h}}" rx="8" fill="{{cardFill}}" stroke="{{dataStroke}}" stroke-width="{{bw}}" stroke-opacity="0.45" />
  <rect x="{{x+3}}" y="{{y-3}}" width="{{w}}" height="{{h}}" rx="8" fill="{{cardFill}}" stroke="{{dataStroke}}" stroke-width="{{bw}}" stroke-opacity="0.7" />
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="{{h}}" rx="8" fill="{{dataFill}}" stroke="{{dataStroke}}" stroke-width="{{bw}}" />
  <text x="{{x+w/2}}" y="{{y+h/2}}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{dataText}}" stroke="none">{{label}}</text>
</g>
```

---

## 2. Branching, Bidirectional Edges, and Metrics

### `node-decision`
```xml
<g id="{{id}}">
  <polygon points="{{cx}},{{cy-ry}} {{cx+rx}},{{cy}} {{cx}},{{cy+ry}} {{cx-rx}},{{cy}}" fill="{{decisionFill}}" stroke="{{decisionStroke}}" stroke-width="{{bw}}" />
  <text x="{{cx}}" y="{{cy}}" font-size="12" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{decisionText}}" stroke="none">{{label}}</text>
</g>
```

### `edge-bidirectional`
```xml
<line x1="{{x1}}" y1="{{y1}}" x2="{{x2}}" y2="{{y2}}" stroke="{{strokeMuted}}" stroke-width="1.5" marker-start="url(#arrow)" marker-end="url(#arrow)" />
```

### `node-metric`
Compact KPI / delta pill (`node` `shape=pill` variant).

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="32" rx="16" fill="{{primaryFill}}" stroke="{{primaryStroke}}" stroke-width="{{bw}}" />
  <text x="{{x+w/2}}" y="{{y+16}}" font-size="12" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{primaryText}}" stroke="none">{{label}}</text>
</g>
```

---

## 3. Swimlanes and Timelines

### `layout-swimlane`
```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="{{h}}" fill="none" stroke="{{canvasBorder}}" stroke-width="{{bw}}" />
  <rect x="{{x}}" y="{{y}}" width="{{headerW}}" height="{{h}}" fill="{{neutralFill}}" stroke="{{canvasBorder}}" stroke-width="{{bw}}" />
  <text x="{{x+headerW/2}}" y="{{y+h/2}}" font-size="12" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{neutralText}}" stroke="none">{{laneName}}</text>
</g>
```

### `layout-timeline` (Alternating Above / Below Stems)
Uses `neutral` ticks and dots so milestones are never confused with `decision` nodes. Alternate short vertical stems (`12px` up on odd ticks, `12px` down on even ticks) so adjacent labels never collide.

```xml
<line x1="{{x1}}" y1="{{axisY}}" x2="{{x2}}" y2="{{axisY}}" stroke="{{strokeMuted}}" stroke-width="1.5" />

<!-- Odd milestone (stem UP) -->
<g>
  <line x1="{{tx}}" y1="{{axisY}}" x2="{{tx}}" y2="{{axisY-12}}" stroke="{{neutralStroke}}" stroke-width="1" />
  <circle cx="{{tx}}" cy="{{axisY}}" r="3.5" fill="{{neutralStroke}}" />
  <text x="{{tx}}" y="{{axisY-18}}" font-size="12" font-weight="500" text-anchor="middle" fill="{{inkPrimary}}" stroke="none">{{label}}</text>
</g>

<!-- Even milestone (stem DOWN) -->
<g>
  <line x1="{{tx}}" y1="{{axisY}}" x2="{{tx}}" y2="{{axisY+12}}" stroke="{{neutralStroke}}" stroke-width="1" />
  <circle cx="{{tx}}" cy="{{axisY}}" r="3.5" fill="{{neutralStroke}}" />
  <text x="{{tx}}" y="{{axisY+24}}" font-size="12" font-weight="500" text-anchor="middle" fill="{{inkPrimary}}" stroke="none">{{label}}</text>
</g>
```

---

## 4. Data Structure and Memory Layout

### `pattern-hatch` (Place inside `<defs>`)
```xml
<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <line x1="0" y1="0" x2="0" y2="6" stroke="{{cardBorder}}" stroke-width="1" />
</pattern>
```

### `node-byte-cell` (With Outside Offset & Pointer Origin Dot)
Uses `data` role for pointer fields so `decision` emphasis stays unambiguous.

```xml
<g id="{{id}}">
  <text x="{{x-8}}" y="{{y+h/2}}" font-size="12" text-anchor="end" dominant-baseline="central" fill="{{inkSecondary}}" stroke="none">{{offset}}</text>
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="{{h}}" rx="{{rx}}" fill="{{dataFill}}" stroke="{{dataStroke}}" stroke-width="{{bw}}" />
  <text x="{{x+w/2}}" y="{{y+h/2}}" font-size="12" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{dataText}}" stroke="none">{{field}}</text>
  <!-- Optional pointer origin dot on right edge -->
  <circle cx="{{x+w}}" cy="{{y+h/2}}" r="2.5" fill="{{dataStroke}}" />
</g>
```

### `annotation-bracket`
```xml
<g>
  <line x1="{{x1}}" y1="{{y}}" x2="{{x2}}" y2="{{y}}" stroke="{{inkPrimary}}" stroke-width="1" />
  <line x1="{{x1}}" y1="{{y-4}}" x2="{{x1}}" y2="{{y+4}}" stroke="{{inkPrimary}}" stroke-width="1" />
  <line x1="{{x2}}" y1="{{y-4}}" x2="{{x2}}" y2="{{y+4}}" stroke="{{inkPrimary}}" stroke-width="1" />
  <text x="{{(x1+x2)/2}}" y="{{y+18}}" font-size="12" text-anchor="middle" fill="{{inkSecondary}}" stroke="none">{{label}}</text>
</g>
```

---

## 5. Self-Loops and Sequence Actors

### `edge-self-loop` (Retry / Loopback Arrow)
Attach to two distinct anchor slots on the same edge (`slot-a`, `slot-b`), rounding all bends with `6px` `Q` curves. Use `{{strokeMuted}}` for normal loops or solid `{{dangerStroke}}` + `#arrow-danger` for error retries.

```xml
<!-- Right-side self-loop (from y1 to y2 at xEdge, looping out by loopW) -->
<g id="{{id}}">
  <path d="M {{xEdge}},{{y1}} L {{xEdge+loopW-6}},{{y1}} Q {{xEdge+loopW}},{{y1}} {{xEdge+loopW}},{{y1+6}} L {{xEdge+loopW}},{{y2-6}} Q {{xEdge+loopW}},{{y2}} {{xEdge+loopW-6}},{{y2}} L {{xEdge+2}},{{y2}}" fill="none" stroke="{{strokeMuted}}" stroke-width="1.5" marker-end="url(#arrow)" />
  <text x="{{xEdge+loopW+8}}" y="{{(y1+y2)/2}}" font-size="12" dominant-baseline="central" fill="{{inkSecondary}}" stroke="none">{{label}}</text>
</g>
```

### `node-actor` (Sequence Header + Lifeline)
Center the dashed vertical lifeline strictly at `x + w/2`.

```xml
<g id="{{id}}">
  <rect x="{{x}}" y="{{y}}" width="{{w}}" height="30" rx="6" fill="{{fill}}" stroke="{{stroke}}" stroke-width="{{bw}}" />
  <text x="{{x+w/2}}" y="{{y+15}}" font-size="12" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{{text}}" stroke="none">{{label}}</text>
  <line x1="{{x+w/2}}" y1="{{y+30}}" x2="{{x+w/2}}" y2="{{lifelineBottomY}}" stroke="{{strokeMuted}}" stroke-width="1" stroke-dasharray="4 3" />
</g>
```
