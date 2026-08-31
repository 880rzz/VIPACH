#!/usr/bin/env python3
"""Mirror every Wix Media image actually referenced by the published VIPACH site.

The crawler follows public VIPACH pages, excludes Wix Blog `/post/` routes by policy,
extracts Wix Media URLs from HTML/CSS-ish payloads, downloads originals, converts
raster images to optimized WebP, and writes a deterministic manifest.
"""
from __future__ import annotations

import hashlib
import html
import io
import json
import re
import sys
import time
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag

import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageOps

BASE = "https://www.vipach.at/"
ALLOWED_HOSTS = {"www.vipach.at", "vipach.at"}
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "wix-mirror"
MANIFEST = OUT / "manifest.json"
MAX_PAGES = 400
MAX_DIM = 1920
QUALITY = 82
UA = "VIPACH-cutover-image-mirror/1.0"

# Wix transformed image URLs keep the original media object immediately after /media/.
WIX_MEDIA = re.compile(
    r"https?://static\.wixstatic\.com/media/[^\s\"'<>\\)]+",
    re.IGNORECASE,
)
BASE_MEDIA = re.compile(
    r"^(https?://static\.wixstatic\.com/media/[^/?]+(?:\.(?:jpe?g|png|webp|gif|avif))?)",
    re.IGNORECASE,
)

session = requests.Session()
session.headers.update({"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,image/avif,image/webp,*/*"})


def clean_page_url(raw: str, current: str) -> str | None:
    if not raw or raw.startswith(("mailto:", "tel:", "javascript:", "#")):
        return None
    u = urldefrag(urljoin(current, raw))[0]
    p = urlparse(u)
    if p.scheme not in {"http", "https"} or p.hostname not in ALLOWED_HOSTS:
        return None
    path = p.path or "/"
    # Blog stays at blog.banhalmi.art; it is intentionally not migrated into VIPACH.
    if path == "/post" or path.startswith("/post/"):
        return None
    # Skip files/resources rather than treating them as HTML pages.
    if re.search(r"\.(?:jpe?g|png|webp|gif|svg|pdf|zip|mp4|mov|mp3|woff2?|ttf|ico)$", path, re.I):
        return None
    return f"https://www.vipach.at{path}" + (f"?{p.query}" if p.query else "")


def wix_original(url: str) -> str | None:
    url = html.unescape(url).replace("\\/", "/")
    m = BASE_MEDIA.match(url)
    if not m:
        return None
    # The segment before /v1/... is the stable original Media Manager file URL.
    return m.group(1).rstrip("/,")


def extract_wix_urls(text: str) -> set[str]:
    normalized = html.unescape(text).replace("\\/", "/")
    out: set[str] = set()
    for match in WIX_MEDIA.findall(normalized):
        original = wix_original(match)
        if original:
            out.add(original)
    return out


def get(url: str, *, binary: bool = False) -> requests.Response:
    last = None
    for attempt in range(4):
        try:
            r = session.get(url, timeout=40, allow_redirects=True)
            r.raise_for_status()
            return r
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"GET failed after retries: {url}: {last}")


def crawl() -> tuple[dict[str, set[str]], list[str]]:
    queue = deque([BASE])
    seen: set[str] = set()
    image_pages: dict[str, set[str]] = defaultdict(set)
    errors: list[str] = []

    while queue and len(seen) < MAX_PAGES:
        url = queue.popleft()
        if url in seen:
            continue
        seen.add(url)
        try:
            r = get(url)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"PAGE {url}: {exc}")
            continue
        ctype = r.headers.get("content-type", "")
        if "text/html" not in ctype and "application/xhtml" not in ctype:
            continue
        text = r.text
        for img in extract_wix_urls(text):
            image_pages[img].add(url)

        soup = BeautifulSoup(text, "html.parser")
        for a in soup.find_all("a", href=True):
            nxt = clean_page_url(a.get("href", ""), url)
            if nxt and nxt not in seen and nxt not in queue:
                queue.append(nxt)

    if queue:
        errors.append(f"CRAWL_LIMIT reached at {MAX_PAGES} pages; {len(queue)} URLs remained")
    return image_pages, errors


def safe_name(url: str) -> str:
    media = urlparse(url).path.rsplit("/", 1)[-1]
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", media).strip("-.")
    digest = hashlib.sha256(url.encode()).hexdigest()[:10]
    return f"{Path(stem).stem[:80]}-{digest}.webp"


def optimize(data: bytes, dest: Path) -> tuple[int, int, int, str]:
    with Image.open(io.BytesIO(data)) as im:
        im = ImageOps.exif_transpose(im)
        if getattr(im, "is_animated", False):
            im.seek(0)
        if im.mode not in {"RGB", "RGBA"}:
            im = im.convert("RGBA" if "transparency" in im.info else "RGB")
        im.thumbnail((MAX_DIM, MAX_DIM), Image.Resampling.LANCZOS)
        width, height = im.size
        dest.parent.mkdir(parents=True, exist_ok=True)
        im.save(dest, "WEBP", quality=QUALITY, method=6)
    payload = dest.read_bytes()
    return width, height, len(payload), hashlib.sha256(payload).hexdigest()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    image_pages, crawl_errors = crawl()
    if not image_pages:
        print("ERROR: crawler found zero Wix Media images", file=sys.stderr)
        return 2

    records = []
    failures = []
    wanted = set()
    for src in sorted(image_pages):
        name = safe_name(src)
        dest = OUT / name
        wanted.add(name)
        try:
            r = get(src, binary=True)
            ctype = r.headers.get("content-type", "")
            if not ctype.startswith("image/"):
                raise RuntimeError(f"unexpected content-type {ctype!r}")
            w, h, size, digest = optimize(r.content, dest)
            records.append({
                "sourceUrl": src,
                "localPath": f"/images/wix-mirror/{name}",
                "sourcePages": sorted(image_pages[src]),
                "width": w,
                "height": h,
                "bytes": size,
                "sha256": digest,
            })
        except Exception as exc:  # noqa: BLE001
            failures.append(f"IMAGE {src}: {exc}")

    # Remove stale mirrored images so the directory represents the current published site.
    for old in OUT.glob("*.webp"):
        if old.name not in wanted:
            old.unlink()

    manifest = {
        "sourceSite": BASE,
        "blogRoutesExcluded": True,
        "crawledPageCount": len({p for pages in image_pages.values() for p in pages}),
        "imageCount": len(records),
        "images": records,
        "crawlWarnings": crawl_errors,
        "downloadFailures": failures,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Mirrored {len(records)} Wix images referenced by the published site")
    print(f"Crawl warnings: {len(crawl_errors)}; download failures: {len(failures)}")
    for err in crawl_errors + failures:
        print(err, file=sys.stderr)

    # "all images" is a release invariant: do not silently ship partial mirrors.
    return 1 if crawl_errors or failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
