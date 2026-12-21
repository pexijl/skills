#!/usr/bin/env python3
"""Zero-dependency regression test suite for doc-svg-diagram validator."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import verify_svg  # noqa: E402


NEG_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 200" width="400" height="200">
  <defs>
    <marker id="m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#1A1A1A" />
    </marker>
  </defs>
  <rect x="160" y="60" width="80" height="60" rx="6" fill="#E1F5EE" stroke="#0F6E56" stroke-width="1" />
  <rect x="200" y="80" width="80" height="60" rx="6" fill="#EEEDFE" stroke="#534AB7" stroke-width="1" />
  <text x="100" y="100" font-size="12" text-anchor="middle" fill="#1A1A1A">CollisionText</text>
  <line x1="20" y1="20" x2="360" y2="160" stroke="#1A1A1A" stroke-width="1.5" marker-end="url(#m)" />
  <line x1="20" y1="100" x2="155" y2="100" stroke="#1A1A1A" stroke-width="1.5" marker-end="url(#m)" />
  <path d="M 20,100 C 120,20 280,180 380,100" fill="none" stroke="#B42318" stroke-width="1.5" marker-end="url(#m)" />
  <path d="M 20,90 C 60,40 100,40 140,90 S 260,140 360,90" fill="none" stroke="#534AB7" stroke-width="1.5" marker-end="url(#m)" />
  <path d="M 20,110 Q 100,40 160,110 T 360,110" fill="none" stroke="#0F6E56" stroke-width="1.5" marker-end="url(#m)" />
  <g transform="translate(300, 10)"><g transform="translate(80, 0)"><rect x="0" y="0" width="60" height="30" rx="4" fill="#EFEFEF" stroke="#5E5E5E" stroke-width="1" /></g></g>
  <path d="M 10,10 L 450,10" fill="none" stroke="#1A1A1A" stroke-width="1" />
  <ellipse cx="395" cy="100" rx="20" ry="10" fill="#EFEFEF" stroke="#5E5E5E" stroke-width="1" />
</svg>
"""

VALID_CONN_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 120" width="360" height="120">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#1A1A1A" />
    </marker>
  </defs>
  <rect x="20" y="30" width="100" height="56" rx="8" fill="#E1F5EE" stroke="#0F6E56" stroke-width="1" />
  <rect x="240" y="30" width="100" height="56" rx="8" fill="#EEEDFE" stroke="#534AB7" stroke-width="1" />
  <line x1="120" y1="58" x2="238" y2="58" stroke="#1A1A1A" stroke-width="1.5" marker-end="url(#arr)" />
</svg>
"""

MONO_OK_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 100" width="300" height="100">
  <text x="20" y="40" font-size="12" font-family="Consolas, monospace" fill="#1A1A1A">127.0.0.1:5432</text>
  <text x="20" y="70" font-size="12" font-family="Consolas, monospace" fill="#1A1A1A">0x00FF</text>
</svg>
"""

MONO_WARN_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 120" width="300" height="120">
  <text x="20" y="40" font-size="12" font-family="Consolas, monospace" fill="#1A1A1A">普通中文说明</text>
  <text x="20" y="80" font-size="12" font-family="Consolas, monospace" fill="#1A1A1A">另一段说明</text>
</svg>
"""

ROLE_DEDUP_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 120" width="420" height="120">
  <rect x="20" y="20" width="80" height="44" rx="8" fill="#E1F5EE" stroke="#0F6E56" stroke-width="0.5" />
  <rect x="28" y="28" width="2" height="28" fill="#0F6E56" />
  <rect x="33" y="28" width="2" height="28" fill="#0F6E56" fill-opacity="0.6" />
  <rect x="38" y="28" width="2" height="28" fill="#0F6E56" fill-opacity="0.3" />
  <rect x="120" y="20" width="80" height="44" rx="8" fill="#F2FAF7" stroke="#3C8A75" stroke-width="0.5" />
  <rect x="220" y="20" width="80" height="44" rx="8" fill="#CFECE2" stroke="#0B5744" stroke-width="1.5" />
  <rect x="320" y="20" width="80" height="44" rx="8" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5" />
  <circle cx="30" cy="90" r="3" fill="#15803D" />
  <circle cx="50" cy="90" r="3" fill="#B45309" />
  <circle cx="70" cy="90" r="3" fill="#B91C1C" />
</svg>
"""

