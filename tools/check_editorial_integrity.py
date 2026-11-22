#!/usr/bin/env python3
"""Read-only smoke test for VIPACH editorial migration. Run from repository root."""
from pathlib import Path
from html.parser import HTMLParser
import json
import re

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("", "en/", "de/")
EDITORIAL = ("index.html", "bemutatkozas.html", "media-megjelenesek.html", "fotokiallitasok.html")
LEGACY = ("ajanlatkeres.html", "galeria.html", "csapatepites.html")
COMMERCIAL = re.compile(r"Szolgáltatásaink|Csapatépítés|Ajánlatot kérek|Team building|VIPACH for Business|Teambuilding", re.I)
errors = []

class CheckHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}
        self.links = []
        self.lang = None
        self.canonical = False
        self.canonical_url = None
        self.alts = set()
        self.alt_urls = {}
        self.noindex = False
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        self.tags[tag] = self.tags.get(tag, 0) + 1
        if tag == "html": self.lang = values.get("lang")
        if tag == "a" and "href" in values: self.links.append(values["href"])
        if tag == "link":
            if values.get("rel") == "canonical":
                self.canonical = True
                self.canonical_url = values.get("href")
            if values.get("rel") == "alternate" and "hreflang" in values:
                self.alts.add(values["hreflang"])
                self.alt_urls[values["hreflang"]] = values.get("href")
        if tag == "meta" and values.get("name") == "robots" and "noindex" in values.get("content", ""):
            self.noindex = True

for folder in LANGS:
    for file in EDITORIAL:
        p = ROOT / folder / file
        if not p.exists():
            errors.append(f"Missing editorial page {p}")
            continue
        s = p.read_text(encoding="utf-8")
        t = CheckHTML()
        t.feed(s)
        for tag in ("html", "main", "header", "footer", "h1"):
            if t.tags.get(tag) != 1:
                errors.append(f"{p}: {tag} count = {t.tags.get(tag)}")
        if COMMERCIAL.search(s):
            errors.append(f"{p}: retired commercial phrase")
        if not t.canonical or not {"hu", "en", "de-AT"} <= t.alts:
            errors.append(f"{p}: missing canonical/hreflang")
        expected_hu_url = "https://www.vipach.at/" + ("" if file == "index.html" else file)
        if t.alt_urls.get("x-default") != expected_hu_url:
            errors.append(f"{p}: x-default must resolve to the HU canonical: {expected_hu_url}")
        expected_local = "https://www.vipach.at/" + folder + ("" if file == "index.html" else file)
        if t.canonical_url != expected_local:
            errors.append(f"{p}: canonical mismatch: {t.canonical_url} vs {expected_local}")
        if t.noindex:
            errors.append(f"{p}: editorial page noindexed")
        if file == "fotokiallitasok.html":
            for name in ("As I Like It Austria", "SPONTÁN"):
                if name not in s: errors.append(f"{p}: missing {name}")
            if not ('eletemkepe/' in s and 'asilikeit/' in s):
                errors.append(f"{p}: missing exhibition links")
    for file in LEGACY:
        p = ROOT / folder / file
        s = p.read_text(encoding="utf-8")
        if 'noindex,follow' not in s or 'http-equiv="refresh"' not in s:
            errors.append(f"{p}: unsafe legacy landing page")

# The sitemap must be language-complete and must exclude retired commercial routes.
import xml.etree.ElementTree as ET
sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
if any(("/" + old) in sitemap for old in LEGACY):
    errors.append("Sitemap still contains retired services")
try:
    tree = ET.fromstring(sitemap)
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9",
          "x": "http://www.w3.org/1999/xhtml"}
    records = tree.findall("s:url", ns)
    if len(records) != 39:
        errors.append(f"Sitemap expected 39 live language URLs, got {len(records)}")
    for rec in records:
        codes = {x.attrib.get("hreflang") for x in rec.findall("x:link", ns)}
        if not {"hu", "en", "de-AT", "x-default"} <= codes:
            errors.append("Sitemap missing required hreflang alternates")
        alternates = {x.attrib.get("hreflang"): x.attrib.get("href") for x in rec.findall("x:link", ns)}
        if alternates.get("x-default") != alternates.get("hu"):
            errors.append("Sitemap x-default must match HU canonical")
except ET.ParseError as e:
    errors.append(f"Invalid sitemap XML: {e}")

