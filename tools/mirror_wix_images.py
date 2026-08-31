#!/usr/bin/env python3
"""Download the browser-rendered VIPACH Wix image inventory into local repo assets."""
from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "wix-mirror"
INVENTORY = OUT / "rendered-inventory.json"
MANIFEST = OUT / "manifest.json"
MAX_DIM = 1920
QUALITY = 82
UA = "VIPACH-cutover-image-mirror/2.0"

session = requests.Session()
session.headers.update({"User-Agent": UA, "Accept": "image/avif,image/webp,image/*,*/*;q=0.8"})


def get(url: str) -> requests.Response:
    last = None
    for attempt in range(4):
        try:
            r = session.get(url, timeout=45, allow_redirects=True)
            r.raise_for_status()
            return r
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"GET failed after retries: {url}: {last}")


def safe_name(url: str) -> str:
    media = urlparse(url).path.rsplit("/", 1)[-1]
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", media).strip("-.") or "image"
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
    if not INVENTORY.exists():
        print("ERROR: rendered Wix image inventory is missing", file=sys.stderr)
        return 2
    inv = json.loads(INVENTORY.read_text(encoding="utf-8"))
    if inv.get("warnings"):
        print("ERROR: rendered crawl has warnings; refusing a partial mirror", file=sys.stderr)
        for w in inv["warnings"]:
            print(w, file=sys.stderr)
        return 2
    items = inv.get("images") or []
    if not items:
        print("ERROR: rendered crawl found zero Wix images", file=sys.stderr)
        return 2

    OUT.mkdir(parents=True, exist_ok=True)
    records, failures, wanted = [], [], set()
    for item in items:
        src = item["sourceUrl"]
        name = safe_name(src)
        wanted.add(name)
        dest = OUT / name
        try:
            r = get(src)
            ctype = r.headers.get("content-type", "")
            if not ctype.startswith("image/"):
                raise RuntimeError(f"unexpected content-type {ctype!r}")
            w, h, size, digest = optimize(r.content, dest)
            records.append({
                "sourceUrl": src,
                "localPath": f"/images/wix-mirror/{name}",
                "sourcePages": sorted(set(item.get("sourcePages") or [])),
                "width": w,
                "height": h,
                "bytes": size,
                "sha256": digest,
            })
        except Exception as exc:  # noqa: BLE001
            failures.append(f"IMAGE {src}: {exc}")

    for old in OUT.glob("*.webp"):
        if old.name not in wanted:
            old.unlink()

    manifest = {
        "sourceSite": inv.get("sourceSite", "https://www.vipach.at/"),
        "blogRoutesExcluded": True,
        "crawledPageCount": len(inv.get("crawledPages") or []),
        "imageCount": len(records),
        "images": records,
        "crawlWarnings": inv.get("warnings") or [],
        "downloadFailures": failures,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Mirrored {len(records)}/{len(items)} browser-rendered Wix images")
    for err in failures:
        print(err, file=sys.stderr)
    return 1 if failures or len(records) != len(items) else 0


if __name__ == "__main__":
    raise SystemExit(main())
