#!/usr/bin/env python3
"""Zero-dependency SVG static verifier and 2x PNG renderer for doc-svg-diagram.

Checks (Errors):
  - UTF-8 / XML syntax validity, root <svg>, valid viewBox
  - Undefined url(#id) references
  - Elements extending outside viewBox: <rect>, <circle>, <ellipse>, <polygon>,
    <polyline>, <path>, <line>, <text> (with stroke-width/2, text-anchor, and
    nested <g transform="translate(tx, ty)"> offset propagation)

Lint Checks (Warnings by default; promoted to Errors with --strict):
  - Non-technical monospace font mixing (whitelists IP/port, 0x offsets, CLI flags, API paths)
  - Text crowding/overflow inside smallest enclosing non-canvas rect (plus --measure-text getBBox())
  - Connector crossing interior of unrelated node <rect> (Liang-Barsky across line/polyline/path M,L,H,V,Q,C,S,T,A,Z)
  - Node-node significant overlap (ignores nesting and small-offset stack backplates)
  - Connector-text collision (ignores labels on borderless knockout rects)
  - More than 2 distinct font sizes on <text>
  - More than 3 distinct saturated semantic fill colors in a single diagram

Usage:
  python3 scripts/verify_svg.py path/to/diagram.svg
  python3 scripts/verify_svg.py path/to/diagram.svg --strict
  python3 scripts/verify_svg.py path/to/diagram.svg --no-render --measure-text
  python3 scripts/verify_svg.py --check-tokens
  python3 scripts/verify_svg.py --cleanup /tmp/doc_svg_diagram_preview_xxx.png
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


URL_REF_RE = re.compile(r"url\(\s*#([^)\s]+)\s*\)")
MONO_FONT_RE = re.compile(
    r"(monospace|courier|consolas|jetbrains\s*mono|fira\s*code|sf\s*mono|menlo)",
    re.IGNORECASE,
)
HEX_COLOR_RE = re.compile(r"^#([0-9a-fA-F]{6})$")


def local_tag(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def parse_float(val: str | None) -> float | None:
    if val is None:
        return None
    s = val.strip().lower()
    if s.endswith("px"):
        s = s[:-2]
    try:
        return float(s)
    except ValueError:
        return None


def is_saturated_hex(color: str | None) -> bool:
    """Return True if color is a non-grayscale chromatic #RRGGBB hex value."""
    if not color:
        return False
    m = HEX_COLOR_RE.match(color.strip())
    if not m:
        return False
    h = m.group(1)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (max(r, g, b) - min(r, g, b)) >= 14


def estimate_text_width(text: str, font_size: float) -> float:
    width = 0.0
    for ch in text:
        code = ord(ch)
        if (
            0x2E80 <= code <= 0x9FFF
            or 0xAC00 <= code <= 0xD7AF
            or 0xF900 <= code <= 0xFAFF
            or 0xFF00 <= code <= 0xFFEF
        ):
            width += 1.0 * font_size
        elif ch.isspace():
            width += 0.32 * font_size
        else:
            width += 0.58 * font_size
    return width