# Navigation must remain usable on narrow screens: the stylesheet hides .nav-links
# below 780px until the existing menu-toggle JavaScript opens it.
for folder in LANGS:
    for filename in ("index.html", "bemutatkozas.html", "events.html", "photostudio.html", "fotoklub.html", "kapcsolat.html", "impresszum.html", "adatvedelem.html", "ai-trust.html"):
        p = ROOT / folder / filename
        content = p.read_text(encoding="utf-8")
        t = CheckHTML()
        t.feed(content)
        if 'class="menu-toggle"' not in content or 'id="site-nav"' not in content:
            errors.append(f"{p}: mobile navigation button or target missing")
        if 'js/main.js' not in content:
            errors.append(f"{p}: mobile navigation handler missing")
        # Every site-owned navigation URL must resolve inside the static repository.
        from urllib.parse import urlsplit
        for href in t.links:
            if href.startswith(("http:", "https:", "mailto:", "tel:", "data:", "#", "javascript:")):
                continue
            location = urlsplit(href).path
            if not location:
                continue
            resolved = (ROOT / location.lstrip("/")) if location.startswith("/") else (p.parent / location)
            if location.endswith("/"):
                resolved = resolved / "index.html"
            if not resolved.exists():
                errors.append(f"{p}: broken local link {href}")
        header = re.search('<header[^>]*>.*?</header>', content, re.S)
        footer = re.search('<footer[^>]*>.*?</footer>', content, re.S)
        for area in (header, footer):
            if not area or COMMERCIAL.search(area.group()):
                errors.append(f"{p}: missing or commercial site chrome")
        if '<h4>' in (footer.group() if footer else ''):
            errors.append(f"{p}: footer heading hierarchy regression")

# Audit Commons provenance and first-party image references; no remote hotlinking.
import hashlib
provenance = json.loads((ROOT / "data/logo-provenance.json").read_text(encoding="utf-8"))
origin = ROOT / "images/logo-wikimedia.jpg"
optimized = ROOT / "images/logo-wikimedia.webp"
if provenance.get("license") != "CC0":
    errors.append("Official Wikimedia VIPACH logo is not source-verified CC0")
if not origin.exists() or hashlib.sha256(origin.read_bytes()).hexdigest() != provenance.get("sha256"):
    errors.append("Original Wikimedia logo checksum mismatch")
if not optimized.exists() or optimized.stat().st_size != provenance.get("web_image_bytes"):
    errors.append("WebP logo derivative missing or does not match provenance")
for folder in LANGS:
    for filename in ("index.html", "bemutatkozas.html", "events.html", "fotoklub.html",
                     "photostudio.html", "kapcsolat.html", "media-megjelenesek.html", "fotokiallitasok.html", "impresszum.html", "adatvedelem.html", "ai-trust.html"):
        p = ROOT / folder / filename
        data = p.read_text(encoding="utf-8")
        images = re.findall(r'<img[^>]+src="([^"]*logo-wikimedia[.]webp)"', data)
        if len(images) != 1:
            errors.append(f"{p}: expected exactly one first-party Commons logo, got {len(images)}")
        for img in images:
            if not (p.parent / img).resolve().is_file():
                errors.append(f"{p}: missing logo asset {img}")
    for slug in ("eletemkepe", "asilikeit"):
        p = ROOT / folder / slug / "index.html"
        data = p.read_text(encoding="utf-8")
        images = re.findall(r'<img[^>]+src="([^"]*logo-wikimedia[.]webp)"', data)
        if len(images) != 1:
            errors.append(f"{p}: expected one official logo image")
        for img in images:
            if not (p.parent / img).resolve().is_file():
                errors.append(f"{p}: wrong relative logo path: {img}")
        if 'hreflang="de-AT"' not in data or 'hreflang="x-default"' not in data:
            errors.append(f"{p}: missing exhibition language metadata")
        for code in ("", "en/", "de/"):
            target = "/" + code + slug + "/"
            if f'href="{target}"' not in data:
                errors.append(f"{p}: language switch should preserve exhibition {target}")

# 2025 exhibition inventory: artist credit attached, or VIPACH license when unidentified.
ALLOWED_RIGHTS = {"artist-attributed", "vipach-licensed"}
works_catalog = json.loads((ROOT / "data/exhibition-works-2025.json").read_text(encoding="utf-8"))
if works_catalog.get("publicReleaseApproved") is not True:
    errors.append("Work catalogue must be owner-approved for public credit release")
if not works_catalog.get("ownerRightsDecision"):
    errors.append("Owner rights decision metadata missing from exhibition works catalogue")
if len(works_catalog.get("exhibitions", [])) != 2:
    errors.append("Expected both historical exhibition galleries")
