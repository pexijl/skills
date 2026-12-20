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
  <path d="M 10,10 L 450,10" fill="none" stroke="#1A1A1A" stroke-width="1" />
  <ellipse cx="395" cy="100" rx="20" ry="10" fill="#EFEFEF" stroke="#5E5E5E" stroke-width="1" />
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
            ("bezier path crossing", "Connector <path> (20,100)->(380,100) crosses interior" in joined_w),
            ("node-node overlap", "Node rects overlap" in joined_w),
            ("connector-text collision", "crosses text 'CollisionText'" in joined_w),
        ]
        for label, ok in checks:
            if ok:
                print(f"PASS: negative/{label}")
            else:
                failures.append(f"FAILED negative/{label}\n  errors={errs}\n  warnings={warns}")

    if failures:
        print("\nFAILURES:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nALL_REGRESSION_TESTS=OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
