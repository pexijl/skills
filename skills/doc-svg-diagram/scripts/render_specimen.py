#!/usr/bin/env python3
"""Data-driven specimen & variant matrix renderer for doc-svg-diagram (v1 freeze).

Reads references/tokens.json, references/themes.json, and references/primitives.json:
  - assets/specimen.svg       (3-col zero-orphan 15-item grid, light theme, --spec supported)
  - assets/specimen-dark.svg  (3-col zero-orphan 15-item grid, dark theme, --spec supported)
  - assets/matrix.svg         (Node 5x3 variant matrix + shapes/anchors + Light/Dark + Status table)
  - assets/matrix-dark.svg    (Same matrix rendered in Dark theme)

Usage:
  python3 scripts/render_specimen.py --all --spec
  python3 scripts/render_specimen.py --theme light --spec --out assets/specimen.svg
  python3 scripts/render_specimen.py --matrix --theme dark --out assets/matrix-dark.svg
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "references" / "tokens.json"
THEMES_PATH = ROOT / "references" / "themes.json"
PRIMITIVES_PATH = ROOT / "references" / "primitives.json"

TILE_W = 192
TILE_H = 140
COLS = 3
GUTTER_X = 16
GUTTER_Y = 16
MARGIN_X = 40
CANVAS_W = MARGIN_X * 2 + COLS * TILE_W + (COLS - 1) * GUTTER_X  # 688


def spec_anchors(
    x: float,
    y: float,
    w: float,
    h: float,
    color: str,
    slots: list[float],
    show_dims: bool = False,
) -> str:
    """Draw multi-slot anchor dots (25%/50%/75%) and optional padX=12 / height guides."""
    dots_parts: list[str] = []
    for s in slots:
        r = 2.6 if s == 0.5 else 1.8
        op = "1" if s == 0.5 else "0.7"
        dots_parts.append(f'<circle cx="{x + w * s:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" fill-opacity="{op}" />')
        dots_parts.append(f'<circle cx="{x + w * s:.1f}" cy="{y + h:.1f}" r="{r}" fill="{color}" fill-opacity="{op}" />')
        dots_parts.append(f'<circle cx="{x:.1f}" cy="{y + h * s:.1f}" r="{r}" fill="{color}" fill-opacity="{op}" />')
        dots_parts.append(f'<circle cx="{x + w:.1f}" cy="{y + h * s:.1f}" r="{r}" fill="{color}" fill-opacity="{op}" />')
    dots = "".join(dots_parts)
    if not show_dims:
        return dots
    pad_x = 12
    cy = y + h / 2
    guides = (
        f'<line x1="{x + pad_x}" y1="{y}" x2="{x + pad_x}" y2="{y + h}" stroke="{color}" stroke-width="0.6" stroke-dasharray="2 2" stroke-opacity="0.7" />'
        f'<line x1="{x + w - pad_x}" y1="{y}" x2="{x + w - pad_x}" y2="{y + h}" stroke="{color}" stroke-width="0.6" stroke-dasharray="2 2" stroke-opacity="0.7" />'
        f'<text x="{x + w + 6}" y="{cy}" font-size="12" dominant-baseline="central" fill="{color}" stroke="none">{int(h)}</text>'
    )
    return guides + dots


def draw_preview(
    pid: str,
    x: float,
    y: float,
    t: dict[str, Any],
    tokens: dict[str, Any],
    bw: float,
    spec: bool,
) -> str:
    cx = x + TILE_W / 2
    r = t["roles"]
    pri, dat, dec, dng, neu = r["primary"], r["data"], r["decision"], r["danger"], r["neutral"]
    st = t["status"]
    sc = t["specAccent"]
    slots = tokens["anchorSlots"]["rect"]
    nrx = tokens["radii"]["node"]

    if pid == "node":
        nx, ny, nw, nh = x + 32, y + 22, 118, 56
        overlay = spec_anchors(nx, ny, nw, nh, sc, slots, show_dims=True) if spec else ""
        return (
            f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="{nrx}" fill="{pri["fill"]}" stroke="{pri["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{nx + nw / 2}" y="{ny + 21}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{pri["text"]}" stroke="none">Service</text>'
            f'<text x="{nx + nw / 2}" y="{ny + 40}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{pri["stroke"]}" stroke="none">padX=12</text>'
            f'{overlay}'
        )
    if pid == "container":
        bx, by, bw_box, bh_box = x + 24, y + 18, 144, 66
        overlay = spec_anchors(bx, by, bw_box, bh_box, sc, slots, show_dims=False) if spec else ""
        return (
            f'<rect x="{bx}" y="{by}" width="{bw_box}" height="{bh_box}" rx="{nrx}" fill="none" stroke="{t["strokeMuted"]}" stroke-width="1" stroke-dasharray="5 4" />'
            f'<text x="{bx + 10}" y="{by + 15}" font-size="12" fill="{t["inkSecondary"]}" stroke="none">Region</text>'
            f'<rect x="{bx + 14}" y="{by + 26}" width="52" height="28" rx="4" fill="{neu["fill"]}" stroke="{neu["stroke"]}" stroke-width="{bw}" />'
            f'<rect x="{bx + 78}" y="{by + 26}" width="52" height="28" rx="4" fill="{neu["fill"]}" stroke="{neu["stroke"]}" stroke-width="{bw}" />'
            f'{overlay}'
        )
    if pid == "badge":
        return (
            f'<circle cx="{x + 48}" cy="{y + 50}" r="12" fill="{neu["fill"]}" stroke="{neu["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{x + 48}" y="{y + 50}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{neu["text"]}" stroke="none">1</text>'
            f'<rect x="{x + 68}" y="{y + 28}" width="80" height="44" rx="{nrx}" fill="{neu["fill"]}" stroke="{neu["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{x + 108}" y="{y + 50}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{neu["text"]}" stroke="none">Step</text>'
        )
    if pid == "arrow":
        # 4 named semantic arrows + explicit bidirectional sample
        return (
            f'<line x1="{x + 20}" y1="{y + 18}" x2="{x + 104}" y2="{y + 18}" stroke="{t["inkPrimary"]}" stroke-width="2" marker-end="url(#arrow-primary)" />'
            f'<text x="{x + 114}" y="{y + 18}" font-size="12" dominant-baseline="central" fill="{t["inkPrimary"]}" stroke="none">主路径</text>'
            f'<line x1="{x + 20}" y1="{y + 36}" x2="{x + 104}" y2="{y + 36}" stroke="{t["strokeMuted"]}" stroke-width="1.5" marker-start="url(#arrow)" marker-end="url(#arrow)" />'
            f'<text x="{x + 114}" y="{y + 36}" font-size="12" dominant-baseline="central" fill="{t["inkSecondary"]}" stroke="none">双向常规</text>'
            f'<line x1="{x + 20}" y1="{y + 54}" x2="{x + 104}" y2="{y + 54}" stroke="{t["strokeMuted"]}" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#arrow)" />'
            f'<text x="{x + 114}" y="{y + 54}" font-size="12" dominant-baseline="central" fill="{t["inkSecondary"]}" stroke="none">可选/异步</text>'
            f'<line x1="{x + 20}" y1="{y + 72}" x2="{x + 92}" y2="{y + 72}" stroke="{dng["stroke"]}" stroke-width="1.5" marker-end="url(#arrow-danger)" />'
            f'<circle cx="{x + 104}" cy="{y + 72}" r="6" fill="{dng["fill"]}" stroke="{dng["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{x + 104}" y="{y + 72.5}" font-size="12" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{dng["text"]}" stroke="none">!</text>'
            f'<text x="{x + 114}" y="{y + 72}" font-size="12" dominant-baseline="central" fill="{dng["text"]}" stroke="none">告警</text>'
        )
    if pid == "elbow":
        return (
            f'<rect x="{x + 32}" y="{y + 20}" width="46" height="28" rx="4" fill="{neu["fill"]}" stroke="{neu["stroke"]}" stroke-width="{bw}" />'
            f'<rect x="{x + 114}" y="{y + 56}" width="46" height="28" rx="4" fill="{neu["fill"]}" stroke="{neu["stroke"]}" stroke-width="{bw}" />'
            f'<path d="M {x + 55},{y + 48} L {x + 55},{y + 64} Q {x + 55},{y + 70} {x + 61},{y + 70} L {x + 112},{y + 70}" fill="none" stroke="{t["strokeMuted"]}" stroke-width="1.5" marker-end="url(#arrow)" />'
        )
    if pid == "edge-label":
        return (
            f'<line x1="{x + 28}" y1="{y + 50}" x2="{x + 164}" y2="{y + 50}" stroke="{t["inkPrimary"]}" stroke-width="1.75" marker-end="url(#arrow-primary)" />'
            f'<rect x="{cx - 21}" y="{y + 41}" width="42" height="18" fill="{t["cardFill"]}" />'
            f'<text x="{cx}" y="{y + 50}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{t["inkPrimary"]}" stroke="none">HTTP</text>'
        )
    if pid == "callout":
        return (
            f'<rect x="{x + 32}" y="{y + 46}" width="72" height="34" rx="{nrx}" fill="{pri["fill"]}" stroke="{pri["stroke"]}" stroke-width="{bw}" />'
            f'<line x1="{x + 68}" y1="{y + 46}" x2="{x + 114}" y2="{y + 24}" stroke="{t["strokeMuted"]}" stroke-width="0.5" stroke-dasharray="4 3" />'
            f'<circle cx="{x + 68}" cy="{y + 46}" r="2.5" fill="{t["strokeMuted"]}" />'
            f'<text x="{x + 120}" y="{y + 28}" font-size="12" fill="{t["inkSecondary"]}" stroke="none">说明</text>'
        )
    if pid == "figure-frame":
        fx, fy, fw, fh = x + 22, y + 16, 148, 72
        return (
            f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="6" fill="none" stroke="{t["canvasBorder"]}" stroke-width="1" />'
            f'<text x="{fx + 8}" y="{fy + 13}" font-size="12" font-weight="500" fill="{t["inkPrimary"]}" stroke="none">图 1 · 架构</text>'
            f'<rect x="{fx + 10}" y="{fy + 22}" width="128" height="28" rx="4" fill="{neu["muted"]["fill"]}" stroke="{t["cardBorder"]}" stroke-width="{bw}" />'
            f'<rect x="{fx + 18}" y="{fy + 31}" width="8" height="8" rx="2" fill="{pri["fill"]}" stroke="{pri["stroke"]}" stroke-width="{bw}" />'
            f'<rect x="{fx + 32}" y="{fy + 31}" width="8" height="8" rx="2" fill="{dat["fill"]}" stroke="{dat["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{fx + 8}" y="{fy + 62}" font-size="12" fill="{t["inkSecondary"]}" stroke="none">来源：v1</text>'
        )
    if pid == "note-box":
        nx, ny, nw, nh = x + 26, y + 26, 140, 48
        return (
            f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{dec["muted"]["fill"]}" stroke="{dec["muted"]["stroke"]}" stroke-width="{bw}" />'
            f'<rect x="{nx}" y="{ny}" width="4" height="{nh}" rx="2" fill="{dec["stroke"]}" />'
            f'<text x="{nx + 14}" y="{ny + 17}" font-size="12" font-weight="500" dominant-baseline="central" fill="{dec["text"]}" stroke="none">Tip</text>'
            f'<text x="{nx + 14}" y="{ny + 34}" font-size="12" dominant-baseline="central" fill="{t["inkSecondary"]}" stroke="none">说明提示文本</text>'
        )
    if pid == "status-pill":
        p_ok, p_err, p_warn = st["ok"], st["error"], st["warn"]
        return (
            f'<rect x="{x + 44}" y="{y + 16}" width="104" height="22" rx="11" fill="{neu["fill"]}" stroke="{t["cardBorder"]}" stroke-width="{bw}" />'
            f'<circle cx="{x + 56}" cy="{y + 27}" r="3.2" fill="{p_ok["dot"]}" />'
            f'<text x="{x + 65}" y="{y + 27}" font-size="12" dominant-baseline="central" fill="{t["inkPrimary"]}" stroke="none">{p_ok["label"]}</text>'
            f'<rect x="{x + 44}" y="{y + 42}" width="104" height="22" rx="11" fill="{neu["fill"]}" stroke="{t["cardBorder"]}" stroke-width="{bw}" />'
            f'<circle cx="{x + 56}" cy="{y + 53}" r="3.2" fill="{p_warn["dot"]}" />'
            f'<text x="{x + 65}" y="{y + 53}" font-size="12" dominant-baseline="central" fill="{t["inkPrimary"]}" stroke="none">{p_warn["label"]}</text>'
            f'<rect x="{x + 44}" y="{y + 68}" width="104" height="22" rx="11" fill="{neu["fill"]}" stroke="{t["cardBorder"]}" stroke-width="{bw}" />'
            f'<circle cx="{x + 56}" cy="{y + 79}" r="3.2" fill="{p_err["dot"]}" />'
            f'<text x="{x + 65}" y="{y + 79}" font-size="12" dominant-baseline="central" fill="{t["inkPrimary"]}" stroke="none">{p_err["label"]}</text>'
        )
    if pid == "self-loop":
        bx, by, bw_n, bh_n = x + 42, y + 38, 72, 40
        return (
            f'<rect x="{bx}" y="{by}" width="{bw_n}" height="{bh_n}" rx="{nrx}" fill="{pri["fill"]}" stroke="{pri["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{bx + bw_n / 2}" y="{by + bh_n / 2}" font-size="12" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{pri["text"]}" stroke="none">Retry</text>'
            f'<path d="M {bx + bw_n},{by + 12} L {bx + bw_n + 26},{by + 12} Q {bx + bw_n + 32},{by + 12} {bx + bw_n + 32},{by + 18} L {bx + bw_n + 32},{by + 24} Q {bx + bw_n + 32},{by + 30} {bx + bw_n + 26},{by + 30} L {bx + bw_n + 2},{by + 30}" fill="none" stroke="{t["strokeMuted"]}" stroke-width="1.5" marker-end="url(#arrow)" />'
            f'<text x="{bx + bw_n + 22}" y="{by - 6}" font-size="12" text-anchor="middle" fill="{t["inkSecondary"]}" stroke="none">×3</text>'
        )
    if pid == "actor":
        ax1, ax2 = x + 56, x + 136
        return (
            f'<rect x="{ax1 - 28}" y="{y + 18}" width="56" height="24" rx="6" fill="{neu["fill"]}" stroke="{neu["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{ax1}" y="{y + 30}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{neu["text"]}" stroke="none">A</text>'
            f'<line x1="{ax1}" y1="{y + 42}" x2="{ax1}" y2="{y + 84}" stroke="{t["strokeMuted"]}" stroke-width="1" stroke-dasharray="4 3" />'
            f'<rect x="{ax2 - 28}" y="{y + 18}" width="56" height="24" rx="6" fill="{dat["fill"]}" stroke="{dat["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{ax2}" y="{y + 30}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{dat["text"]}" stroke="none">B</text>'
            f'<line x1="{ax2}" y1="{y + 42}" x2="{ax2}" y2="{y + 84}" stroke="{t["strokeMuted"]}" stroke-width="1" stroke-dasharray="4 3" />'
            f'<line x1="{ax1}" y1="{y + 62}" x2="{ax2 - 2}" y2="{y + 62}" stroke="{t["inkPrimary"]}" stroke-width="1.5" marker-end="url(#arrow-primary)" />'
        )
    if pid == "swimlane":
        return (
            f'<rect x="{x + 24}" y="{y + 28}" width="144" height="44" fill="none" stroke="{t["cardBorder"]}" stroke-width="{bw}" />'
            f'<rect x="{x + 24}" y="{y + 28}" width="34" height="44" fill="{neu["fill"]}" stroke="{t["cardBorder"]}" stroke-width="{bw}" />'
            f'<text x="{x + 41}" y="{y + 50}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{neu["text"]}" stroke="none">层</text>'
            f'<rect x="{x + 70}" y="{y + 38}" width="36" height="24" rx="4" fill="{pri["fill"]}" stroke="{pri["stroke"]}" stroke-width="{bw}" />'
            f'<rect x="{x + 118}" y="{y + 38}" width="36" height="24" rx="4" fill="{dat["fill"]}" stroke="{dat["stroke"]}" stroke-width="{bw}" />'
        )
    if pid == "timeline":
        # Neutral ticks (no longer borrowing amber decision role)
        return (
            f'<line x1="{x + 24}" y1="{y + 52}" x2="{x + 168}" y2="{y + 52}" stroke="{t["strokeMuted"]}" stroke-width="1.5" />'
            f'<line x1="{x + 48}" y1="{y + 52}" x2="{x + 48}" y2="{y + 38}" stroke="{neu["stroke"]}" stroke-width="1" />'
            f'<circle cx="{x + 48}" cy="{y + 52}" r="3.5" fill="{neu["stroke"]}" />'
            f'<text x="{x + 48}" y="{y + 30}" font-size="12" text-anchor="middle" fill="{t["inkSecondary"]}" stroke="none">T0</text>'
            f'<line x1="{cx}" y1="{y + 52}" x2="{cx}" y2="{y + 66}" stroke="{neu["stroke"]}" stroke-width="1" />'
            f'<circle cx="{cx}" cy="{y + 52}" r="3.5" fill="{neu["stroke"]}" />'
            f'<text x="{cx}" y="{y + 80}" font-size="12" text-anchor="middle" fill="{t["inkSecondary"]}" stroke="none">T1</text>'
            f'<line x1="{x + 144}" y1="{y + 52}" x2="{x + 144}" y2="{y + 38}" stroke="{neu["stroke"]}" stroke-width="1" />'
            f'<circle cx="{x + 144}" cy="{y + 52}" r="3.5" fill="{neu["stroke"]}" />'
            f'<text x="{x + 144}" y="{y + 30}" font-size="12" text-anchor="middle" fill="{t["inkSecondary"]}" stroke="none">T2</text>'
        )
    if pid == "byte-cell":
        return (
            f'<text x="{x + 48}" y="{y + 46}" font-size="12" text-anchor="end" dominant-baseline="central" fill="{t["inkSecondary"]}" stroke="none">0x00</text>'
            f'<rect x="{x + 54}" y="{y + 30}" width="52" height="32" rx="0" fill="{dat["fill"]}" stroke="{dat["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{x + 80}" y="{y + 46}" font-size="12" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{dat["text"]}" stroke="none">ptr</text>'
            f'<rect x="{x + 106}" y="{y + 30}" width="52" height="32" rx="0" fill="url(#hatch)" stroke="{t["strokeMuted"]}" stroke-width="{bw}" />'
            f'<text x="{x + 132}" y="{y + 46}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{t["inkSecondary"]}" stroke="none">pad</text>'
            f'<circle cx="{x + 106}" cy="{y + 46}" r="2.5" fill="{dat["stroke"]}" />'
            f'<line x1="{x + 54}" y1="{y + 72}" x2="{x + 106}" y2="{y + 72}" stroke="{t["inkPrimary"]}" stroke-width="1" />'
            f'<line x1="{x + 54}" y1="{y + 69}" x2="{x + 54}" y2="{y + 75}" stroke="{t["inkPrimary"]}" stroke-width="1" />'
            f'<line x1="{x + 106}" y1="{y + 69}" x2="{x + 106}" y2="{y + 75}" stroke="{t["inkPrimary"]}" stroke-width="1" />'
        )
    return ""


def render_specimen(theme_name: str, spec: bool) -> str:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    themes_doc = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    prims_doc = json.loads(PRIMITIVES_PATH.read_text(encoding="utf-8"))
    t = themes_doc["themes"][theme_name]
    bw = t["bw"]
    ff = tokens["fontFamily"]
    dng = t["roles"]["danger"]

    y = 56
    sections_svg: list[str] = []
    for tier in prims_doc["tiers"]:
        tid = tier["id"]
        items = [p for p in prims_doc["primitives"] if p["tier"] == tid]
        sections_svg.append(
            f'  <text x="{MARGIN_X}" y="{y + 14}" font-size="12" font-weight="500" fill="{t["inkPrimary"]}" stroke="none">{tier["title"]}</text>\n'
            f'  <text x="{CANVAS_W - MARGIN_X}" y="{y + 14}" font-size="12" text-anchor="end" fill="{t["inkSecondary"]}" stroke="none">{tier["desc"]}</text>\n'
            f'  <line x1="{MARGIN_X}" y1="{y + 22}" x2="{CANVAS_W - MARGIN_X}" y2="{y + 22}" stroke="{t["canvasBorder"]}" stroke-width="{bw}" />'
        )
        y += 32
        rows = math.ceil(len(items) / COLS)
        for idx, prim in enumerate(items):
            row = idx // COLS
            col = idx % COLS
            tx = MARGIN_X + col * (TILE_W + GUTTER_X)
            ty = y + row * (TILE_H + GUTTER_Y)
            cx = tx + TILE_W / 2
            preview = draw_preview(prim["id"], tx, ty, t, tokens, bw, spec)
            sections_svg.append(
                f'  <g id="tile-{prim["id"]}">\n'
                f'    <rect x="{tx}" y="{ty}" width="{TILE_W}" height="{TILE_H}" rx="8" fill="{t["cardFill"]}" stroke="{t["cardBorder"]}" stroke-width="{bw}" />\n'
                f'    {preview}\n'
                f'    <text x="{cx}" y="{ty + 108}" font-size="14" font-weight="500" text-anchor="middle" fill="{t["inkPrimary"]}" stroke="none">{prim["name"]}</text>\n'
                f'    <text x="{cx}" y="{ty + 126}" font-size="12" text-anchor="middle" fill="{t["inkSecondary"]}" stroke="none">{prim["subtitle"]}</text>\n'
                f'  </g>'
            )
        y += rows * TILE_H + (rows - 1) * GUTTER_Y + 28

    spec_note = " · Spec Overlay" if spec else ""
    canvas_h = y + 8
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<!-- Auto-generated by scripts/render_specimen.py (theme={theme_name}, spec={spec}) -->\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS_W} {canvas_h}" width="{CANVAS_W}" height="{canvas_h}" font-family="{ff}">\n'
        '  <defs>\n'
        '    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 2 1 L 8 5 L 2 9" fill="none" stroke="{t["strokeMuted"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />\n'
        '    </marker>\n'
        '    <marker id="arrow-primary" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 2 1 L 8 5 L 2 9" fill="none" stroke="{t["inkPrimary"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />\n'
        '    </marker>\n'
        '    <marker id="arrow-danger" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 2 1 L 8 5 L 2 9" fill="none" stroke="{dng["stroke"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />\n'
        '    </marker>\n'
        '    <pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">\n'
        f'      <line x1="0" y1="0" x2="0" y2="6" stroke="{t["cardBorder"]}" stroke-width="1" />\n'
        '    </pattern>\n'
        '  </defs>\n'
        f'  <rect x="0.5" y="0.5" width="{CANVAS_W - 1}" height="{canvas_h - 1}" rx="8" fill="{t["canvasBg"]}" stroke="{t["canvasBorder"]}" stroke-width="{bw}" />\n'
        f'  <text x="{MARGIN_X}" y="34" font-size="14" font-weight="500" fill="{t["inkPrimary"]}" stroke="none">doc-svg-diagram 图元校准表 v1（15 项 · 3 列无孤儿格）</text>\n'
        f'  <text x="{CANVAS_W - MARGIN_X}" y="34" font-size="12" text-anchor="end" fill="{t["inkSecondary"]}" stroke="none">Role Tokens · {t["label"]}{spec_note}</text>\n'
        + "\n".join(sections_svg)
        + "\n</svg>\n"
    )


def _anchor_dot(px: float, py: float, color: str) -> str:
    return f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.3" fill="{color}" />'


def render_matrix(theme_name: str = "light") -> str:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    themes_doc = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    t = themes_doc["themes"][theme_name]
    tl = themes_doc["themes"]["light"]
    td = themes_doc["themes"]["dark"]
    ff = tokens["fontFamily"]
    bw = t["bw"]
    sc = t["specAccent"]
    nrx = tokens["radii"]["node"]
    w, h = 760, 816

    parts: list[str] = []
    # Section 1: 5 Roles x 3 Emphasis matrix (solid muted - NO dash!)
    parts.append(
        f'<text x="40" y="72" font-size="12" font-weight="500" fill="{t["inkPrimary"]}" stroke="none">1. Node 变体矩阵（5 Role × 3 Emphasis · muted 为实线淡色）</text>'
        f'<line x1="40" y1="82" x2="720" y2="82" stroke="{t["canvasBorder"]}" stroke-width="{bw}" />'
    )
    col_x = [170, 340, 510]
    for cx, elabel in zip(col_x, ["muted（弱化·实线）", "normal（常规）", "strong（强调）"]):
        parts.append(
            f'<text x="{cx + 70}" y="102" font-size="12" text-anchor="middle" fill="{t["inkSecondary"]}" stroke="none">{elabel}</text>'
        )

    roles_order = ["primary", "data", "decision", "danger", "neutral"]
    for ri, rk in enumerate(roles_order):
        ry = 114 + ri * 54
        rc = t["roles"][rk]
        rm, rs = rc["muted"], rc["strong"]
        parts.append(
            f'<text x="40" y="{ry + 22}" font-size="12" font-weight="500" dominant-baseline="central" fill="{t["inkPrimary"]}" stroke="none">{rk}</text>'
        )
        # muted: solid line, softer fill/stroke/text (WCAG verified)
        parts.append(
            f'<rect x="{col_x[0]}" y="{ry}" width="140" height="44" rx="{nrx}" fill="{rm["fill"]}" stroke="{rm["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{col_x[0] + 70}" y="{ry + 22}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{rm["text"]}" stroke="none">Service</text>'
        )
        # normal
        parts.append(
            f'<rect x="{col_x[1]}" y="{ry}" width="140" height="44" rx="{nrx}" fill="{rc["fill"]}" stroke="{rc["stroke"]}" stroke-width="{bw}" />'
            f'<text x="{col_x[1] + 70}" y="{ry + 22}" font-size="14" font-weight="500" text-anchor="middle" dominant-baseline="central" fill="{rc["text"]}" stroke="none">Service</text>'
        )
        # strong
        parts.append(
            f'<rect x="{col_x[2]}" y="{ry}" width="140" height="44" rx="{nrx}" fill="{rs["fill"]}" stroke="{rs["stroke"]}" stroke-width="1.5" />'
            f'<text x="{col_x[2] + 70}" y="{ry + 22}" font-size="14" font-weight="600" text-anchor="middle" dominant-baseline="central" fill="{rs["text"]}" stroke="none">Service</text>'
        )

    # Section 2: Shapes & Modifiers strip + anchor positions
    sy = 404
    parts.append(
        f'<text x="40" y="{sy}" font-size="12" font-weight="500" fill="{t["inkPrimary"]}" stroke="none">2. Node 形状与修饰符（蓝点为推荐锚点 · stack 吸附前卡）</text>'
        f'<line x1="40" y1="{sy + 10}" x2="720" y2="{sy + 10}" stroke="{t["canvasBorder"]}" stroke-width="{bw}" />'
    )
    pri, dat, dec = t["roles"]["primary"], t["roles"]["data"], t["roles"]["decision"]
    by = sy + 28
    # rect (3-slot demo on top/bottom/side)
    parts.append(
        f'<rect x="40" y="{by}" width="76" height="44" rx="{nrx}" fill="{pri["fill"]}" stroke="{pri["stroke"]}" stroke-width="{bw}" />'
        f'<text x="78" y="{by + 22}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{pri["text"]}" stroke="none">rect</text>'
        + _anchor_dot(59, by, sc) + _anchor_dot(78, by, sc) + _anchor_dot(97, by, sc)
        + _anchor_dot(78, by + 44, sc) + _anchor_dot(40, by + 22, sc) + _anchor_dot(116, by + 22, sc)
    )
    # pill (Metric)
    parts.append(
        f'<rect x="129" y="{by + 6}" width="84" height="32" rx="16" fill="{pri["fill"]}" stroke="{pri["stroke"]}" stroke-width="{bw}" />'
        f'<text x="171" y="{by + 22}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{pri["text"]}" stroke="none">pill/Metric</text>'
        + _anchor_dot(129, by + 22, sc) + _anchor_dot(213, by + 22, sc)
    )
    # diamond (4 vertex anchors)
    parts.append(
        f'<polygon points="266,{by - 2} 308,{by + 22} 266,{by + 46} 224,{by + 22}" fill="{dec["fill"]}" stroke="{dec["stroke"]}" stroke-width="{bw}" />'
        f'<text x="266" y="{by + 22}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{dec["text"]}" stroke="none">diamond</text>'
        + _anchor_dot(266, by - 2, sc) + _anchor_dot(308, by + 22, sc) + _anchor_dot(266, by + 46, sc) + _anchor_dot(224, by + 22, sc)
    )
    # cylinder (top/bottom ellipse mid + side mid)
    parts.append(
        f'<path d="M 326 {by + 8} L 326 {by + 38} A 36 6 0 0 0 398 {by + 38} L 398 {by + 8} Z" fill="{t["cardFill"]}" stroke="{dat["stroke"]}" stroke-width="{bw}" />'
        f'<ellipse cx="362" cy="{by + 8}" rx="36" ry="6" fill="{dat["fill"]}" stroke="{dat["stroke"]}" stroke-width="{bw}" />'
        f'<text x="362" y="{by + 28}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{dat["text"]}" stroke="none">cylinder</text>'
        + _anchor_dot(362, by + 2, sc) + _anchor_dot(362, by + 44, sc) + _anchor_dot(326, by + 23, sc) + _anchor_dot(398, by + 23, sc)
    )
    # queue
    parts.append(
        f'<rect x="416" y="{by}" width="84" height="44" rx="{nrx}" fill="{pri["fill"]}" stroke="{pri["stroke"]}" stroke-width="{bw}" />'
        f'<rect x="424" y="{by + 8}" width="2" height="28" fill="{pri["stroke"]}" />'
        f'<rect x="429" y="{by + 8}" width="2" height="28" fill="{pri["stroke"]}" fill-opacity="0.6" />'
        f'<rect x="434" y="{by + 8}" width="2" height="28" fill="{pri["stroke"]}" fill-opacity="0.3" />'
        f'<text x="467" y="{by + 22}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{pri["text"]}" stroke="none">queue</text>'
        + _anchor_dot(416, by + 22, sc) + _anchor_dot(500, by + 22, sc)
    )
    # external (dashed ONLY for external/boundary/optional)
    parts.append(
        f'<rect x="518" y="{by + 6}" width="86" height="32" rx="16" fill="{t["cardFill"]}" stroke="{t["strokeMuted"]}" stroke-width="1" stroke-dasharray="4 3" />'
        f'<text x="561" y="{by + 22}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{t["inkPrimary"]}" stroke="none">external</text>'
        + _anchor_dot(518, by + 22, sc) + _anchor_dot(604, by + 22, sc)
    )
    # stack (anchors attach to FRONT card)
    parts.append(
        f'<rect x="628" y="{by - 4}" width="86" height="40" rx="6" fill="{t["cardFill"]}" stroke="{dat["stroke"]}" stroke-width="{bw}" stroke-opacity="0.45" />'
        f'<rect x="625" y="{by - 1}" width="86" height="40" rx="6" fill="{t["cardFill"]}" stroke="{dat["stroke"]}" stroke-width="{bw}" stroke-opacity="0.7" />'
        f'<rect x="622" y="{by + 2}" width="86" height="40" rx="6" fill="{dat["fill"]}" stroke="{dat["stroke"]}" stroke-width="{bw}" />'
        f'<text x="665" y="{by + 22}" font-size="12" text-anchor="middle" dominant-baseline="central" fill="{dat["text"]}" stroke="none">stack</text>'
        + _anchor_dot(665, by + 2, sc) + _anchor_dot(665, by + 42, sc) + _anchor_dot(622, by + 22, sc) + _anchor_dot(708, by + 22, sc)
    )

    # Section 3: Light / Dark Role Token Swatch Table + Status Token Strip
    ty = 508
    parts.append(
        f'<text x="40" y="{ty}" font-size="12" font-weight="500" fill="{t["inkPrimary"]}" stroke="none">3. 角色与状态色值对照表（themes.json · 浅色 / 深色）</text>'
        f'<line x1="40" y1="{ty + 10}" x2="720" y2="{ty + 10}" stroke="{t["canvasBorder"]}" stroke-width="{bw}" />'
        f'<text x="40" y="{ty + 30}" font-size="12" fill="{t["inkSecondary"]}" stroke="none">Role</text>'
        f'<text x="150" y="{ty + 30}" font-size="12" fill="{t["inkSecondary"]}" stroke="none">Light (fill / stroke / text)</text>'
        f'<text x="450" y="{ty + 30}" font-size="12" fill="{t["inkSecondary"]}" stroke="none">Dark (fill / stroke / text)</text>'
    )
    for ri, rk in enumerate(roles_order):
        ry = ty + 48 + ri * 32
        lc, dc = tl["roles"][rk], td["roles"][rk]
        parts.append(
            f'<text x="40" y="{ry + 10}" font-size="12" font-weight="500" dominant-baseline="central" fill="{t["inkPrimary"]}" stroke="none">{rk}</text>'
            f'<rect x="150" y="{ry + 2}" width="16" height="16" rx="3" fill="{lc["fill"]}" stroke="{lc["stroke"]}" stroke-width="1" />'
            f'<text x="174" y="{ry + 10}" font-size="12" dominant-baseline="central" fill="{t["inkSecondary"]}" stroke="none">{lc["fill"]} / {lc["stroke"]} / {lc["text"]}</text>'
            f'<rect x="450" y="{ry + 2}" width="16" height="16" rx="3" fill="{dc["fill"]}" stroke="{dc["stroke"]}" stroke-width="1" />'
            f'<text x="474" y="{ry + 10}" font-size="12" dominant-baseline="central" fill="{t["inkSecondary"]}" stroke="none">{dc["fill"]} / {dc["stroke"]} / {dc["text"]}</text>'
        )

    # Status tokens 2x2 grid (ok / warn / error / idle) - plenty of horizontal clearance
    sty = ty + 220
    parts.append(
        f'<line x1="40" y1="{sty - 8}" x2="720" y2="{sty - 8}" stroke="{t["canvasBorder"]}" stroke-width="{bw}" />'
        f'<text x="40" y="{sty + 26}" font-size="12" font-weight="500" dominant-baseline="central" fill="{t["inkPrimary"]}" stroke="none">Status</text>'
    )
    for idx, sk in enumerate(["ok", "warn", "error", "idle"]):
        col, row = idx % 2, idx // 2
        sx = 150 + col * 300
        sy_row = sty + 14 + row * 28
        dot_color = t["status"][sk]["dot"]
        lbl = t["status"][sk]["label"]
        parts.append(
            f'<circle cx="{sx}" cy="{sy_row}" r="4.5" fill="{dot_color}" />'
            f'<text x="{sx + 12}" y="{sy_row}" font-size="12" dominant-baseline="central" fill="{t["inkSecondary"]}" stroke="none">{sk}: {dot_color} ({lbl})</text>'
        )

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<!-- Auto-generated by scripts/render_specimen.py (matrix, theme={theme_name}) -->\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{ff}">\n'
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="{t["canvasBg"]}" stroke="{t["canvasBorder"]}" stroke-width="{bw}" />\n'
        f'  <text x="40" y="36" font-size="14" font-weight="500" fill="{t["inkPrimary"]}" stroke="none">doc-svg-diagram · Node 变体矩阵与令牌对照表（{t["label"]}）</text>\n'
        f'  <text x="720" y="36" font-size="12" text-anchor="end" fill="{t["inkSecondary"]}" stroke="none">v1 Freeze · WCAG Checked</text>\n'
        + "\n  ".join(parts)
        + "\n</svg>\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Render doc-svg-diagram specimen sheets & variant matrices.")
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    parser.add_argument("--spec", action="store_true", help="Show anchor/padX/height spec overlay.")
    parser.add_argument("--matrix", action="store_true", help="Render the Node variant matrix & token swatch table.")
    parser.add_argument("--all", action="store_true", help="Generate specimen.svg, specimen-dark.svg, matrix.svg, and matrix-dark.svg.")
    parser.add_argument("--out", help="Output SVG path.")
    args = parser.parse_args()

    assets_dir = ROOT / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    if args.all:
        (assets_dir / "specimen.svg").write_text(render_specimen("light", args.spec), encoding="utf-8")
        (assets_dir / "specimen-dark.svg").write_text(render_specimen("dark", args.spec), encoding="utf-8")
        (assets_dir / "matrix.svg").write_text(render_matrix("light"), encoding="utf-8")
        (assets_dir / "matrix-dark.svg").write_text(render_matrix("dark"), encoding="utf-8")
        print(f"WROTE={assets_dir / 'specimen.svg'}")
        print(f"WROTE={assets_dir / 'specimen-dark.svg'}")
        print(f"WROTE={assets_dir / 'matrix.svg'}")
        print(f"WROTE={assets_dir / 'matrix-dark.svg'}")
        return 0

    content = render_matrix(args.theme) if args.matrix else render_specimen(args.theme, args.spec)
    out = Path(args.out) if args.out else assets_dir / ("matrix.svg" if args.matrix else f"specimen-{args.theme}.svg")
    out.write_text(content, encoding="utf-8")
    print(f"WROTE={out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
