#!/usr/bin/env python3
"""
Pulls the current images straight from the live www.vipach.at website (the
Wix-hosted original) and drops them into ../images with the filenames the
static site already expects (logo.png, hero-*.jpg, exhibit-*.jpg …).

Why alt-text matching instead of hardcoded asset IDs: Wix regenerates the
CDN hash whenever an image is replaced, so a hardcoded static.wixstatic.com
URL goes stale the moment someone swaps a photo on vipach.at. This script
re-crawls the real pages every time it runs (locally or in CI) and matches
images by their (much more stable) alt text / caption, so it keeps working
even after content changes on the live site.

Stdlib only — no pip install needed, so it runs unmodified in GitHub Actions.

Usage:
    python3 scripts/sync_vipach_images.py
"""
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "images")
SOURCE_DIR = os.path.join(IMG_DIR, "source")
MANIFEST_PATH = os.path.join(IMG_DIR, "manifest.json")

UA = "Mozilla/5.0 (compatible; VIPACH-image-sync/1.0; +https://github.com/880rzz/VIPACH)"

# Pages crawled for images. The blog is intentionally excluded (out of scope
# for this site, same as the rest of the project).
PAGES = {
    "index.html": "https://www.vipach.at/",
    "bemutatkozas.html": "https://www.vipach.at/bemutatkozas",
    "fotokiallitasok.html": "https://www.vipach.at/fotokiallitasok",
    "media-megjelenesek.html": "https://www.vipach.at/media-megjelenesek",
    "photostudio.html": "https://www.vipach.at/photostudio",
    "events.html": "https://www.vipach.at/event-list",
    "ajanlatkeres.html": "https://www.vipach.at/ajanlatkeres",
    "galeria.html": "https://www.vipach.at/galeria",
    "csapatepites.html": "https://www.vipach.at/csapatepites",
    "kapcsolat.html": "https://www.vipach.at/kapcsolat",
}

# Filenames used across the built HTML for the generic subpage banner image
# ("Abstract Blue Gradient" on the live site — reused as the header photo on
# every inner page there too).
GENERIC_HERO_TARGETS = [
    "hero-about.jpg", "hero-exhibitions.jpg", "hero-media.jpg",
    "hero-photostudio.jpg", "hero-events.jpg", "hero-photography.jpg",
    "hero-gallery.jpg", "hero-teambuilding.jpg", "hero-contact.jpg",
]

# alt-text substring (lowercased) -> local filename(s)
ALT_RULES = [
    ("vipach logo", ["logo.png", "logo-alt.png"]),
    ("abstract blue gradient", GENERIC_HERO_TARGETS),
    ("életem képe", ["exhibit-eletemkepe.jpg"]),
    ("as i like it austria", ["exhibit-asilikeit.jpg"]),
    ("famme fatale", ["exhibit-femmefatale.jpg"]),
    ("femme fatale", ["exhibit-femmefatale.jpg"]),
    ("én a nő", ["exhibit-en-a-no.jpg"]),
    ("touch 2.0", ["exhibit-touch.jpg"]),
]

WIX_MEDIA_RE = re.compile(
    r"(https?:\\?/\\?/static\.wixstatic\.com\\?/media\\?/[^\"'\\\s]+?~mv2\.(?:jpg|jpeg|png|webp))",
    re.IGNORECASE,
)
# Wix ships images two ways depending on the page: plain <img src="..." alt="...">
# markup, and a server-rendered JSON data blob (React hydration payload) with
# keys like "uri"/"altText". Backslash-escaped slashes (\/) show up inside that
# JSON, so URLs are unescaped before use. Alt text is looked up in a window of
# characters around each URL match rather than requiring strict tag boundaries,
# so both markup styles resolve without needing an HTML parser dependency.
ALT_NEAR_RE = re.compile(r'"?alt(?:Text)?"?\s*[:=]\s*["\']([^"\']*)["\']', re.IGNORECASE)
CONTEXT_WINDOW = 400


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def slugify(text, fallback):
    text = text.strip().lower()
    if not text:
        return fallback
    text = re.sub(r"[^a-z0-9áéíóöőúüű\s-]", "", text)
    text = re.sub(r"\s+", "-", text).strip("-")
    return text or fallback


def download(url, dest_path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, "wb") as f:
        f.write(data)
    return len(data)


