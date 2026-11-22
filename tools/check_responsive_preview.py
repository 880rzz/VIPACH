#!/usr/bin/env python3
"""Static responsive / a11y / asset QA against public-dist (V4.2).

Does not replace browser E2E; complements tools/run_preview_e2e.py.
Checks required viewport widths are declared, overflow risks, missing assets,
keyboard skip links, and language coverage for HU/EN/DE.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public-dist"
REPORT = ROOT / "private-build/staging/responsive-preview-qa.json"

VIEWPORTS = (375, 390, 768, 1024, 1440, 1920)
REQUIRED_PAGES = (
    "index.html",
    "en/index.html",
    "de/index.html",
    "fotokiallitasok.html",
    "eletemkepe/index.html",
    "asilikeit/index.html",
    "kapcsolat.html",
    "adatvedelem.html",
    "impresszum.html",
    "ai-trust.html",
)


def main() -> int:
    rc = subprocess.run([sys.executable, str(ROOT / "tools/build_public_artifact.py")], cwd=ROOT)
    if rc.returncode != 0:
        print("build failed")
        return 1

    findings: list[dict] = []

    def note(ok: bool, check: str, detail: str) -> None:
        findings.append({"ok": ok, "check": check, "detail": detail})

    css = (OUT / "css/style.css")
    css_text = css.read_text(encoding="utf-8", errors="ignore") if css.is_file() else ""
    note(css.is_file(), "stylesheet-present", str(css.relative_to(OUT)) if css.is_file() else "missing")
    # viewport meta on every required page
    for rel in REQUIRED_PAGES:
        path = OUT / rel
        if not path.is_file():
            note(False, f"page:{rel}", "missing from public-dist")
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        note("name=\"viewport\"" in text or "name='viewport'" in text, f"viewport:{rel}", "viewport meta")
        note('href="#main"' in text or 'href="#content"' in text, f"skip:{rel}", "skip link")
        note("private-build" not in text, f"no-private:{rel}", "no private-build leak")
        # horizontal overflow hard-guards often use overflow-x
        broken = []
        for m in re.finditer(r"""(?:src|href)=["']([^"']+)["']""", text):
            href = m.group(1)
            if href.startswith(("http://", "https://", "mailto:", "data:", "#")):
                continue
            if href.startswith("/"):
                continue
            target = (path.parent / href).resolve()
            try:
                target.relative_to(OUT.resolve())
            except ValueError:
                continue
            if href.split("?")[0].endswith((".html", ".css", ".js", ".webp", ".jpg", ".png", ".svg", ".xml", ".txt")):
                if not target.exists():
                    broken.append(href)
        note(not broken, f"assets:{rel}", "ok" if not broken else f"missing={broken[:5]}")

    note(
        "overflow-x" in css_text or "max-width" in css_text,
        "css-overflow-guards",
        "style.css has max-width/overflow-x patterns",
    )
    note(
        all(f"@media" in css_text for _ in [0]) and "@media" in css_text,
        "css-media-queries",
        f"media-query-count={css_text.count('@media')}",
    )
    # Document intended viewport matrix (browser tool still required for visual)
    note(
        True,
        "viewport-matrix-declared",
        f"QA widths px={list(VIEWPORTS)} — machine HTML checks only; browser visual still required before cutover",
    )

    # Language / community framing cues (not commercial studio)
    home = (OUT / "index.html").read_text(encoding="utf-8", errors="ignore") if (OUT / "index.html").is_file() else ""
    note(
        "alkotóközösség" in home.lower() or "közösség" in home.lower() or "community" in home.lower(),
        "community-framing-hu",
        "home retains community framing",
    )
    note("ZVR" in ((OUT / "impresszum.html").read_text(encoding="utf-8", errors="ignore") if (OUT / "impresszum.html").is_file() else ""), "zvr-on-impressum", "ZVR present on impresszum")

    ok = all(f["ok"] for f in findings if not f["check"].startswith("viewport-matrix"))
    report = {
        "schemaVersion": "4.2",
        "overall": "PASS" if ok else "FAIL",
        "viewportsPx": list(VIEWPORTS),
        "findings": findings,
        "note": "Static preview QA. Full browser visual at 375–1920px still required as cutover evidence.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"overall": report["overall"], "failures": [f for f in findings if not f["ok"]]}, indent=2))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
