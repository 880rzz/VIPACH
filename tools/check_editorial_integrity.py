#!/usr/bin/env python3
"""Read-only smoke test for VIPACH editorial migration. Run from repository root."""
from pathlib import Path
from html.parser import HTMLParser
import json
import re

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("", "en/", "de/")

def locale_file(folder, filename):
    return ROOT / ('hu/' if folder == '' and filename == 'index.html' else folder) / filename

EDITORIAL = ("index.html", "bemutatkozas.html", "media-megjelenesek.html", "fotokiallitasok.html", "magyar-fotografusok.html")
LEGACY = ("ajanlatkeres.html", "galeria.html", "csapatepites.html")
COMMERCIAL = re.compile(r"Szolgáltatásaink|Csapatépítés|Ajánlatot kérek|Team building|Teambuilding", re.I)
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
        p = locale_file(folder, file)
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
        expected_en_url = "https://vipach.at/en/" + ("" if file == "index.html" else file)
        if t.alt_urls.get("x-default") != expected_en_url:
            errors.append(f"{p}: x-default must resolve to the EN canonical: {expected_en_url}")
        expected_local = "https://vipach.at/" + ("hu/" if folder == "" and file == "index.html" else folder) + ("" if file == "index.html" else file)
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
        p = locale_file(folder, file)
        s = p.read_text(encoding="utf-8")
        if 'noindex,follow' not in s or 'http-equiv="refresh"' not in s:
            errors.append(f"{p}: unsafe legacy landing page")

# Legitimate external Business links are explicit, locale-bound and never club offers.
BUSINESS={'':'https://business.vipach.at/','en/':'https://business.vipach.at/en/','de/':'https://business.vipach.at/de-at/'}
for folder,target in BUSINESS.items():
    homepage=locale_file(folder,'index.html').read_text(encoding='utf-8')
    header=re.search(r'<header[^>]*>.*?</header>',homepage,re.S).group()
    about=(ROOT/folder/'bemutatkozas.html').read_text(encoding='utf-8')
    section=re.search(r'<section[^>]*id="vipach-business"[^>]*>.*?</section>',about,re.S).group()
    if 'href="'+target+'"' not in header or 'href="'+target+'"' not in section or 'Banhalmi Norbert e.U.' not in section:
        errors.append(f'{folder or "hu/"}: Business link or separate legal provider missing')
    if 'business.vipach.at' in homepage.replace(header,'',1):
        errors.append(f'{folder or "hu/"}: Business is not a homepage club offer')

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
    if len(records) != 45:
        errors.append(f"Sitemap expected 45 live language URLs, got {len(records)}")
    for rec in records:
        codes = {x.attrib.get("hreflang") for x in rec.findall("x:link", ns)}
        if not {"hu", "en", "de-AT", "x-default"} <= codes:
            errors.append("Sitemap missing required hreflang alternates")
        alternates = {x.attrib.get("hreflang"): x.attrib.get("href") for x in rec.findall("x:link", ns)}
        if alternates.get("x-default") != alternates.get("en"):
            errors.append("Sitemap x-default must match EN canonical")
except ET.ParseError as e:
    errors.append(f"Invalid sitemap XML: {e}")

