#!/usr/bin/env python3
"""Build URL redirect matrix from Wix sitemap inventory (V4.2).

Emits docs/URL_REDIRECT_MAP.csv + docs/REDIRECT_LAYER.md + redirects/proposed.json.
Does not activate www DNS or production redirects.
planned-* statuses are never treated as PASS by preflight.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "private-build/staging/wix-url-inventory.json"
OUT_CSV = ROOT / "docs/URL_REDIRECT_MAP.csv"
OUT_JSON = ROOT / "redirects/proposed.json"
OUT_DOC = ROOT / "docs/REDIRECT_LAYER.md"

# Static page mapping from Wix path → GitHub Pages static file (when exists)
STATIC_MAP = {
    "/": "index.html",
    "/bemutatkozas": "bemutatkozas.html",
    "/fotokiallitasok": "fotokiallitasok.html",
    "/fotoklub": "fotoklub.html",
    "/kapcsolat": "kapcsolat.html",
    "/media-megjelenesek": "media-megjelenesek.html",
    "/events": "events.html",
    "/photostudio": "photostudio.html",
    "/galeria": "galeria.html",
    "/csapatepites": "csapatepites.html",
    "/ajanlatkeres": "ajanlatkeres.html",
    "/asilikeit": "asilikeit/",
    "/eletemkepe": "eletemkepe/",
    "/ai-trust": "ai-trust.html",
    "/kapcsolat/impresszum": "impresszum.html",
}


def path_of(url: str) -> str:
    return "/" + url.split("://", 1)[-1].split("/", 1)[-1].rstrip("/") if "://" in url else url


def main() -> int:
    inv = json.loads(INV.read_text(encoding="utf-8")) if INV.is_file() else {"urls": []}
    rows = []
    # language query variants
    rows.append(
        {
            "old_url": "https://www.vipach.at/",
            "new_url": "https://www.vipach.at/",
            "status": "keep",
            "notes": "Home HU — same host after cutover",
            "http_status_proven": "",
        }
    )
    rows.append(
        {
            "old_url": "https://www.vipach.at/?lang=en-GB",
            "new_url": "https://www.vipach.at/en/",
            "status": "planned-308",
            "notes": "Requires redirect layer; not proven PASS",
            "http_status_proven": "",
        }
    )
    rows.append(
        {
            "old_url": "https://www.vipach.at/?lang=de",
            "new_url": "https://www.vipach.at/de/",
            "status": "planned-308",
            "notes": "Requires redirect layer; not proven PASS",
            "http_status_proven": "",
        }
    )

    for url in inv.get("urls") or []:
        path = "/" + url.split("vipach.at", 1)[-1].lstrip("/")
        path_norm = path.rstrip("/") or "/"
        if path_norm in {"/", ""}:
            continue
        if path_norm.startswith("/artist/"):
            rows.append(
                {
                    "old_url": url,
                    "new_url": "",
                    "status": "gap",
                    "notes": "Dynamic artist profile — retention/redirect policy undecided; do not invent targets",
                    "http_status_proven": "",
                }
            )
        elif "/blog" in path_norm or path_norm.startswith("/post"):
            rows.append(
                {
                    "old_url": url,
                    "new_url": "",
                    "status": "gap",
                    "notes": "Blog/content retention decision required",
                    "http_status_proven": "",
                }
            )
        elif path_norm.startswith("/event-details") or path_norm == "/event-list":
            rows.append(
                {
                    "old_url": url,
                    "new_url": "https://www.vipach.at/events.html",
                    "status": "planned-308",
                    "notes": "Wix Events deep link → static events hub (unproven until redirect layer live)",
                    "http_status_proven": "",
                }
            )
        elif path_norm in STATIC_MAP:
            target = STATIC_MAP[path_norm]
            new = "https://www.vipach.at/" + target.lstrip("/")
            local = ROOT / target.rstrip("/")
            exists = local.exists() or (ROOT / target).exists() or (ROOT / target.rstrip("/")).exists()
            # also .html files
            if not exists and not target.endswith("/"):
                exists = (ROOT / target).is_file()
            if target.endswith("/"):
                exists = (ROOT / target / "index.html").is_file() or (ROOT / target.rstrip("/")).is_dir()
            rows.append(
                {
                    "old_url": url,
                    "new_url": new,
                    "status": "planned-308" if exists else "gap",
                    "notes": (
                        "Static target present in repo; redirect not proven on www"
                        if exists
                        else "Mapped path missing local target"
                    ),
                    "http_status_proven": "",
                }
            )
        elif path_norm.startswith("/fotokiallitasok/"):
            rows.append(
                {
                    "old_url": url,
                    "new_url": "https://www.vipach.at/fotokiallitasok.html",
                    "status": "planned-308",
                    "notes": "Historical show path → exhibitions index (unproven)",
                    "http_status_proven": "",
                }
            )
        else:
            rows.append(
                {
                    "old_url": url,
                    "new_url": "",
                    "status": "gap",
                    "notes": "Unclassified Wix URL — needs editorial decision",
                    "http_status_proven": "",
                }
            )

    # dedupe by old_url
    seen = set()
    deduped = []
    for r in rows:
        if r["old_url"] in seen:
            continue
        seen.add(r["old_url"])
        deduped.append(r)

    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(
            fh, fieldnames=["old_url", "new_url", "status", "notes", "http_status_proven"]
        )
        w.writeheader()
        w.writerows(deduped)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    proposed = [
        {"from": r["old_url"], "to": r["new_url"], "status": r["status"]}
        for r in deduped
        if r["status"].startswith("planned") and r["new_url"]
    ]
    OUT_JSON.write_text(
        json.dumps(
            {
                "schemaVersion": "4.2",
                "activation": "NOT_ACTIVE_ON_WWW",
                "mechanism": "To be served by edge/redirect layer at cutover (GitHub Pages alone lacks general 301). Candidates: Cloudflare Redirect Rules or dedicated redirect worker in front of Pages.",
                "rules": proposed,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    gaps = sum(1 for r in deduped if "gap" in r["status"])
    planned = sum(1 for r in deduped if r["status"].startswith("planned"))
    OUT_DOC.write_text(
        f"""# Redirect layer (V4.2)

**Activation:** NOT active on www.vipach.at.

## Why
GitHub Pages does not provide general-purpose server-side 301/308 for arbitrary legacy Wix paths. A separate redirect layer is required at cutover (e.g. Cloudflare Redirect Rules, or a tiny Workers/proxy front).

## Inventory source
Wix sitemap crawl → `private-build/staging/wix-url-inventory.json` ({inv.get('count', 0)} URLs).

## Matrix
`docs/URL_REDIRECT_MAP.csv` — **{len(deduped)}** rows; gaps={gaps}; planned_unproven={planned}; proven HTTP=0.

## Rule
`planned-308` / `planned-301` is **never** preflight PASS. PASS requires live proven status codes after the redirect layer is enabled on a non-www preview host (not done in V4.2).

## Proposed rules file
`redirects/proposed.json` (inactive).
""",
        encoding="utf-8",
    )
    print(f"redirect matrix rows={len(deduped)} gaps={gaps} planned={planned}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
