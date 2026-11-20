#!/usr/bin/env python3
"""Fetch the authentic VIPACH logo from Wikimedia Commons (license gate required).

This script deliberately fails closed: it does not replace assets unless the
Commons API identifies the file and declares a CC0 license and JPEG MIME type.
"""
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen, Request
import hashlib, json, sys

BASE = "https://commons.wikimedia.org"
TITLE = "File:VIPACH-logo.jpg"
ua = "VIPACH-Site-Archive/1.0 (website cultural archive; office@vipach.at)"

def fetch(url, accept):
    req = Request(url, headers={"User-Agent": ua, "Accept": accept})
    with urlopen(req, timeout=25) as response:
        return response.read()

query = {"action": "query", "format": "json", "titles": TITLE,
         "prop": "imageinfo", "iiprop": "url|mime|size|extmetadata"}
try:
    raw = fetch(BASE + "/w/api.php?" + urlencode(query), "application/json")
    page = next(iter(json.loads(raw)["query"]["pages"].values()))
    info = page["imageinfo"][0]
    meta = info.get("extmetadata", {})
    license_name = meta.get("LicenseShortName", {}).get("value", "")
    if "CC0" not in license_name.upper():
        raise ValueError("Expected an explicitly documented CC0 license; got " + license_name)
    if info.get("mime") != "image/jpeg":
        raise ValueError("Wikimedia logo must be an original JPEG")
    if not (500 < info.get("size", 0) < 5_000_000):
        raise ValueError("Image unexpectedly empty or oversized")
    url = info["url"]
    if not url.startswith("https://upload.wikimedia.org/wikipedia/commons/"):
        raise ValueError("Unexpected image source domain")
    data = fetch(url, "image/jpeg")
    if not data.startswith(bytes.fromhex("ffd8ff")):
        raise ValueError("Downloaded content is not a JPEG")
    if len(data) != info["size"]:
        raise ValueError("Downloaded bytes do not match Commons record size")
    target = Path("images/logo-wikimedia.jpg")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    # Keep the unmodified archival JPEG but serve a much smaller first-party WebP.
    from io import BytesIO
    from PIL import Image, ImageOps
    with Image.open(BytesIO(data)) as source:
        transformed = ImageOps.exif_transpose(source).convert("RGB")
        original_dimensions = {"width": transformed.width, "height": transformed.height}
        transformed.thumbnail((480, 480), Image.Resampling.LANCZOS)
        optimized = Path("images/logo-wikimedia.webp")
        transformed.save(optimized, "WEBP", quality=84, method=6)
        optimized_dimensions = {"width": transformed.width, "height": transformed.height}
        optimized_bytes = optimized.stat().st_size
        if optimized_bytes >= len(data):
            raise ValueError("WebP optimization did not reduce file size")
    provenance = {
        "source_page": BASE + "/wiki/File:VIPACH-logo.jpg",
        "original_title": TITLE,
        "license": license_name,
        "source_url": url,
        "source_bytes": len(data),
        "source_dimensions": original_dimensions,
        "web_image": "images/logo-wikimedia.webp",
        "web_image_bytes": optimized_bytes,
        "web_image_dimensions": optimized_dimensions,
        "sha256": hashlib.sha256(data).hexdigest(),
        "purpose": "Authentic archival VIPACH logo for cultural website"
    }
    Path("data/logo-provenance.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("Verified Commons logo:", target, len(data), "bytes,", license_name)
except Exception as e:
    print("Commons import blocked; leaving existing logo unchanged:", e, file=sys.stderr)
    sys.exit(1)