# Navigation must remain usable on narrow screens: the stylesheet hides .nav-links
# below 1240px until the existing menu-toggle JavaScript opens it.
for folder in LANGS:
    for filename in ("index.html", "bemutatkozas.html", "events.html", "photostudio.html", "fotoklub.html", "kapcsolat.html", "impresszum.html", "adatvedelem.html", "ai-trust.html"):
        p = locale_file(folder, filename)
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
        p = locale_file(folder, filename)
        data = p.read_text(encoding="utf-8")
        images = re.findall(r'<img[^>]+src="([^"]*logo-wikimedia[.](?:webp|jpg))"', data)
        if not images:
            errors.append(f"{p}: missing first-party Commons logo image")
        # Header mark should appear once as webp; additional logo-wikimedia imgs are allowed only as
        # rights-safe stand-ins for unverified site photos (hero/events/studio).
        webp_imgs = [img for img in images if img.endswith(".webp")]
        if len(webp_imgs) < 1:
            errors.append(f"{p}: expected at least one logo-wikimedia.webp mark")
        for img in images:
            if not (p.parent / img).resolve().is_file():
                errors.append(f"{p}: missing logo asset {img}")
        # Unverified site photos must not remain as <img>/OG targets.
        for banned in ("hero-home.jpg", "photo-events-icerink.jpg", "photo-studio-interior.jpg"):
            if re.search(rf'<img[^>]+src="[^"]*{re.escape(banned)}"', data):
                errors.append(f"{p}: unverified site photo still referenced: {banned}")
            if re.search(rf'content="[^"]*{re.escape(banned)}"', data):
                errors.append(f"{p}: unverified site photo still used as OG/meta: {banned}")
        # Logo must not masquerade as event/studio photography.
        for m in re.finditer(r'<img\b[^>]*src="[^"]*logo-wikimedia[^"]*"[^>]*>', data, re.I):
            tag = m.group(0)
            if 'brand-logo' in tag:
                continue
            alt = re.search(r'alt="([^"]*)"', tag)
            alt_text = (alt.group(1) if alt else "").lower()
            if any(k in alt_text for k in ("stúdió", "studio", "rathaus", "téli", "winter", "fotowalk", "photo walk")):
                errors.append(f"{p}: logo used with photography alt text: {alt_text!r}")
        if "om-system-partner.svg" in data:
            errors.append(f"{p}: OM SYSTEM SVG mark published without verified logo licence — use text acknowledgment")
    for slug in ("eletemkepe", "asilikeit"):
        p = ROOT / folder / slug / "index.html"
        data = p.read_text(encoding="utf-8")
        images = re.findall(r'<img[^>]+src="([^"]*logo-wikimedia[.]webp)"', data)
        if len(images) < 1:
            errors.append(f"{p}: expected at least one official logo image")
        for img in images:
            if not (p.parent / img).resolve().is_file():
                errors.append(f"{p}: wrong relative logo path: {img}")
        if 'hreflang="de-AT"' not in data or 'hreflang="x-default"' not in data:
            errors.append(f"{p}: missing exhibition language metadata")
        from urllib.parse import urljoin
        switch = re.search(r'<nav class="language-links vip-language-nav"[^>]*>(.*?)</nav>', data, re.S)
        source = "/" + folder.strip("/") + "/" + slug + "/" if folder else "/" + slug + "/"
        actual = {
            urljoin(source, href): lang
            for href,lang in re.findall(r'<a href="([^"]+)" hreflang="([^"]+)"', switch[1] if switch else "")
        }
        for code,lang in (("", "hu"), ("en/", "en"), ("de/", "de-AT")):
            target = "/" + code + slug + "/"
            if actual.get(target) != lang:
                errors.append(f"{p}: language switch should preserve exhibition {target}")

# Staging / rights inventories must not live under public data/ or review URLs.
STAGING = ROOT / "private-build/staging"
PUBLIC_DATA_FORBIDDEN = {
    "exhibition-works-2025.json",
    "wix-2025-artworks-staging.json",
    "2025-artwork-text-staging.json",
    "2025-artwork-candidates.json",
    "artist-roster-2025.json",
}
for name in PUBLIC_DATA_FORBIDDEN:
    if (ROOT / "data" / name).exists():
        errors.append(f"Staging/rights inventory must not be public: data/{name}")
for folder in LANGS:
    preview = ROOT / folder / "review/index.html"
    if preview.exists():
        errors.append(f"Curatorial review UI must not ship publicly: {preview}")
works_catalog_path = STAGING / "exhibition-works-2025.json"
if not works_catalog_path.is_file():
    errors.append("Private staging exhibition works catalogue missing")
    works_catalog = {"exhibitions": []}
else:
    works_catalog = json.loads(works_catalog_path.read_text(encoding="utf-8"))