for exhibition in works_catalog.get("exhibitions", []):
    if exhibition.get("candidateWorkCount") != 20 or len(exhibition.get("works", [])) != 20:
        errors.append(f"{exhibition.get('exhibitionId')}: expected 20 gallery-specific images")
    if exhibition.get("commonSiteImagesExcluded") != 14:
        errors.append(f"{exhibition.get('exhibitionId')}: shared site images not filtered")
    vipach_count = 0
    for work in exhibition.get("works", []):
        local = ROOT / work["image"]["path"].lstrip("/")
        if not local.is_file() or local.stat().st_size != work["image"]["bytes"]:
            errors.append(f"Mirror image unavailable: {local}")
        status = work.get("rights", {}).get("status")
        if status not in ALLOWED_RIGHTS:
            errors.append(f"Missing final rights status: {work['id']}")
        credit = work.get("creditLine") or {}
        if not all(credit.get(lang) for lang in ("hu", "en", "de")):
            errors.append(f"Missing trilingual credit line: {work['id']}")
        if status == "artist-attributed":
            if not work.get("artistName"):
                errors.append(f"Artist-attributed work without artistName: {work['id']}")
        if status == "vipach-licensed":
            vipach_count += 1
            if work.get("artistName"):
                errors.append(f"VIPACH-licensed work still carries artistName: {work['id']}")
            holder = (work.get("rights") or {}).get("rightsHolder", "")
            if "VIPACH" not in holder:
                errors.append(f"VIPACH license missing VIPACH rightsHolder: {work['id']}")
    if exhibition.get("vipachLicensedCount") != vipach_count:
        errors.append(f"{exhibition.get('exhibitionId')}: vipachLicensedCount mismatch")
    # Public exhibition pages must show the credited works gallery.
    for folder in ("", "en", "de"):
        page = (
            ROOT / exhibition["exhibitionId"] / "index.html"
            if folder == ""
            else ROOT / folder / exhibition["exhibitionId"] / "index.html"
        )
        body = page.read_text(encoding="utf-8") if page.is_file() else ""
        if "vipach-works-gallery:start" not in body or "works-gallery" not in body:
            errors.append(f"{page}: credited works gallery missing")
for folder in LANGS:
    preview = ROOT / folder / "review/index.html"
    if not preview.is_file():
        errors.append(f"Missing trilingual curatorial preview: {preview}")
        continue
    body = preview.read_text(encoding="utf-8")
    if 'noindex,nofollow' not in body or '/js/exhibition-review.js' not in body:
        errors.append(f"{preview}: gallery preview not properly gated")

# Validate the authenticated Wix CMS export against the locally mirrored artwork gallery.
wix_stage = json.loads((ROOT / "data/wix-2025-artworks-staging.json").read_text(encoding="utf-8"))
wix_text = json.loads((ROOT / "data/2025-artwork-text-staging.json").read_text(encoding="utf-8"))
wix_candidates = json.loads((ROOT / "data/2025-artwork-candidates.json").read_text(encoding="utf-8"))
if len(wix_stage.get("records", [])) != 34 or len(wix_text.get("records", [])) != 34:
    errors.append("Wix published CMS records/texts should both cover 34 records")
wix_ids = {x["recordId"] for x in wix_stage.get("records", [])}
if wix_ids != {x["wixItemId"] for x in wix_text.get("records", [])}:
    errors.append("CMS artwork descriptions and source image records disagree")
if wix_stage.get("mediaVerification", {}).get("verified") != 78:
    errors.append("Expected 78 source-file-verified Wix media IDs")
if wix_stage.get("detectedSharedPlaceholder", {}).get("count") != 23:
    errors.append("Shared repeated second-image Wix placeholder not excluded")
bad = [w["artworkCandidateId"] for w in wix_candidates.get("records", [])
       if w.get("imageFileId") == wix_stage.get("detectedSharedPlaceholder", {}).get("mediaId")]
if bad:
    errors.append("Shared Wix placeholder was counted as real artwork: " + ", ".join(bad))
reconciliation = works_catalog.get("cmsReconciliation", {}).get("audit", {})
if reconciliation.get("sourceGalleryImages") != 40:
    errors.append("Expected 40 gallery-specific images in source archival catalogue")
if reconciliation.get("mediaMatchedToCms", 0) + reconciliation.get("missingCmsMediaMatch", 0) != 40:
    errors.append("CMS reconciliation no longer covers all 40 gallery images")