def main():
    os.makedirs(IMG_DIR, exist_ok=True)
    os.makedirs(SOURCE_DIR, exist_ok=True)

    # media_url -> best alt text seen for it
    found = {}
    per_page_hero_candidate = {}  # index.html hero (matched by Wix fill width, no reliable alt)

    for page_name, url in PAGES.items():
        try:
            html = fetch(url)
        except Exception as exc:  # noqa: BLE001
            print(f"WARN: could not fetch {url}: {exc}", file=sys.stderr)
            continue

        for m in WIX_MEDIA_RE.finditer(html):
            raw_url = m.group(1)
            media_url = raw_url.replace("\\/", "/")
            # base media id, stripped of any /v1/fill/... transform suffix —
            # this is the direct, full-resolution original.
            media_id_part = media_url.split("/media/")[-1].split("~mv2")[0]
            ext = media_url.rsplit(".", 1)[-1].lower()
            full_res_url = f"https://static.wixstatic.com/media/{media_id_part}~mv2.{ext}"

            window_start = max(0, m.start() - CONTEXT_WINDOW)
            window_end = min(len(html), m.end() + CONTEXT_WINDOW)
            window = html[window_start:window_end]
            alt_m = ALT_NEAR_RE.search(window)
            alt = (alt_m.group(1) if alt_m else "").strip()

            if full_res_url not in found or (alt and not found[full_res_url]):
                found[full_res_url] = alt

            # Homepage hero heuristic: the large (~744px) unlabelled banner
            # image is the site's main hero photo. Wix encodes the render
            # width in the surrounding URL (w_744), which is far more stable
            # than the asset hash itself.
            if page_name == "index.html" and "w_744" in window and not alt:
                per_page_hero_candidate.setdefault("hero-home.jpg", full_res_url)

        time.sleep(0.3)  # be polite to the CDN/origin

    manifest = {"synced_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "targets": {}}
    matched_urls = set()

    # 1) Curated targets used by the built HTML pages
    for media_url, alt in found.items():
        alt_l = alt.lower()
        for needle, targets in ALT_RULES:
            if needle in alt_l:
                for target in targets:
                    dest = os.path.join(IMG_DIR, target)
                    try:
                        size = download(media_url, dest)
                        manifest["targets"][target] = {"source": media_url, "alt": alt, "bytes": size}
                        print(f"OK  {target:<26} <- {media_url}")
                    except Exception as exc:  # noqa: BLE001
                        print(f"FAIL {target}: {exc}", file=sys.stderr)
                matched_urls.add(media_url)
                break

    for target, media_url in per_page_hero_candidate.items():
        dest = os.path.join(IMG_DIR, target)
        try:
            size = download(media_url, dest)
            manifest["targets"][target] = {"source": media_url, "alt": found.get(media_url, ""), "bytes": size}
            print(f"OK  {target:<26} <- {media_url}")
            matched_urls.add(media_url)
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL {target}: {exc}", file=sys.stderr)

    # 2) Everything else found on the crawled pages, kept for reference /
    #    future curation so nothing discovered on the live site is silently
    #    dropped.
    manifest["source_extras"] = []
    for media_url, alt in found.items():
        if media_url in matched_urls:
            continue
        ext = media_url.rsplit(".", 1)[-1].lower()
        media_id = media_url.split("/media/")[-1].split("~mv2")[0]
        filename = f"{slugify(alt, media_id)}.{ext}"
        dest = os.path.join(SOURCE_DIR, filename)
        try:
            size = download(media_url, dest)
            manifest["source_extras"].append(
                {"file": f"source/{filename}", "source": media_url, "alt": alt, "bytes": size}
            )
            print(f"extra source/{filename:<40} <- {media_url}")
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL source/{filename}: {exc}", file=sys.stderr)

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    missing = [t for _, targets in ALT_RULES for t in targets if t not in manifest["targets"]]
    missing += [t for t in ["hero-home.jpg"] if t not in manifest["targets"]]
    if missing:
        print("\nNOTE: could not find a live match for:", ", ".join(sorted(set(missing))), file=sys.stderr)
        print("(these keep whatever image is already committed in images/)", file=sys.stderr)

    print(f"\nDone. {len(manifest['targets'])} curated image(s), {len(manifest['source_extras'])} extra(s).")


if __name__ == "__main__":
    main()