PATH_TOKEN_RE = re.compile(r"[MmLlHhVvQqCcSsTtAaZz]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?")
POINTS_NUM_RE = re.compile(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?")
TRANSLATE_RE = re.compile(r"translate\(\s*([-+]?\d*\.?\d+)(?:[\s,]+([-+]?\d*\.?\d+))?\s*\)")
TECH_LITERAL_RE = re.compile(
    r"^(?:\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?|localhost(?::\d+)?|0x[0-9a-fA-F]+|--?[a-zA-Z0-9_-]+|/[a-zA-Z0-9._:/-]+)$"
)
INTERNAL_LEAK_RE = re.compile(
    r"(doc-svg-diagram|预览版|[（(]\s*(?:primary|data|decision|danger|neutral)\s*[)）])",
    re.IGNORECASE,
)


def _parse_translate(transform: str | None) -> tuple[float, float]:
    if not transform:
        return 0.0, 0.0
    dx, dy = 0.0, 0.0
    for m in TRANSLATE_RE.finditer(transform):
        dx += float(m.group(1))
        dy += float(m.group(2)) if m.group(2) is not None else 0.0
    return dx, dy


def iter_visible(root: ET.Element):
    """Yield (element, tx, ty) excluding <defs>/<style> subtrees, propagating translate()."""
    stack: list[tuple[ET.Element, float, float]] = [(root, 0.0, 0.0)]
    while stack:
        el, px, py = stack.pop()
        tag = local_tag(el.tag)
        if tag in ("defs", "style", "title", "desc"):
            continue
        dx, dy = _parse_translate(el.attrib.get("transform"))
        tx, ty = px + dx, py + dy
        yield el, tx, ty
        for child in reversed(list(el)):
            stack.append((child, tx, ty))


def parse_points_attr(points_raw: str | None) -> list[tuple[float, float]]:
    if not points_raw:
        return []
    nums = [float(n) for n in POINTS_NUM_RE.findall(points_raw)]
    return [(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]


def parse_path_segments(d: str) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Parse SVG path d attribute into line segments (sampling Q, T, C, S curves)."""
    tokens = PATH_TOKEN_RE.findall(d or "")
    segs: list[tuple[tuple[float, float], tuple[float, float]]] = []
    i = 0
    cmd = ""
    prev_cmd = ""
    cx, cy = 0.0, 0.0
    sx, sy = 0.0, 0.0
    last_cp: tuple[float, float] = (0.0, 0.0)

    def next_f() -> float:
        nonlocal i
        val = float(tokens[i])
        i += 1
        return val

    def has_num() -> bool:
        return i < len(tokens) and not tokens[i].isalpha()

    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
        if cmd in ("M", "m"):
            first = True
            while has_num():
                nx, ny = next_f(), next_f()
                if cmd == "m":
                    nx, ny = cx + nx, cy + ny
                if first:
                    sx, sy = nx, ny
                    first = False
                else:
                    segs.append(((cx, cy), (nx, ny)))
                cx, cy = nx, ny
            prev_cmd = cmd
            cmd = "L" if cmd == "M" else "l"
        elif cmd in ("L", "l"):
            while has_num():
                nx, ny = next_f(), next_f()
                if cmd == "l":
                    nx, ny = cx + nx, cy + ny
                segs.append(((cx, cy), (nx, ny)))
                cx, cy = nx, ny
            prev_cmd = cmd
        elif cmd in ("H", "h"):
            while has_num():
                nx = next_f()
                if cmd == "h":
                    nx += cx
                segs.append(((cx, cy), (nx, cy)))
                cx = nx
            prev_cmd = cmd
        elif cmd in ("V", "v"):
            while has_num():
                ny = next_f()
                if cmd == "v":
                    ny += cy
                segs.append(((cx, cy), (cx, ny)))
                cy = ny
            prev_cmd = cmd
        elif cmd in ("Q", "q"):
            while has_num():
                x1, y1, x2, y2 = next_f(), next_f(), next_f(), next_f()
                if cmd == "q":
                    x1, y1, x2, y2 = cx + x1, cy + y1, cx + x2, cy + y2
                prev = (cx, cy)
                for step in range(1, 11):
                    t = step / 10.0
                    mt = 1.0 - t
                    px = mt * mt * cx + 2 * mt * t * x1 + t * t * x2
                    py = mt * mt * cy + 2 * mt * t * y1 + t * t * y2
                    segs.append((prev, (px, py)))
                    prev = (px, py)
                last_cp = (x1, y1)
                cx, cy = x2, y2
                prev_cmd = cmd
        elif cmd in ("T", "t"):
            while has_num():
                x2, y2 = next_f(), next_f()
                if cmd == "t":
                    x2, y2 = cx + x2, cy + y2
                if prev_cmd in ("Q", "q", "T", "t"):
                    x1, y1 = 2 * cx - last_cp[0], 2 * cy - last_cp[1]
                else:
                    x1, y1 = cx, cy
                prev = (cx, cy)
                for step in range(1, 11):
                    t = step / 10.0
                    mt = 1.0 - t
                    px = mt * mt * cx + 2 * mt * t * x1 + t * t * x2
                    py = mt * mt * cy + 2 * mt * t * y1 + t * t * y2
                    segs.append((prev, (px, py)))
                    prev = (px, py)
                last_cp = (x1, y1)
                cx, cy = x2, y2
                prev_cmd = cmd
        elif cmd in ("C", "c"):
            while has_num():
                x1, y1, x2, y2, x3, y3 = next_f(), next_f(), next_f(), next_f(), next_f(), next_f()
                if cmd == "c":
                    x1, y1 = cx + x1, cy + y1
                    x2, y2 = cx + x2, cy + y2
                    x3, y3 = cx + x3, cy + y3
                prev = (cx, cy)
                for step in range(1, 15):
                    t = step / 14.0
                    mt = 1.0 - t
                    px = mt**3 * cx + 3 * mt**2 * t * x1 + 3 * mt * t**2 * x2 + t**3 * x3
                    py = mt**3 * cy + 3 * mt**2 * t * y1 + 3 * mt * t**2 * y2 + t**3 * y3
                    segs.append((prev, (px, py)))
                    prev = (px, py)
                last_cp = (x2, y2)
                cx, cy = x3, y3
                prev_cmd = cmd
        elif cmd in ("S", "s"):
            while has_num():
                x2, y2, x3, y3 = next_f(), next_f(), next_f(), next_f()
                if cmd == "s":
                    x2, y2 = cx + x2, cy + y2
                    x3, y3 = cx + x3, cy + y3
                if prev_cmd in ("C", "c", "S", "s"):
                    x1, y1 = 2 * cx - last_cp[0], 2 * cy - last_cp[1]
                else:
                    x1, y1 = cx, cy
                prev = (cx, cy)
                for step in range(1, 15):
                    t = step / 14.0
                    mt = 1.0 - t
                    px = mt**3 * cx + 3 * mt**2 * t * x1 + 3 * mt * t**2 * x2 + t**3 * x3
                    py = mt**3 * cy + 3 * mt**2 * t * y1 + 3 * mt * t**2 * y2 + t**3 * y3
                    segs.append((prev, (px, py)))
                    prev = (px, py)
                last_cp = (x2, y2)
                cx, cy = x3, y3
                prev_cmd = cmd
        elif cmd in ("A", "a"):
            while has_num() and i + 6 < len(tokens):
                _rx, _ry, _rot, _large, _sweep, nx, ny = (
                    next_f(), next_f(), next_f(), next_f(), next_f(), next_f(), next_f()
                )
                if cmd == "a":
                    nx, ny = cx + nx, cy + ny
                segs.append(((cx, cy), (nx, ny)))
                cx, cy = nx, ny
                prev_cmd = cmd
        elif cmd in ("Z", "z"):
            if abs(cx - sx) > 0.01 or abs(cy - sy) > 0.01:
                segs.append(((cx, cy), (sx, sy)))
            cx, cy = sx, sy
            prev_cmd = cmd
            cmd = ""
        else:
            i += 1
    return segs


def segment_intersects_rect_interior(
    x1: float, y1: float, x2: float, y2: float, rx: float, ry: float, rw: float, rh: float
) -> bool:
    """Liang-Barsky check: True if any segment (H/V/diagonal/curve) crosses strictly inside rect."""
    pad = 2.0
    ix1, iy1, ix2, iy2 = rx + pad, ry + pad, rx + rw - pad, ry + rh - pad
    if ix1 >= ix2 or iy1 >= iy2:
        return False

    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - ix1), (dx, ix2 - x1), (-dy, y1 - iy1), (dy, iy2 - y1)):
        if abs(p) < 1e-9:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return False
                if r < t1:
                    t1 = r
    return t0 < t1 and (t1 - t0) > 1e-3


def rects_overlap_significantly(
    a: tuple[float, float, float, float], b: tuple[float, float, float, float]
) -> bool:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    # Ignore intentional nesting (one fully contains the other)
    if ax <= bx and ay <= by and ax + aw >= bx + bw and ay + ah >= by + bh:
        return False
    if bx <= ax and by <= ay and bx + bw >= ax + aw and by + bh >= ay + ah:
        return False
    # Ignore replica stack backplates (same size, small diagonal offset)
    if abs(aw - bw) <= 2 and abs(ah - bh) <= 2 and abs(ax - bx) <= 10 and abs(ay - by) <= 10:
        return False
    ox = min(ax + aw, bx + bw) - max(ax, bx)
    oy = min(ay + ah, by + bh) - max(ay, by)
    return ox > 3.0 and oy > 3.0


def _load_hex_to_role(themes_path: Path | None = None) -> dict[str, str]:
    """Build uppercase #RRGGBB -> semantic role map from themes.json."""
    mapping: dict[str, str] = {}
    path = themes_path or (Path(__file__).resolve().parent.parent / "references" / "themes.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        for theme in data.get("themes", {}).values():
            for rname, role in theme.get("roles", {}).items():
                if rname == "neutral":
                    continue
                for emp in ("muted", "normal", "strong"):
                    spec = role if emp == "normal" else role.get(emp, {})
                    for key in ("fill", "stroke"):
                        val = spec.get(key)
                        if val:
                            mapping[val.upper()] = rname
    except Exception:
        pass
    return mapping


def validate_svg(svg_path: Path) -> tuple[list[str], list[str], tuple[float, float, float, float] | None]:
    errors: list[str] = []
    warnings: list[str] = []

    if not svg_path.exists():
        return [f"File not found: {svg_path}"], warnings, None

    try:
        raw = svg_path.read_text(encoding="utf-8")
    except Exception as exc:
        return [f"Failed to read file as UTF-8: {exc}"], warnings, None

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return [f"XML syntax error: {exc}"], warnings, None

    if local_tag(root.tag) != "svg":
        errors.append(f"Root element must be <svg>, found <{local_tag(root.tag)}>.")
        return errors, warnings, None

    # 1. Check viewBox
    vb_raw = root.attrib.get("viewBox")
    viewbox: tuple[float, float, float, float] | None = None
    if not vb_raw:
        errors.append("Missing viewBox attribute on root <svg>.")
    else:
        parts = [p for p in re.split(r"[\s,]+", vb_raw.strip()) if p]
        if len(parts) != 4:
            errors.append(f"Invalid viewBox '{vb_raw}'; expected 4 numbers.")
        else:
            try:
                vx, vy, vw, vh = (float(p) for p in parts)
                if vw <= 0 or vh <= 0:
                    errors.append(f"viewBox width and height must be positive, got {vw}x{vh}.")
                else:
                    viewbox = (vx, vy, vw, vh)
            except ValueError:
                errors.append(f"Non-numeric values in viewBox '{vb_raw}'.")

    # 2. Collect defined IDs and check url(#id) references
    defined_ids: set[str] = set()
    for el in root.iter():
        el_id = el.attrib.get("id")
        if el_id:
            defined_ids.add(el_id)

    for el in root.iter():
        for attr_name, attr_val in el.attrib.items():
            for match in URL_REF_RE.finditer(attr_val):
                ref_id = match.group(1)
                if ref_id not in defined_ids:
                    errors.append(
                        f"Undefined reference url(#{ref_id}) in <{local_tag(el)} {attr_name}=...>."
                    )

    # 3. Check monospace font mixing (allow technical literals: IP/port, hex offsets, CLI flags, paths)
    for el in root.iter():
        ff = el.attrib.get("font-family", "")
        style = el.attrib.get("style", "")
        if MONO_FONT_RE.search(ff) or MONO_FONT_RE.search(style):
            content = "".join(el.itertext()).strip()
            if local_tag(el.tag) == "text" and content and TECH_LITERAL_RE.match(content):
                continue
            warnings.append(
                f"Monospace font detected on <{local_tag(el)}> ('{content[:20]}'); allowed only for technical literals (IP/port, 0x offset, CLI flag, path)."
            )

    # 4. Bounds check, text-width check, font-size tier check, semantic color count, path/arrow-node & node-node checks
    rects: list[tuple[float, float, float, float]] = []
    node_rects: list[tuple[float, float, float, float]] = []
    font_sizes: set[float] = set()
    hex_to_role = _load_hex_to_role()
    semantic_fills: set[str] = set()
    # Store list of polylines (list of segments) so endpoints of the whole connector can be checked cleanly
    connectors: list[tuple[str, list[tuple[tuple[float, float], tuple[float, float]]]]] = []
    # Store un-knocked-out text boxes for arrow-text collision detection
    text_boxes: list[tuple[str, float, float, float, float]] = []
    knockout_rects: list[tuple[float, float, float, float]] = []

    if viewbox:
        vx, vy, vw, vh = viewbox
        tol = 2.0
        max_x, max_y = vx + vw + tol, vy + vh + tol
        min_x, min_y = vx - tol, vy - tol

        for el, gx, gy in iter_visible(root):
            tag = local_tag(el.tag)
            fill = el.attrib.get("fill")
            sw = (parse_float(el.attrib.get("stroke-width")) or 0.0) / 2.0
            if tag in ("rect", "circle", "ellipse", "polygon") and is_saturated_hex(fill):
                is_status_dot = tag == "circle" and (parse_float(el.attrib.get("r")) or 0.0) <= 6.0
                if not is_status_dot:
                    hex_upper = fill.upper()  # type: ignore[union-attr]
                    semantic_fills.add(hex_to_role.get(hex_upper, hex_upper))

            if tag == "rect":
                x = (parse_float(el.attrib.get("x")) or 0.0) + gx
                y = (parse_float(el.attrib.get("y")) or 0.0) + gy
                w = parse_float(el.attrib.get("width"))
                h = parse_float(el.attrib.get("height"))
                if w is not None and h is not None and w > 0 and h > 0:
                    if w >= 24 and h >= 18:
                        rects.append((x, y, w, h))
                        is_dashed = bool(el.attrib.get("stroke-dasharray"))
                        has_stroke = (el.attrib.get("stroke") or "none").lower() != "none"
                        is_card = (fill or "").lower() != "none" and has_stroke and not is_dashed and w < vw * 0.8 and h < vh * 0.8
                        if is_card:
                            node_rects.append((x, y, w, h))
                        elif not has_stroke and (fill or "").lower() != "none" and w < vw * 0.5 and h <= 30:
                            knockout_rects.append((x, y, w, h))
                    if (x - sw) < min_x or (y - sw) < min_y or (x + w + sw) > max_x or (y + h + sw) > max_y:
                        errors.append(
                            f"<rect x={x} y={y} w={w} h={h}> extends outside viewBox ({vx}, {vy}, {vw}, {vh})."
                        )
            elif tag == "circle":
                cx = parse_float(el.attrib.get("cx"))
                cy = parse_float(el.attrib.get("cy"))
                r = parse_float(el.attrib.get("r"))
                if cx is not None and cy is not None and r is not None:
                    cx, cy = cx + gx, cy + gy
                    if (cx - r - sw) < min_x or (cy - r - sw) < min_y or (cx + r + sw) > max_x or (cy + r + sw) > max_y:
                        errors.append(f"<circle cx={cx} cy={cy} r={r}> extends outside viewBox.")
            elif tag == "ellipse":
                cx = parse_float(el.attrib.get("cx"))
                cy = parse_float(el.attrib.get("cy"))
                rx_e = parse_float(el.attrib.get("rx"))
                ry_e = parse_float(el.attrib.get("ry"))
                if None not in (cx, cy, rx_e, ry_e):
                    cx, cy = cx + gx, cy + gy  # type: ignore[operator]
                    if (cx - rx_e - sw) < min_x or (cy - ry_e - sw) < min_y or (cx + rx_e + sw) > max_x or (cy + ry_e + sw) > max_y:  # type: ignore[operator]
                        errors.append(f"<ellipse cx={cx} cy={cy} rx={rx_e} ry={ry_e}> extends outside viewBox.")
            elif tag in ("polygon", "polyline"):
                pts = [(px + gx, py + gy) for px, py in parse_points_attr(el.attrib.get("points"))]
                if pts:
                    for px, py in pts:
                        if (px - sw) < min_x or (py - sw) < min_y or (px + sw) > max_x or (py + sw) > max_y:
                            errors.append(f"<{tag}> vertex ({px:.1f}, {py:.1f}) extends outside viewBox.")
                            break
                    if tag == "polyline" and (el.attrib.get("marker-end") or el.attrib.get("marker-start")):
                        segs = [(pts[k], pts[k + 1]) for k in range(len(pts) - 1)]
                        if segs:
                            connectors.append(("polyline", segs))
                    elif tag == "polygon":
                        xs_p = [p[0] for p in pts]
                        ys_p = [p[1] for p in pts]
                        pw, ph = max(xs_p) - min(xs_p), max(ys_p) - min(ys_p)
                        has_stroke = (el.attrib.get("stroke") or "none").lower() != "none"
                        is_dashed = bool(el.attrib.get("stroke-dasharray"))
                        if (fill or "").lower() != "none" and has_stroke and not is_dashed and pw >= 24 and ph >= 18:
                            node_rects.append((min(xs_p), min(ys_p), pw, ph))
            elif tag == "path":
                d = el.attrib.get("d", "")
                raw_segs = parse_path_segments(d)
                segs = [((ax + gx, ay + gy), (bx + gx, by + gy)) for (ax, ay), (bx, by) in raw_segs]
                if segs:
                    for (ax, ay), (bx, by) in segs:
                        if (min(ax, bx) - sw) < min_x or (min(ay, by) - sw) < min_y or (max(ax, bx) + sw) > max_x or (max(ay, by) + sw) > max_y:
                            errors.append(f"<path> point extends outside viewBox ({vx}, {vy}, {vw}, {vh}).")
                            break
                    if el.attrib.get("marker-end") or el.attrib.get("marker-start"):
                        connectors.append(("path", segs))
            elif tag == "line":
                x1 = parse_float(el.attrib.get("x1"))
                y1 = parse_float(el.attrib.get("y1"))
                x2 = parse_float(el.attrib.get("x2"))
                y2 = parse_float(el.attrib.get("y2"))
                if None not in (x1, y1, x2, y2):
                    x1, y1, x2, y2 = x1 + gx, y1 + gy, x2 + gx, y2 + gy  # type: ignore[operator]
                    if (min(x1, x2) - sw) < min_x or (min(y1, y2) - sw) < min_y or (max(x1, x2) + sw) > max_x or (max(y1, y2) + sw) > max_y:
                        errors.append(f"<line ({x1},{y1})->({x2},{y2})> extends outside viewBox.")
                    if el.attrib.get("marker-end") or el.attrib.get("marker-start"):
                        connectors.append(("line", [((x1, y1), (x2, y2))]))
            elif tag == "text":
                tx = parse_float(el.attrib.get("x"))
                ty = parse_float(el.attrib.get("y"))
                fs = parse_float(el.attrib.get("font-size")) or 13.0
                font_sizes.add(round(fs, 1))
                content = "".join(el.itertext()).strip()
                if tx is not None and ty is not None:
                    tx, ty = tx + gx, ty + gy
                    est_w = estimate_text_width(content, fs) if content else 0.0
                    anchor = (el.attrib.get("text-anchor") or "start").strip().lower()
                    if anchor == "middle":
                        lx, rx_t = tx - est_w / 2.0, tx + est_w / 2.0
                    elif anchor == "end":
                        lx, rx_t = tx - est_w, tx
                    else:
                        lx, rx_t = tx, tx + est_w
                    if tx < min_x or ty < min_y or tx > max_x or ty > max_y or lx < (vx - 6.0) or rx_t > (vx + vw + 6.0):
                        errors.append(
                            f"<text x={tx} y={ty}> ('{content[:20]}') extends outside viewBox."
                        )
                    if content:
                        # Internal token/debug text leak warning (reader-facing text only)
                        leak_match = INTERNAL_LEAK_RE.search(content)
                        if leak_match:
                            warnings.append(
                                f"Internal jargon leaked in <text> ('{leak_match.group(0)}' in '{content[:28]}'); keep rendered labels reader-facing."
                            )
                        # Record text bounding box for connector-text collision check (skip intentional knockout labels)
                        matching_knockout = next(
                            (
                                (kx, ky, kw, kh)
                                for (kx, ky, kw, kh) in knockout_rects
                                if kx - 2 <= lx and rx_t <= kx + kw + 2 and ky - 2 <= ty <= ky + kh + 2
                            ),
                            None,
                        )
                        if matching_knockout is not None:
                            _, _, kw, kh = matching_knockout
                            if kh <= 26 and kw > est_w + 36.0 and kw > 64.0:
                                warnings.append(
                                    f"Knockout <rect> (w={kw:.0f}px) is overly wide for label '{content[:24]}' (est. {est_w:.0f}px); tighten padding to est+12..16px."
                                )
                        else:
                            text_boxes.append((content[:24], lx, ty - fs * 0.6, max(1.0, rx_t - lx), fs * 1.2))
                        candidates = [
                            (rx, ry, rw, rh)
                            for (rx, ry, rw, rh) in rects
                            if rw < vw * 0.85 and rx <= tx <= (rx + rw) and ry <= ty <= (ry + rh)
                        ]
                        if candidates:
                            rx, ry, rw, rh = min(candidates, key=lambda item: item[2] * item[3])
                            if est_w > (rw - 12.0):
                                warnings.append(
                                    f"Text '{content[:24]}' (est. {est_w:.0f}px) may crowd or overflow enclosing rect (w={rw:.0f}px)."
                                )

        # 5. Connector crossing unrelated node check (supports line, polyline, path elbows & Bezier curves)
        for kind, segs in connectors:
            xs = [p[0] for seg in segs for p in seg]
            ys = [p[1] for seg in segs for p in seg]
            start_pt, end_pt = segs[0][0], segs[-1][1]
            for (rx, ry, rw, rh) in node_rects:
                # Ignore rects that fully enclose the whole connector (e.g., gallery tiles)
                if rx <= min(xs) and max(xs) <= rx + rw and ry <= min(ys) and max(ys) <= ry + rh:
                    continue
                # Ignore rects where connector intentionally starts or ends on border/interior
                def near_rect(pt: tuple[float, float]) -> bool:
                    return (rx - 4.0) <= pt[0] <= (rx + rw + 4.0) and (ry - 4.0) <= pt[1] <= (ry + rh + 4.0)
                if near_rect(start_pt) or near_rect(end_pt):
                    continue
                if any(segment_intersects_rect_interior(a[0], a[1], b[0], b[1], rx, ry, rw, rh) for a, b in segs):
                    warnings.append(
                        f"Connector <{kind}> ({start_pt[0]:.0f},{start_pt[1]:.0f})->({end_pt[0]:.0f},{end_pt[1]:.0f}) crosses interior of rect ({rx:.0f},{ry:.0f},{rw:.0f}x{rh:.0f})."
                    )

        # 5b. Node-node overlap check
        for i_a in range(len(node_rects)):
            for i_b in range(i_a + 1, len(node_rects)):
                if rects_overlap_significantly(node_rects[i_a], node_rects[i_b]):
                    a, b = node_rects[i_a], node_rects[i_b]
                    warnings.append(
                        f"Node rects overlap: ({a[0]:.0f},{a[1]:.0f},{a[2]:.0f}x{a[3]:.0f}) vs ({b[0]:.0f},{b[1]:.0f},{b[2]:.0f}x{b[3]:.0f})."
                    )

        # 5c. Connector-text collision check (ignores labels placed on knockout rects)
        for kind, segs in connectors:
            start_pt, end_pt = segs[0][0], segs[-1][1]
            for label, tx1, ty1, tw, th in text_boxes:
                if any(segment_intersects_rect_interior(a[0], a[1], b[0], b[1], tx1, ty1, tw, th) for a, b in segs):
                    warnings.append(
                        f"Connector <{kind}> ({start_pt[0]:.0f},{start_pt[1]:.0f})->({end_pt[0]:.0f},{end_pt[1]:.0f}) crosses text '{label}'."
                    )

        # 6. Font-size tier check (2 standard tiers 14/12 + optional controlled 10px micro)
        non_micro_sizes = {s for s in font_sizes if s != 10.0}
        if len(non_micro_sizes) > 2:
            warnings.append(
                f"Detected {len(font_sizes)} distinct font sizes ({sorted(font_sizes)}); recommended cap is 2 tiers (14px / 12px) plus optional 10px micro eyebrow."
            )

        # 7. Semantic role cap check (<= 3 distinct semantic roles per diagram)
        if len(semantic_fills) > 3:
            warnings.append(
                f"Detected {len(semantic_fills)} semantic fill roles/colors ({sorted(semantic_fills)}); recommended cap per diagram is 3 (specimen sheets intentionally show all roles)."
            )

    return errors, warnings, viewbox


def find_browser_executable() -> str | None:
    candidates = [
        "msedge",
        "msedge.exe",
        "google-chrome",
        "google-chrome-stable",
        "chromium",
        "chromium-browser",
        "chrome",
        "chrome.exe",
    ]
    for name in candidates:
        found = shutil.which(name)
        if found:
            return found

    win_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    mac_paths = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    for path_str in win_paths + mac_paths:
        if os.path.isfile(path_str):
            return path_str
    return None


def render_with_browser(
    browser: str, svg_path: Path, out_png: Path, width: int, height: int, scale: int
) -> bool:
    svg_text = svg_path.read_text(encoding="utf-8")
    html_content = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<style>html,body{margin:0;padding:0;overflow:hidden;background:transparent;}"
        f"svg{{display:block;width:{width}px;height:{height}px;}}</style>"
        f"</head><body>{svg_text}</body></html>"
    )
    tmp_html = Path(tempfile.gettempdir()) / f"doc_svg_diagram_render_{os.getpid()}.html"
    try:
        tmp_html.write_text(html_content, encoding="utf-8")
        file_url = tmp_html.resolve().as_uri()
        for headless_flag in ("--headless=new", "--headless"):
            cmd = [
                browser,
                headless_flag,
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                f"--force-device-scale-factor={scale}",
                f"--window-size={width},{height}",
                f"--screenshot={out_png}",
                file_url,
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            if proc.returncode == 0 and out_png.exists() and out_png.stat().st_size > 0:
                return True
        return False
    except Exception:
        return False
    finally:
        if tmp_html.exists():
            try:
                tmp_html.unlink()
            except OSError:
                pass


def render_with_resvg(svg_path: Path, out_png: Path, scale: int) -> bool:
    resvg = shutil.which("resvg")
    if not resvg:
        return False
    try:
        cmd = [resvg, "--zoom", str(scale), str(svg_path), str(out_png)]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return proc.returncode == 0 and out_png.exists() and out_png.stat().st_size > 0
    except Exception:
        return False


def render_with_cairosvg(svg_path: Path, out_png: Path, scale: int) -> bool:
    cli = shutil.which("cairosvg")
    if cli:
        try:
            cmd = [cli, str(svg_path), "-s", str(scale), "-o", str(out_png)]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            if proc.returncode == 0 and out_png.exists() and out_png.stat().st_size > 0:
                return True
        except Exception:
            pass
    try:
        import cairosvg  # type: ignore

        cairosvg.svg2png(url=str(svg_path), write_to=str(out_png), scale=float(scale))
        return out_png.exists() and out_png.stat().st_size > 0
    except Exception:
        return False


def render_png(
    svg_path: Path, viewbox: tuple[float, float, float, float] | None, out_png: Path, scale: int
) -> tuple[str | None, Path | None]:
    w = int(math.ceil(viewbox[2])) if viewbox else 680
    h = int(math.ceil(viewbox[3])) if viewbox else 360

    browser = find_browser_executable()
    if browser and render_with_browser(browser, svg_path, out_png, w, h, scale):
        return f"browser ({Path(browser).name})", out_png

    if render_with_resvg(svg_path, out_png, scale):
        return "resvg", out_png

    if render_with_cairosvg(svg_path, out_png, scale):
        return "cairosvg", out_png

    return None, None


def _hex_to_rgb(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    return r, g, b


def _relative_luminance(hex_color: str) -> float:
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = _hex_to_rgb(hex_color)
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = _relative_luminance(fg)
    l2 = _relative_luminance(bg)
    hi, lo = (l1, l2) if l1 >= l2 else (l2, l1)
    return (hi + 0.05) / (lo + 0.05)


def check_tokens(themes_path: Path | None = None) -> tuple[list[str], list[str]]:
    path = themes_path or (Path(__file__).resolve().parent.parent / "references" / "themes.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    errors: list[str] = []
    report: list[str] = []
    for tname, theme in data["themes"].items():
        card_bg = theme["cardFill"]
        for rname, role in theme["roles"].items():
            for emp in ("muted", "normal", "strong"):
                spec = role if emp == "normal" else role[emp]
                fill, stroke, text = spec["fill"], spec["stroke"], spec["text"]
                cr_text = contrast_ratio(text, fill)
                cr_stroke = contrast_ratio(stroke, card_bg)
                status = "OK"
                if cr_text < 4.5:
                    status = "FAIL"
                    errors.append(
                        f"[{tname}/{rname}/{emp}] text {text} on fill {fill}: {cr_text:.2f}:1 (< 4.5:1)"
                    )
                if cr_stroke < 3.0:
                    status = "FAIL"
                    errors.append(
                        f"[{tname}/{rname}/{emp}] stroke {stroke} on card {card_bg}: {cr_stroke:.2f}:1 (< 3.0:1)"
                    )
                report.append(
                    f"  {status:4s} {tname:5s} / {rname:8s} / {emp:6s} | text/fill={cr_text:5.2f}:1 | stroke/card={cr_stroke:5.2f}:1"
                )
    return errors, report


def measure_text_with_browser(svg_path: Path, viewbox: tuple[float, float, float, float] | None) -> tuple[list[str], list[str]]:
    """Use headless Edge/Chrome SVG getBBox() to detect real font-rendered text overflow."""
    browser = find_browser_executable()
    if not browser:
        return [], ["No local browser found for --measure-text; fell back to heuristic estimation."]
    w = int(math.ceil(viewbox[2])) if viewbox else 680
    h = int(math.ceil(viewbox[3])) if viewbox else 360
    vx = viewbox[0] if viewbox else 0.0
    vy = viewbox[1] if viewbox else 0.0
    vw = viewbox[2] if viewbox else float(w)
    vh = viewbox[3] if viewbox else float(h)
    svg_text = svg_path.read_text(encoding="utf-8")
    html_content = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        f"<style>html,body{{margin:0;padding:0;}}svg{{display:block;width:{w}px;height:{h}px;}}</style>"
        f"</head><body>{svg_text}"
        "<script>"
        "const out = [];"
        "const svg = document.querySelector('svg');"
        "if (svg) {"
        "  const rects = [...svg.querySelectorAll('rect')].map(r => {"
        "    const b = r.getBBox();"
        "    return {x:b.x, y:b.y, w:b.width, h:b.height, stroke:r.getAttribute('stroke') || 'none'};"
        "  }).filter(r => r.w >= 24 && r.h >= 18);"
        "  svg.querySelectorAll('text').forEach(t => {"
        "    const b = t.getBBox();"
        "    const txt = (t.textContent || '').trim();"
        "    if (!txt) return;"
        "    const cx = b.x + b.width/2, cy = b.y + b.height/2;"
        f"    const vbOob = (b.x < {vx - 4}) || (b.y < {vy - 4}) || (b.x + b.width > {vx + vw + 4}) || (b.y + b.height > {vy + vh + 4});"
        "    const cands = rects.filter(r => r.w < " + str(vw * 0.85) + " && r.x <= cx && cx <= r.x + r.w && r.y <= cy && cy <= r.y + r.h);"
        "    let crowd = false, rw = 0;"
        "    if (cands.length) { cands.sort((a,b)=>a.w*a.h-b.w*b.h); const c = cands[0]; rw = c.w; if (b.width > c.w - 4) crowd = true; }"
        "    if (vbOob || crowd) out.push({text: txt.slice(0,24), w: Math.round(b.width), rw: Math.round(rw), vbOob, crowd});"
        "  });"
        "}"
        "const pre = document.createElement('pre'); pre.id = '__doc_svg_metrics'; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);"
        "</script></body></html>"
    )
    tmp_html = Path(tempfile.gettempdir()) / f"doc_svg_measure_{os.getpid()}.html"
    errors: list[str] = []
    warnings: list[str] = []
    try:
        tmp_html.write_text(html_content, encoding="utf-8")
        file_url = tmp_html.resolve().as_uri()
        cmd = [browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--dump-dom", file_url]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        m = re.search(r'<pre id="__doc_svg_metrics">(.*?)</pre>', proc.stdout, re.DOTALL)
        if m:
            raw_json = m.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
            items = json.loads(raw_json)
            for it in items:
                if it.get("vbOob"):
                    errors.append(f"[getBBox] Text '{it['text']}' (w={it['w']}px) extends outside viewBox.")
                elif it.get("crowd"):
                    warnings.append(f"[getBBox] Text '{it['text']}' (w={it['w']}px) overflows or tightly crowds rect (w={it['rw']}px).")
    except Exception as exc:
        warnings.append(f"getBBox measurement skipped: {exc}")
    finally:
        if tmp_html.exists():
            try:
                tmp_html.unlink()
            except OSError:
                pass
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Static validator and 2x PNG renderer for doc-svg-diagram.")
    parser.add_argument("svg", nargs="?", help="Path to the SVG file to verify.")
    parser.add_argument("--no-render", action="store_true", help="Run static checks only without rendering PNG.")
    parser.add_argument("--measure-text", action="store_true", help="Run headless browser getBBox() text measurement check.")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors and exit non-zero.")
    parser.add_argument("--check-tokens", action="store_true", help="Check WCAG 2.1 contrast for all 30 role/emphasis/theme combos in themes.json.")
    parser.add_argument("--out", help="Optional output path for rendered PNG (defaults to temp directory).")
    parser.add_argument("--scale", type=int, default=2, help="PNG render scale factor (default: 2).")
    parser.add_argument("--cleanup", help="Delete a temporary preview PNG path and exit.")
    args = parser.parse_args()

    if args.check_tokens:
        errors, report = check_tokens()
        print("WCAG Contrast Check (30 combos: text/fill >= 4.5:1, stroke/card >= 3.0:1):")
        for line in report:
            print(line)
        if errors:
            for err in errors:
                print(f"ERROR: {err}")
            print(f"TOKEN_STATUS=FAILED (errors={len(errors)})")
            return 1
        print("TOKEN_STATUS=OK (errors=0, checked=30)")
        return 0

    if args.cleanup:
        target = Path(args.cleanup)
        if target.exists():
            target.unlink()
            print(f"CLEANED={target}")
        else:
            print(f"CLEANUP_NOT_FOUND={target}")
        return 0

    if not args.svg:
        parser.error("Provide an SVG path or --cleanup <png_path>.")

    svg_path = Path(args.svg).resolve()
    errors, warnings, viewbox = validate_svg(svg_path)
    if args.measure_text and not errors:
        m_err, m_warn = measure_text_with_browser(svg_path, viewbox)
        errors.extend(m_err)
        warnings.extend(m_warn)

    for err in errors:
        print(f"ERROR: {err}")
    for warn in warnings:
        prefix = "ERROR (strict)" if args.strict else "WARNING"
        print(f"{prefix}: {warn}")

    if errors or (args.strict and warnings):
        print(f"STATUS=FAILED (errors={len(errors)}, warnings={len(warnings)}, strict={args.strict})")
        return 1

    if not args.no_render:
        out_png = (
            Path(args.out).resolve()
            if args.out
            else Path(tempfile.gettempdir()) / f"doc_svg_diagram_preview_{svg_path.stem}_{os.getpid()}.png"
        )
        renderer, rendered_path = render_png(svg_path, viewbox, out_png, max(1, args.scale))
        if rendered_path:
            print(f"RENDERER={renderer}")
            print(f"PNG_PATH={rendered_path}")
        else:
            print("RENDER_SKIPPED=No local Edge/Chrome Headless, resvg, or cairosvg renderer found.")

    print(f"STATUS=OK (errors=0, warnings={len(warnings)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