if reconciliation.get("mediaMatchedToCms") != 37:
    errors.append("CMS-to-gallery source matches have changed; repeat reconciliation audit")
for exhibition in works_catalog.get("exhibitions", []):
    for work in exhibition.get("works", []):
        provenance = work.get("cmsProvenance")
        if not provenance or not provenance.get("status"):
            errors.append(f"{work.get('id')}: CMS source reconciliation evidence missing")

archive = json.loads((ROOT / "data/exhibitions.json").read_text(encoding="utf-8"))
roster = json.loads((ROOT / "data/artist-roster-2025.json").read_text(encoding="utf-8"))
slugs = [e["slug"] for e in archive.get("exhibitions", [])]
required_slugs = {
    "touch-2-0", "en-a-no", "famme-fatale", "asilikeit", "eletemkepe",
    "spontan-2026", "eletem-kepe-2-0", "famme-fatale-2-0",
}
if not required_slugs.issubset(set(slugs)):
    errors.append(f"Exhibition inventory missing required slugs: {sorted(required_slugs - set(slugs))}")
assert len(roster["exhibitions"]) == 2
documented_2025 = {e["slug"]: e for e in archive["exhibitions"] if e["slug"] in ("eletemkepe", "asilikeit")}
if len(documented_2025) != 2:
    errors.append("2025 documented exhibitions missing from expanded inventory")
for entry in roster["exhibitions"]:
    old = documented_2025.get(entry["exhibitionId"])
    if not old or len(old["artists"]) != entry["profileCount"]:
        errors.append(f"Artist roster mismatch: {entry['exhibitionId']}")
aslike = next(x for x in archive["exhibitions"] if x["slug"] == "asilikeit")
if len(aslike["artists"]) != 19 or aslike["artists"][-1]["name"] != "Norbert Bánhalmi":
    errors.append("Original 19th artist credit missing")
spontan = next((x for x in archive["exhibitions"] if x["slug"] == "spontan-2026"), None)
if not spontan or "dateNotes" not in spontan:
    errors.append("SPONTÁN inventory must document Wix Nov 22 vs Exhibition Nov 21 closing-date reconciliation")
planned = [e for e in archive["exhibitions"] if e.get("status") == "planned"]
if len(planned) < 2:
    errors.append("Planned 2027 exhibitions missing from inventory")
for e in planned:
    if e.get("attributionScope", "").find("not") < 0 and "planned" not in (e.get("attributionScope") or ""):
        errors.append(f"{e.get('slug')}: planned exhibition must be marked non-realised")
# Partner integrity: verified source asset, distinct professional and exhibition roles.
partner_file = ROOT / "data/partners.json"
if not partner_file.exists():
    errors.append("Source-qualified partner registry missing")
else:
    partner_data = json.loads(partner_file.read_text(encoding="utf-8"))
    rels = {r.get("id"): r for r in partner_data.get("relationships", [])}
    if rels.get("om-system-vipach", {}).get("role") != "professional-partner":
        errors.append("OM SYSTEM professional partner role missing")
    if rels.get("om-system-shop-spontan-2026", {}).get("role") != "featured-exhibition-supporter":
        errors.append("SPONTÁN event sponsor has been conflated with the brand partner")

mark_file = ROOT / "images/om-system-partner.svg"
if not mark_file.exists() or 'aria-label="OM SYSTEM"' not in mark_file.read_text(encoding="utf-8"):
    errors.append("Provenance-linked OM SYSTEM SVG missing")

for folder in LANGS:
    for filename in ("index.html", "bemutatkozas.html"):
        path = ROOT / folder / filename
        body = path.read_text(encoding="utf-8")
        if body.count('id="vipach-partner-heading"') != 1:
            errors.append(f"{path}: partner block absent or duplicated")
        if "om-system-partner.svg" not in body or "https://www.omsystem.com/en/" not in body:
            errors.append(f"{path}: logo / official brand destination missing")
        if "https://omsystemshop.hu/" not in body or "https://exhibition.vipach.at/" not in body:
            errors.append(f"{path}: distinct SPONTÁN supporter evidence missing")
    index_html = (ROOT / folder / "fotokiallitasok.html").read_text(encoding="utf-8")
    if "SPONTÁN" not in index_html or "https://omsystemshop.hu/" not in index_html:
        errors.append(f"{folder} exhibition index missing SPONTÁN sponsor attribution")

if errors:
    print("\n".join(errors))
    raise SystemExit(1)
print("PASS: three-language editorial/site navigation, 40 curated image candidates, 39 sitemap URLs and authentic Commons logo")