POLYGON_CROSS_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 140" width="360" height="140">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#1A1A1A" />
    </marker>
  </defs>
  <polygon points="180,30 230,70 180,110 130,70" fill="#FAEEDA" stroke="#854F0B" stroke-width="0.5" />
  <line x1="20" y1="70" x2="340" y2="70" stroke="#1A1A1A" stroke-width="1.5" marker-end="url(#arr)" />
</svg>
"""

MICRO_AND_LINT_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 140" width="420" height="140">
  <rect x="20" y="20" width="160" height="80" rx="8" fill="#E1F5EE" stroke="#0F6E56" stroke-width="0.5" />
  <text x="36" y="38" font-size="10" fill="#085041">GATEWAY</text>
  <text x="100" y="62" font-size="14" text-anchor="middle" fill="#1A1A1A">入口网关</text>
  <text x="100" y="82" font-size="12" text-anchor="middle" fill="#515151">HTTP / WS</text>
</svg>
"""

LEAK_AND_KNOCKOUT_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 120" width="420" height="120">
  <text x="20" y="30" font-size="14" fill="#1A1A1A">架构图（doc-svg-diagram 预览版）</text>
  <text x="20" y="60" font-size="12" fill="#515151">核心枢纽（primary）</text>
  <rect x="20" y="80" width="180" height="20" fill="#FFFFFF" />
  <text x="30" y="94" font-size="12" fill="#515151">短标签</text>
