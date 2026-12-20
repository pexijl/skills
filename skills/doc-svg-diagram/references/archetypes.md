# doc-svg-diagram Diagram Archetypes & Selection Table (v3)

First pick the diagram pattern from the **Content → Pattern** table below, then assemble primitives strictly from `L0` first, adding `L1` and `L2` only when needed.

## Content → Pattern Selection Table

| Content Type | Recommended Pattern | Primary Primitives (`L0` + `L1`/`L2`) |
| :--- | :--- | :--- |
| Request / API / ETL flow | `pipeline` (left-to-right) | `L0`: `Node`, `Arrow`, `Edge Label`, `Badge` · `L1`: `External`, `Queue`, `Storage` |
| System / microservice overview | `architecture` (tiered) | `L0`: `Container`, `Node 双行`, `Arrow` · `L1`: `Storage`, `Queue` · `L2`: `Replica Stack` |
| Before vs. After / A vs. B | `comparison` (2-column split) | `L0`: `Node`, `Container`, `Arrow` · `L2`: `Metric` |
| Job / connection state machine | `lifecycle` (main track + return) | `L0`: `Node`, `Arrow`, `Elbow`, `Edge Label` · `L1`: `Status Pill`, `Decision` |
| Struct / packet / slice layout | `memory` (contiguous grid) | `L0`: `Arrow`, `Callout` · `L2`: `Byte Cell` (with offset + hatch + bracket) |

## 3-Tier Primitive Hierarchy

- **`L0` Core Atoms (9)** — Always load: `node-compact`, `node-dual`, `container`, `badge`, `arrow`, `elbow`, `edge-label`, `callout`, `legend`.
- **`L1` Common Composites (7)** — Load as needed: `external`, `status-pill`, `decision`, `queue`, `storage`, `two-way`, `swimlane`.
- **`L2` Domain Packs (4)** — Load only for specialized diagrams: `replica-stack`, `metric`, `timeline`, `byte-cell`.

## 5 Archetype Recipes

### 1. Request Pipeline (`pipeline`)
- Left-to-right main spine aligned on one horizontal midline.
- Critical path: `inkPrimary` solid (`1.75px`, `#arrow-primary`); optional/async path: muted dashed (`5 4`); error/fallback: solid `danger` (`#arrow-danger`).
- Number key steps with `neutral` `Badge` circles; wrap sub-stages in dashed `Container`.

### 2. Layered Architecture (`architecture`)
- 3 to 4 horizontal tiers (`Container` per layer) with `24px`–`32px` gaps.
- Map roles cleanly: `External` (dashed pill) → `primary` services → `data` stores/replicas (`Replica Stack` / `Storage`).
- Route inter-tier links along vertical orthogonal bus bars to avoid crossing nodes.

### 3. Side-by-Side Comparison (`comparison`)
- Balanced 2-column split with a vertical dashed center divider.
- Left column (`Before`) stays predominantly `neutral`; Right column (`After`) highlights improvements with `primary`.
- Add 2 to 3 `Metric` delta pills along the bottom strip.

### 4. State Machine / Lifecycle (`lifecycle`)
- Horizontal happy path from initial dot (`r=5`) through active/focal state (`emphasis`) to terminal `Status Pill` (`primary` ok / `danger` failed).
- Route retries or resets above/below using `Elbow` (`6px` `Q` bends) with concise `Edge Label` triggers.

### 5. Data Structure / Memory Layout (`memory`)
- Contiguous `Byte Cell` grid with `0x00` offset ticks `8px` outside the left edge.
- Highlight pointer fields with `data` role and an edge origin dot (`r=2.5`); mark reserved/padding slots with 45° `hatch` pattern.
