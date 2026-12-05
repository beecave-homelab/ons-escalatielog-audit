#!/usr/bin/env bash
set -euo pipefail

# Script Description: Check that all text in docs/assets/*.svg stays within the viewBox.
# Author: beecave-homelab
# Version: 0.1.0
# License: MIT
# Creation Date: 21/09/2026
# Last Modified: 21/10/2026
# Usage: scripts/check-svg-text-bounds.sh [svg-path...]  (default: docs/assets/*.svg)
#
# Prevents a regression of issue #10 (labels clipped mid-word).
# Text is measured in root coordinates, so transforms on <g> count.

cd "$(dirname "$0")/.."

python - "$@" <<'PY'
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from scripts.browser_test_transport import BrowserTestTransport
from scripts.test_browser import BrowserSetupError, launch_browser

patterns = sys.argv[1:] or ["docs/assets/*.svg"]
files = []
for pat in patterns:
    p = Path(pat)
    if p.is_file():
        files.append(p)
    else:
        files.extend(Path(".").glob(pat))
files = sorted(set(files))
if not files:
    print("Geen SVG-bestanden gevonden.", file=sys.stderr)
    sys.exit(2)


failures = []
with sync_playwright() as pw, BrowserTestTransport() as transport:
    try:
        browser = launch_browser(pw)
    except BrowserSetupError as error:
        print(f"[svg-tekstcontrole] Fout: {error}", file=sys.stderr)
        sys.exit(2)
    for path in files:
        page = browser.new_page()
        transport.navigate(page, path)
        problems = page.evaluate(
            """() => {
              const svg = document.querySelector("svg");
              if (!svg) return [{t: "<geen svg-root>"}];
              const vb = svg.viewBox.baseVal;
              if (!vb.width || !vb.height) return [{t: "geen viewBox"}];
              const bad = [];
              for (const t of svg.querySelectorAll("text")) {
                const m = svg.getScreenCTM().inverse().multiply(t.getScreenCTM());
                const bb = t.getBBox();
                const xs = [], ys = [];
                for (const [x, y] of [[bb.x, bb.y], [bb.x + bb.width, bb.y],
                                     [bb.x, bb.y + bb.height],
                                     [bb.x + bb.width, bb.y + bb.height]]) {
                  const p = new DOMPoint(x, y).matrixTransform(m);
                  xs.push(p.x);
                  ys.push(p.y);
                }
                const minx = Math.min(...xs), maxx = Math.max(...xs);
                const miny = Math.min(...ys), maxy = Math.max(...ys);
                if (minx < vb.x - 0.01 || maxx > vb.x + vb.width + 0.01
                    || miny < vb.y - 0.01 || maxy > vb.y + vb.height + 0.01) {
                  bad.push({t: t.textContent.trim(),
                            minx, maxx, miny, maxy,
                            vbx: vb.x, vby: vb.y, vbw: vb.width, vbh: vb.height});
                }
              }
              return bad;
            }"""
        )
        page.close()
        if problems:
            failures.append((path, problems))

    browser.close()
    print(f"[svg-tekstcontrole] Transport {transport.selected}: {transport.reason}.")

if failures:
    for path, problems in failures:
        for p in problems:
            if "minx" not in p:
                print(f"[FAIL] {path}: {p['t']}")
            else:
                print(
                    f"[FAIL] {path}: tekst buiten viewBox: {p['t']!r} "
                    f"(tekst x=[{p['minx']:.2f}..{p['maxx']:.2f}] "
                    f"y=[{p['miny']:.2f}..{p['maxy']:.2f}]; "
                    f"viewBox x=[{p['vbx']}..{p['vbx'] + p['vbw']}] "
                    f"y=[{p['vby']}..{p['vby'] + p['vbh']}])"
                )
    sys.exit(1)

print(f"[svg-tekstcontrole] {len(files)} SVG-bestanden gecontroleerd: alle tekst binnen de viewBox.")
PY