REQUIRED_WORK_FIELDS = (
    "creatorName",
    "creatorIdentificationStatus",
    "copyrightHolder",
    "publicationLicensee",
    "licenseType",
    "permittedUses",
    "permissionEvidence",
    "permissionSource",
    "permissionVerifiedAt",
    "editorialApproval",
    "publicationStatus",
    "publicReleaseApproved",
    "priorPublicationProvenance",
    "licenseVerificationStatus",
)
if works_catalog.get("exhibitions"):
    editorial = works_catalog.get("ownerEditorialDecision") or {}
    if editorial.get("isCopyrightEvidence") is not False:
        errors.append("Owner editorial decision must be marked isCopyrightEvidence=false")
    if editorial.get("isPublicationLicenceEvidence") is not False:
        errors.append("Owner editorial decision must be marked isPublicationLicenceEvidence=false")
    if works_catalog.get("publicationApprovalStatus") != "partial":
        errors.append("Catalogue publicationApprovalStatus must be partial until licences are verified")
    if works_catalog.get("publicReleaseApproved") is not False:
        errors.append("Catalogue publicReleaseApproved must be false while licence verification is incomplete")
    counts = works_catalog.get("releaseCounts") or {}
    if counts.get("licenceVerifiedApprovedForPublicDisplay") != 0:
        errors.append(f"Expected 0 licence-verified public works until instruments exist, got {counts}")
    if counts.get("priorWixPublicationOnlyLicenseVerificationRequired") != 37:
        errors.append(f"Expected 37 prior-Wix-only works, got {counts}")
    if counts.get("rightsReviewRequiredUnidentified") != 3:
        errors.append(f"Expected 3 unidentified withheld works, got {counts}")
    audit = works_catalog.get("licenceInstrumentAudit") or {}
    if audit.get("verifiableLicenceInstrumentsFound") != 0:
        errors.append("licenceInstrumentAudit must record zero in-repo licence instruments until real docs are added")
if len(works_catalog.get("exhibitions", [])) not in (0, 2):
    errors.append("Expected both historical exhibition galleries in private catalogue")