</svg>
"""


def main() -> int:
    failures: list[str] = []

    # 1. Token contrast check (30 combos)
    t_errors, _ = verify_svg.check_tokens()
    if t_errors:
        failures.append(f"check_tokens failed: {t_errors}")
    else:
        print("PASS: check_tokens (30/30 WCAG OK)")

    # 2. Repo calibration assets (errors=0)
    for name in ("specimen.svg", "specimen-dark.svg", "matrix.svg", "matrix-dark.svg"):
        path = ROOT / "assets" / name
        errs, warns, _ = verify_svg.validate_svg(path)
        if errs:
            failures.append(f"{name} had errors: {errs}")
        else:
            print(f"PASS: assets/{name} (errors=0, warnings={len(warns)})")

    # 3. Negative geometry/collision test
    with tempfile.TemporaryDirectory() as tmp:
        neg_path = Path(tmp) / "neg.svg"
        neg_path.write_text(NEG_SVG, encoding="utf-8")
        errs, warns, _ = verify_svg.validate_svg(neg_path)
        joined_e = "\n".join(errs)
        joined_w = "\n".join(warns)

        checks = [
            ("path OOB error", "<path> point extends outside viewBox" in joined_e),
            ("ellipse OOB error", "<ellipse" in joined_e and "outside viewBox" in joined_e),
            ("diagonal line crossing", "Connector <line> (20,20)->(360,160) crosses interior" in joined_w),
            ("bezier C path crossing", "Connector <path> (20,100)->(380,100) crosses interior" in joined_w),
            ("smooth bezier S path crossing", "Connector <path> (20,90)->(360,90) crosses interior" in joined_w),
            ("quadratic Q/T path crossing", "Connector <path> (20,110)->(360,110) crosses interior" in joined_w),
            ("nested translate OOB error", "<rect x=380.0 y=10.0 w=60.0 h=30.0> extends outside viewBox" in joined_e),
            ("node-node overlap", "Node rects overlap" in joined_w),
            ("connector-text collision", "crosses text 'CollisionText'" in joined_w),
        ]
        for label, ok in checks:
            if ok:
                print(f"PASS: negative/{label}")
            else:
                failures.append(f"FAILED negative/{label}\n  errors={errs}\n  warnings={warns}")

        # 4. Monospace whitelist checks
        mo_ok = Path(tmp) / "mono_ok.svg"
        mo_ok.write_text(MONO_OK_SVG, encoding="utf-8")
        e_ok, w_ok, _ = verify_svg.validate_svg(mo_ok)
        if not e_ok and not w_ok:
            print("PASS: monospace/technical whitelist allowed")
        else:
            failures.append(f"FAILED monospace/whitelist: errors={e_ok}, warnings={w_ok}")

        mo_warn = Path(tmp) / "mono_warn.svg"
        mo_warn.write_text(MONO_WARN_SVG, encoding="utf-8")
        _, w_warn, _ = verify_svg.validate_svg(mo_warn)
        mono_warns = [w for w in w_warn if "Monospace font" in w]
        if len(mono_warns) == 2:
            print("PASS: monospace/non-technical warns for all violations")
        else:
            failures.append(f"FAILED monospace/non-technical (expected 2): warnings={w_warn}")

        # 5. Valid node-to-node connector must produce zero errors/warnings
        vc = Path(tmp) / "valid_conn.svg"
        vc.write_text(VALID_CONN_SVG, encoding="utf-8")
        e_vc, w_vc, _ = verify_svg.validate_svg(vc)
        if not e_vc and not w_vc:
            print("PASS: valid/normal node connector has zero false positives")
        else:
            failures.append(f"FAILED valid/normal connector: errors={e_vc}, warnings={w_vc}")

        # 6. Semantic role dedup + status dot exclusion
        rd = Path(tmp) / "role_dedup.svg"
        rd.write_text(ROLE_DEDUP_SVG, encoding="utf-8")
        e_rd, w_rd, _ = verify_svg.validate_svg(rd)
        if not e_rd and not w_rd:
            print("PASS: semantic_fills groups role variants and ignores status dots")
        else:
            failures.append(f"FAILED role_dedup: errors={e_rd}, warnings={w_rd}")

        # 7. Polygon (diamond) connector crossing detection
        pc = Path(tmp) / "poly_cross.svg"
        pc.write_text(POLYGON_CROSS_SVG, encoding="utf-8")
        _, w_pc, _ = verify_svg.validate_svg(pc)
        if any("crosses interior of rect" in w for w in w_pc):
            print("PASS: negative/polygon diamond crossing")
        else:
            failures.append(f"FAILED negative/polygon diamond crossing: warnings={w_pc}")

        # 8. Controlled 10px micro eyebrow + 14/12 tiers allowed with zero warnings
        mi = Path(tmp) / "micro_ok.svg"
        mi.write_text(MICRO_AND_LINT_SVG, encoding="utf-8")
        e_mi, w_mi, _ = verify_svg.validate_svg(mi)
        if not e_mi and not w_mi:
            print("PASS: micro/10px eyebrow with 14/12 tiers allowed")
        else:
            failures.append(f"FAILED micro/10px eyebrow: errors={e_mi}, warnings={w_mi}")

        # 9. Internal jargon leak & over-wide knockout warnings
        lk = Path(tmp) / "leak.svg"
        lk.write_text(LEAK_AND_KNOCKOUT_SVG, encoding="utf-8")
        _, w_lk, _ = verify_svg.validate_svg(lk)
        leak_warns = [w for w in w_lk if "Internal jargon leaked" in w]
        ko_warns = [w for w in w_lk if "Knockout <rect>" in w]
        if len(leak_warns) == 2 and len(ko_warns) == 1:
            print("PASS: lint/internal jargon leak and over-wide knockout detected")
        else:
            failures.append(f"FAILED lint/leak+knockout: warnings={w_lk}")

    # 8. Template & doc consistency checks
    import re
    legacy_tokens = ("{{mint", "{{iris", "{{amber", "{{coral", "{{gray", "#arrow-alert")
    for doc_name in ("primitives-core.md", "primitives-ext.md"):
        doc_text = (ROOT / "references" / doc_name).read_text(encoding="utf-8")
        found_legacy = [tok for tok in legacy_tokens if tok in doc_text]
        bad_fs = [m for m in re.findall(r'font-size="([^"]+)"', doc_text) if m not in ("14", "12", "10")]
        if found_legacy or bad_fs:
            failures.append(f"Doc drift in {doc_name}: legacy={found_legacy}, bad_font_sizes={bad_fs}")
        else:
            print(f"PASS: doc-consistency/{doc_name}")

    ds_text = (ROOT / "references" / "design-system.md").read_text(encoding="utf-8")
    if "| `neutral` |" in ds_text and ("#444444" in ds_text or "#7A7A7A" in ds_text):
        failures.append("Doc drift in design-system.md: stale neutral hex values found")
    else:
        print("PASS: doc-consistency/design-system.md")

    if failures:
        print("\nFAILURES:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nALL_REGRESSION_TESTS=OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
