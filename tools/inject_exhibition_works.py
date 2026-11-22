#!/usr/bin/env python3
"""Inject credited artwork galleries into 2025 exhibition detail pages."""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "data/exhibition-works-2025.json").read_text(encoding="utf-8"))

HEADINGS = {
    "hu": ("Kiállított művek", "Alkotó", "Licenc / jogosult: VIPACH"),
    "en": ("Exhibited works", "Artist", "License / rights: VIPACH"),
    "de": ("Ausgestellte Werke", "Kunstschaffende", "Lizenz / Rechte: VIPACH"),
}

MARKER_START = "<!-- vipach-works-gallery:start -->"
MARKER_END = "<!-- vipach-works-gallery:end -->"


def credit_for(work: dict, lang: str) -> str:
    line = (work.get("creditLine") or {}).get(lang)
    if line:
        return line
    name = work.get("artistName")
    if name:
        return f"{HEADINGS[lang][1]}: {name}"
    return HEADINGS[lang][2]


def gallery_html(exhibition_id: str, lang: str, asset_prefix: str) -> str:
    group = next(x for x in CATALOG["exhibitions"] if x["exhibitionId"] == exhibition_id)
    heading, _, vipach_label = HEADINGS[lang]
    figures = []
    for work in sorted(group["works"], key=lambda w: (w.get("displayOrder") is None, w.get("displayOrder") or 0, w.get("id") or "")):
        img = work["image"]
        src = img["path"]
        if src.startswith("/"):
            src = asset_prefix + src.lstrip("/")
        alt_credit = work.get("artistName") or "VIPACH"
        alt = escape(f"{HEADINGS[lang][1] if work.get('artistName') else vipach_label} — {alt_credit}")
        credit = escape(credit_for(work, lang))
        rights_status = work.get("rights", {}).get("status", "")
        holder = escape(
            work.get("artistName")
            or work.get("rights", {}).get("rightsHolder")
            or "VIPACH"
        )
        figures.append(
            "<figure class=\"work-card\" data-rights=\""
            + escape(rights_status)
            + "\">"
            + f'<img src="{escape(src)}" alt="{alt}" width="{img["width"]}" height="{img["height"]}" '
            + 'loading="lazy" decoding="async">'
            + "<figcaption>"
            + f'<span class="work-credit">{credit}</span>'
            + f'<span class="work-rights-holder">{holder}</span>'
            + "</figcaption></figure>"
        )
    return (
        f"{MARKER_START}"
        f'<div class="prose"><h2>{escape(heading)}</h2></div>'
        f'<div class="works-gallery" role="list">{"".join(figures)}</div>'
        f"{MARKER_END}"
    )


def inject(path: Path, exhibition_id: str, lang: str, asset_prefix: str) -> None:
    html = path.read_text(encoding="utf-8")
    block = gallery_html(exhibition_id, lang, asset_prefix)
    if MARKER_START in html and MARKER_END in html:
        html = re.sub(
            re.escape(MARKER_START) + r".*?" + re.escape(MARKER_END),
            block,
            html,
            count=1,
            flags=re.S,
        )
    else:
        # Place after artist list, before related domains / closing prose blocks.
        anchors = {
            "hu": '<div class="prose"><h2>Kapcsolódó domainek és forrásoldalak</h2>',
            "en": '<div class="prose"><h2>Related domains and source pages</h2>',
            "de": '<div class="prose"><h2>Verknüpfte Domains und Quellseiten</h2>',
        }
        anchor = anchors[lang]
        if anchor not in html:
            # Fallback: insert before the final closing of the outer wrap section.
            html = html.replace("</section></main>", block + "</section></main>", 1)
        else:
            html = html.replace(anchor, block + anchor, 1)
    path.write_text(html, encoding="utf-8")


def main() -> None:
    targets = [
        (ROOT / "eletemkepe/index.html", "eletemkepe", "hu", "../"),
        (ROOT / "en/eletemkepe/index.html", "eletemkepe", "en", "../../"),
        (ROOT / "de/eletemkepe/index.html", "eletemkepe", "de", "../../"),
        (ROOT / "asilikeit/index.html", "asilikeit", "hu", "../"),
        (ROOT / "en/asilikeit/index.html", "asilikeit", "en", "../../"),
        (ROOT / "de/asilikeit/index.html", "asilikeit", "de", "../../"),
    ]
    for path, exhibition_id, lang, prefix in targets:
        if not path.is_file():
            raise SystemExit(f"missing {path}")
        inject(path, exhibition_id, lang, prefix)
    print(f"Injected credited works galleries into {len(targets)} exhibition pages.")


if __name__ == "__main__":
    main()
