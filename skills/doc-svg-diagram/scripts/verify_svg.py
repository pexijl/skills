#!/usr/bin/env python3
"""Zero-dependency SVG static verifier and 2x PNG renderer for doc-svg-diagram.

Checks (Errors):
  - UTF-8 / XML syntax validity, root <svg>, valid viewBox
  - Undefined url(#id) references
  - <rect>, <circle>, <text> extending outside viewBox

Lint Checks (Warnings by default; promoted to Errors with --strict):
  - Monospace font mixing
  - Text crowding/overflow inside smallest enclosing non-canvas rect
  - Straight connector <line> crossing the interior of an unrelated node <rect>
  - More than 2 distinct font sizes on <text>
  - More than 3 distinct saturated semantic fill colors in a single diagram

Usage:
  python3 scripts/verify_svg.py path/to/diagram.svg
  python3 scripts/verify_svg.py path/to/diagram.svg --strict
  python3 scripts/verify_svg.py path/to/diagram.svg --no-render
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


def segment_intersects_rect_interior(
    x1: float, y1: float, x2: float, y2: float, rx: float, ry: float, rw: float, rh: float
) -> bool:
    """Return True if a horizontal or vertical segment passes strictly through rect interior."""
    pad = 2.0
    ix1, iy1, ix2, iy2 = rx + pad, ry + pad, rx + rw - pad, ry + rh - pad
    if ix1 >= ix2 or iy1 >= iy2:
        return False
    # Skip segments whose endpoints lie inside or on the border of the rect
    def in_or_on(px: float, py: float) -> bool:
        return (rx - 2.0) <= px <= (rx + rw + 2.0) and (ry - 2.0) <= py <= (ry + rh + 2.0)

    if in_or_on(x1, y1) or in_or_on(x2, y2):
        return False

    if abs(y1 - y2) < 0.5:  # Horizontal
        if iy1 < y1 < iy2:
            lo, hi = min(x1, x2), max(x1, x2)
            return lo < ix1 and hi > ix2
    elif abs(x1 - x2) < 0.5:  # Vertical
        if ix1 < x1 < ix2:
            lo, hi = min(y1, y2), max(y1, y2)
            return lo < iy1 and hi > iy2
    return False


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

    # 3. Check monospace font mixing
    for el in root.iter():
        ff = el.attrib.get("font-family", "")
        style = el.attrib.get("style", "")
        if MONO_FONT_RE.search(ff) or MONO_FONT_RE.search(style):
            warnings.append(
                f"Monospace font detected on <{local_tag(el)}>; doc-svg-diagram enforces unified sans-serif typography."
            )
            break

    # 4. Bounds check, text-width check, font-size tier check, semantic color count, arrow-node crossing
    rects: list[tuple[float, float, float, float]] = []
    node_rects: list[tuple[float, float, float, float]] = []
    font_sizes: set[float] = set()
    semantic_fills: set[str] = set()
    connector_lines: list[tuple[float, float, float, float]] = []

    if viewbox:
        vx, vy, vw, vh = viewbox
        tol = 2.0
        max_x, max_y = vx + vw + tol, vy + vh + tol
        min_x, min_y = vx - tol, vy - tol

        for el in root.iter():
            tag = local_tag(el.tag)
            fill = el.attrib.get("fill")
            if tag in ("rect", "circle", "ellipse", "polygon") and is_saturated_hex(fill):
                semantic_fills.add(fill.upper())  # type: ignore[union-attr]

            if tag == "rect":
                x = parse_float(el.attrib.get("x")) or 0.0
                y = parse_float(el.attrib.get("y")) or 0.0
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
                    if x < min_x or y < min_y or (x + w) > max_x or (y + h) > max_y:
                        errors.append(
                            f"<rect x={x} y={y} w={w} h={h}> extends outside viewBox ({vx}, {vy}, {vw}, {vh})."
                        )
            elif tag == "circle":
                cx = parse_float(el.attrib.get("cx"))
                cy = parse_float(el.attrib.get("cy"))
                r = parse_float(el.attrib.get("r"))
                if cx is not None and cy is not None and r is not None:
                    if (cx - r) < min_x or (cy - r) < min_y or (cx + r) > max_x or (cy + r) > max_y:
                        errors.append(f"<circle cx={cx} cy={cy} r={r}> extends outside viewBox.")
            elif tag == "line":
                if el.attrib.get("marker-end") or el.attrib.get("marker-start"):
                    x1 = parse_float(el.attrib.get("x1"))
                    y1 = parse_float(el.attrib.get("y1"))
                    x2 = parse_float(el.attrib.get("x2"))
                    y2 = parse_float(el.attrib.get("y2"))
                    if None not in (x1, y1, x2, y2):
                        connector_lines.append((x1, y1, x2, y2))  # type: ignore[arg-type]
            elif tag == "text":
                tx = parse_float(el.attrib.get("x"))
                ty = parse_float(el.attrib.get("y"))
                fs = parse_float(el.attrib.get("font-size")) or 13.0
                font_sizes.add(round(fs, 1))
                content = "".join(el.itertext()).strip()
                if tx is not None and ty is not None:
                    if tx < min_x or ty < min_y or tx > max_x or ty > max_y:
                        errors.append(
                            f"<text x={tx} y={ty}> ('{content[:20]}') anchor is outside viewBox."
                        )
                    if content:
                        est_w = estimate_text_width(content, fs)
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

        # 5. Arrow crossing unrelated node check (ignore enclosing gallery/container cards)
        for (x1, y1, x2, y2) in connector_lines:
            for (rx, ry, rw, rh) in node_rects:
                # Ignore rects that fully enclose the whole arrow (e.g., specimen gallery tiles)
                if rx <= min(x1, x2) and max(x1, x2) <= rx + rw and ry <= min(y1, y2) and max(y1, y2) <= ry + rh:
                    continue
                if segment_intersects_rect_interior(x1, y1, x2, y2, rx, ry, rw, rh):
                    warnings.append(
                        f"Connector line ({x1:.0f},{y1:.0f})->({x2:.0f},{y2:.0f}) crosses interior of rect ({rx:.0f},{ry:.0f},{rw:.0f}x{rh:.0f})."
                    )

        # 6. Font-size tier check (<= 2 tiers)
        if len(font_sizes) > 2:
            warnings.append(
                f"Detected {len(font_sizes)} distinct font sizes ({sorted(font_sizes)}); recommended cap is 2 tiers (14px / 12px)."
            )

        # 7. Semantic color cap check (<= 3 distinct saturated fills per diagram)
        if len(semantic_fills) > 3:
            warnings.append(
                f"Detected {len(semantic_fills)} semantic fill colors ({sorted(semantic_fills)}); recommended cap per diagram is 3 (specimen sheets intentionally show all roles)."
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Static validator and 2x PNG renderer for doc-svg-diagram.")
    parser.add_argument("svg", nargs="?", help="Path to the SVG file to verify.")
    parser.add_argument("--no-render", action="store_true", help="Run static checks only without rendering PNG.")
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