for exhibition in works_catalog.get("exhibitions", []):
    if exhibition.get("candidateWorkCount") != 20 or len(exhibition.get("works", [])) != 20:
        errors.append(f"{exhibition.get('exhibitionId')}: expected 20 gallery-specific images")
    if exhibition.get("commonSiteImagesExcluded") != 14:
        errors.append(f"{exhibition.get('exhibitionId')}: shared site images not filtered")
    licence_ids = []
    prior_only_ids = []
    rights_review_ids = []
    for work in exhibition.get("works", []):
        local = ROOT / work["image"]["path"].lstrip("/")
        if not local.is_file() or local.stat().st_size != work["image"]["bytes"]:
            errors.append(f"Mirror image unavailable: {local}")
        for field in REQUIRED_WORK_FIELDS:
            if field not in work:
                errors.append(f"{work.get('id')}: missing rights field {field}")
        status = work.get("publicationStatus")
        credit = work.get("creditLine") or {}
        if not all(credit.get(lang) for lang in ("hu", "en", "de")):
            errors.append(f"Missing trilingual credit line: {work['id']}")
        if work.get("editorialApproval", {}).get("isCopyrightEvidence") is not False:
            errors.append(f"{work.get('id')}: editorialApproval must not count as copyright evidence")
        prior = work.get("priorPublicationProvenance") or {}
        if prior.get("evidenceType") != "provenance-only":
            errors.append(f"{work.get('id')}: prior publication must be labelled provenance-only")
        # permissionVerifiedAt must not be set from CMS/provenance checks alone.
        if work.get("permissionVerifiedAt") and work.get("licenseVerificationStatus") != "verified":
            errors.append(f"{work.get('id')}: permissionVerifiedAt set without verified licence")
        if status == "approved-for-public-display":
            licence_ids.append(work["id"])
            if work.get("licenseVerificationStatus") != "verified":
                errors.append(f"{work['id']}: approved-for-public-display requires verified licence")
            if not work.get("permissionEvidence") or not work.get("permittedUses"):
                errors.append(f"{work['id']}: approved work needs real permissionEvidence and permittedUses")
            if work.get("publicReleaseApproved") is not True:
                errors.append(f"{work['id']}: approved work must set publicReleaseApproved true")
            licensee = work.get("publicationLicensee") or ""
            if "VIPACH" in str(licensee) and "079797621" not in str(licensee) and "Központi" not in str(licensee):
                errors.append(f"{work['id']}: publicationLicensee must not be VIPACH brand alone")
        elif status == "license-verification-required":
            prior_only_ids.append(work["id"])
            if work.get("creatorIdentificationStatus") != "identified" or not work.get("creatorName"):
                errors.append(f"{work['id']}: licence-verification-required works need identified creator")
            if work.get("publicationLicensee") is not None or work.get("permittedUses"):
                errors.append(f"{work['id']}: unverified licence work must not invent licensee/uses")
            if work.get("permissionEvidence") or work.get("permissionSource"):
                errors.append(f"{work['id']}: unverified licence work must not fake permissionEvidence/Source")
            if work.get("publicReleaseApproved") is not False:
                errors.append(f"{work['id']}: licence-unverified work must not be publicReleaseApproved")
            if work.get("copyrightHolder") != work.get("creatorName"):
                errors.append(f"{work['id']}: attributed copyrightHolder should match creatorName")
            if work.get("copyrightHolderVerification") != "attributed-unverified":
                errors.append(f"{work['id']}: copyrightHolderVerification must be attributed-unverified")
        elif status == "rights-review-required":
            rights_review_ids.append(work["id"])
            if work.get("creatorIdentificationStatus") != "unidentified":
                errors.append(f"{work['id']}: rights-review unmatched work must be unidentified")
            if work.get("copyrightHolder") is not None or work.get("publicationLicensee") is not None:
                errors.append(f"{work['id']}: unidentified work must not invent ownership/licence")
            if work.get("publicReleaseApproved") is not False:
                errors.append(f"{work['id']}: rights-review work must not be publicReleaseApproved")
        else:
            errors.append(f"{work['id']}: unexpected publicationStatus {status}")
    if len(rights_review_ids) != exhibition.get("withheldRightsReviewCount"):
        errors.append(f"{exhibition.get('exhibitionId')}: withheldRightsReviewCount mismatch")
    if len(prior_only_ids) != exhibition.get("priorWixPublicationOnlyCount"):
        errors.append(f"{exhibition.get('exhibitionId')}: priorWixPublicationOnlyCount mismatch")
    # Public pages: gallery marker present; no unverified/withheld image filenames.
    for folder in ("", "en", "de"):
        page = (
            ROOT / exhibition["exhibitionId"] / "index.html"
            if folder == ""
            else ROOT / folder / exhibition["exhibitionId"] / "index.html"
        )
        body = page.read_text(encoding="utf-8") if page.is_file() else ""
        if "vipach-works-gallery:start" not in body or "works-gallery" not in body:
            errors.append(f"{page}: credited works gallery missing")
        if 'role="list"' in body:
            errors.append(f"{page}: invalid role=list on works gallery")
        for work in exhibition.get("works", []):
            fname = Path(work["image"]["path"]).name
            publishable = (
                work.get("publicationStatus") == "approved-for-public-display"
                and work.get("publicReleaseApproved") is True
                and work.get("licenseVerificationStatus") == "verified"
            )
            if not publishable and fname in body:
                errors.append(f"{page}: unverified/withheld image published: {fname}")
            if publishable and fname not in body:
                errors.append(f"{page}: licence-verified image missing from gallery: {fname}")

# Validate CMS staging exports from the private build tree only.
wix_stage = json.loads((STAGING / "wix-2025-artworks-staging.json").read_text(encoding="utf-8"))
wix_text = json.loads((STAGING / "2025-artwork-text-staging.json").read_text(encoding="utf-8"))
wix_candidates = json.loads((STAGING / "2025-artwork-candidates.json").read_text(encoding="utf-8"))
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
roster = json.loads((STAGING / "artist-roster-2025.json").read_text(encoding="utf-8"))
slugs = [e["slug"] for e in archive.get("exhibitions", [])]
required_slugs = {
    "touch-2-0", "en-a-no", "famme-fatale", "asilikeit", "eletemkepe",
    "spontan-2026", "eletem-kepe-2-0", "famme-fatale-2-0",
}
if not required_slugs.issubset(set(slugs)):
    errors.append(f"Exhibition inventory missing required slugs: {sorted(required_slugs - set(slugs))}")
