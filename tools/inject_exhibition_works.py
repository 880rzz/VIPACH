#!/usr/bin/env python3
"""Inject credited artwork galleries for works approved for public display only."""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATHS = (
    ROOT / "private-build/staging/exhibition-works-2025.json",
    ROOT / "data/exhibition-works-2025.json",
)

HEADINGS = {
    "hu": ("Kiállított művek", "Alkotó"),
    "en": ("Exhibited works", "Artist"),
    "de": ("Ausgestellte Werke", "Kunstschaffende"),
}

MARKER_START = "<!-- vipach-works-gallery:start -->"
MARKER_END = "<!-- vipach-works-gallery:end -->"
NOTE = {
    "hu": "Csak a publikálásra jóváhagyott művek jelennek meg. A jogi felülvizsgálat alatt álló képek visszatartva.",
    "en": "Only works approved for publication are shown. Images under rights review are withheld.",
    "de": "Nur zur Veröffentlichung freigegebene Werke werden gezeigt. Bilder in der Rechteprüfung bleiben zurückgehalten.",
}


def load_catalog() -> dict:
    for path in CATALOG_PATHS:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit("exhibition works catalogue not found in private-build/staging or data/")


def credit_for(work: dict, lang: str) -> str:
    line = (work.get("creditLine") or {}).get(lang)
    if line:
        return line
    name = work.get("creatorName") or work.get("artistName")
    return f"{HEADINGS[lang][1]}: {name}" if name else HEADINGS[lang][1]


def is_public(work: dict) -> bool:
    return (
        work.get("publicationStatus") == "approved-for-public-display"
        and work.get("publicReleaseApproved") is True
        and bool(work.get("creatorName") or work.get("artistName"))
    )


def gallery_html(exhibition_id: str, lang: str, asset_prefix: str, catalog: dict) -> str:
    group = next(x for x in catalog["exhibitions"] if x["exhibitionId"] == exhibition_id)
    heading, _ = HEADINGS[lang]
    works = [w for w in group["works"] if is_public(w)]
    figures = []
    for work in sorted(
        works,
        key=lambda w: (w.get("displayOrder") is None, w.get("displayOrder") or 0, w.get("id") or ""),
    ):
        img = work["image"]
        src = img["path"]
        if src.startswith("/"):
            src = asset_prefix + src.lstrip("/")
        name = work.get("creatorName") or work.get("artistName") or "VIPACH archive"
        alt = escape(f"{HEADINGS[lang][1]} — {name}")
        credit = escape(credit_for(work, lang))
        holder = escape(work.get("copyrightHolder") or name)
        figures.append(
            "<figure class=\"work-card\" data-publication-status=\""
            + escape(work.get("publicationStatus") or "")
            + "\">"
            + f'<img src="{escape(src)}" alt="{alt}" width="{img["width"]}" height="{img["height"]}" '
            + 'loading="lazy" decoding="async">'
            + "<figcaption>"
            + f'<span class="work-credit">{credit}</span>'
            + f'<span class="work-rights-holder">{escape("© ")}{holder}</span>'
            + "</figcaption></figure>"
        )
    withheld = sum(1 for w in group["works"] if not is_public(w))
    note = escape(NOTE[lang])
    if withheld:
        note += " "
        note += escape(
            {
                "hu": f"Visszatartott képek: {withheld}.",
                "en": f"Withheld images: {withheld}.",
                "de": f"Zurückgehaltene Bilder: {withheld}.",
            }[lang]
        )
    return (
        f"{MARKER_START}"
        f'<div class="prose"><h2>{escape(heading)}</h2><p class="works-policy">{note}</p></div>'
        f'<div class="works-gallery">{"".join(figures)}</div>'
        f"{MARKER_END}"
    )


def inject(path: Path, exhibition_id: str, lang: str, asset_prefix: str, catalog: dict) -> None:
    html = path.read_text(encoding="utf-8")
    block = gallery_html(exhibition_id, lang, asset_prefix, catalog)
    if MARKER_START in html and MARKER_END in html:
        html = re.sub(
            re.escape(MARKER_START) + r".*?" + re.escape(MARKER_END),
            block,
            html,
            count=1,
            flags=re.S,
        )
    else:
        anchors = {
            "hu": '<div class="prose"><h2>Kapcsolódó domainek és forrásoldalak</h2>',
            "en": '<div class="prose"><h2>Related domains and source pages</h2>',
            "de": '<div class="prose"><h2>Verknüpfte Domains und Quellseiten</h2>',
        }
        anchor = anchors[lang]
        if anchor not in html:
            html = html.replace("</section></main>", block + "</section></main>", 1)
        else:
            html = html.replace(anchor, block + anchor, 1)
    path.write_text(html, encoding="utf-8")


def main() -> None:
    catalog = load_catalog()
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
        inject(path, exhibition_id, lang, prefix, catalog)
    print(f"Injected approved-only works galleries into {len(targets)} exhibition pages.")


if __name__ == "__main__":
    main()