if archive.get("canonicalPublicSource") != "https://github.com/880rzz/Exhibition":
    errors.append("VIPACH exhibitions inventory must declare Exhibition repo as canonical public source")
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
if spontan and spontan.get("closingDateStatus") != "open-editorial-question":
    errors.append("SPONTÁN closing-date dual source must remain an open editorial question")
planned = [e for e in archive["exhibitions"] if e.get("status") == "planned"]
if len(planned) < 2:
    errors.append("Planned 2027 exhibitions missing from inventory")
for e in planned:
    if e.get("attributionScope", "").find("not") < 0 and "planned" not in (e.get("attributionScope") or ""):
        errors.append(f"{e.get('slug')}: planned exhibition must be marked non-realised")
    if e.get("migrationCompleteness") == "fully-migrated":
        errors.append(f"{e.get('slug')}: planned/historical stubs must not claim fully-migrated")
# Partner integrity: separate partnership attestation from logo reproduction rights.
partner_file = ROOT / "data/partners.json"
if not partner_file.exists():
    errors.append("Source-qualified partner registry missing")
else:
    partner_data = json.loads(partner_file.read_text(encoding="utf-8"))
    rels = {r.get("id"): r for r in partner_data.get("relationships", [])}
    brand = rels.get("om-system-vipach") or {}
    if brand.get("role") != "professional-partner":
        errors.append("OM SYSTEM professional partner role missing")
    if brand.get("logoReproductionLicenseStatus") != "license-verification-required":
        errors.append("OM SYSTEM logo reproduction must remain license-verification-required until an instrument exists")
    if brand.get("publicDisplay") != "organizer-attested-exact-mark" or not brand.get("displayEvidence"):
        errors.append("OM SYSTEM official artwork requires the exact organizer display record")
    if rels.get("om-system-shop-spontan-2026", {}).get("role") != "featured-exhibition-supporter":
        errors.append("SPONTÁN event sponsor has been conflated with the brand partner")
    if partner_data.get("displayAsset") != "images/partners/om-system-supporter.svg":
        errors.append("Only the exact authorized Exhibition SVG is eligible for the club partner display")

mark_file = ROOT / "images/om-system-partner.svg"
if not mark_file.exists() or 'aria-label="OM SYSTEM"' not in mark_file.read_text(encoding="utf-8"):
    errors.append("Archived OM SYSTEM SVG missing from repo (retained privately; not for public embed)")

for folder in LANGS:
    for filename in ("bemutatkozas.html",):
        path = ROOT / folder / filename
        body = path.read_text(encoding="utf-8")
        if body.count('id="vipach-partner-heading"') != 1:
            errors.append(f"{path}: partner block absent or duplicated")
        if "om-system-partner.svg" in body:
            errors.append(f"{path}: OM SYSTEM SVG must not be embedded without verified logo licence")
        if 'class="partner-mark-link" href="https://www.omsystemshop.hu/"' not in body or "images/partners/om-system-supporter.svg" not in body or "https://www.omsystem.com/en/" not in body:
            errors.append(f"{path}: exact partner artwork, shop link, or official brand link missing")
        if "https://exhibition.vipach.at/" not in body:
            errors.append(f"{path}: distinct exhibition supporter evidence missing")
    index_html = (ROOT / folder / "fotokiallitasok.html").read_text(encoding="utf-8")
    if "SPONTÁN" not in index_html or "https://omsystemshop.hu/" not in index_html:
        errors.append(f"{folder} exhibition index missing SPONTÁN sponsor attribution")

if errors:
    print("\n".join(errors))
    raise SystemExit(1)
print("PASS: three-language editorial/site navigation, 40 curated image candidates, 45 sitemap URLs and authentic Commons logo")
