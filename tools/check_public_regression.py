#!/usr/bin/env python3
"""Automated link/asset/MIME/image-integrity/publication-rights regression (V4)."""
from __future__ import annotations

import json
import mimetypes
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public-dist"
SITE_RIGHTS = ROOT / "private-build/staging/site-asset-rights.json"
WORKS = ROOT / "private-build/staging/exhibition-works-2025.json"

IMG_RE = re.compile(
    r"""(?:src|href)=["']([^"']*images/[^"']+\.(?:jpg|jpeg|png|webp|svg|gif))["']"""
    r"""|content=["'](https://www\.vipach\.at/images/[^"']+)["']""",
    re.I,
)
HREF_RE = re.compile(r"""href=["']([^"'#]+)["']""")


def main() -> int:
    errors = []
    rc = subprocess.run([sys.executable, str(ROOT / "tools/build_public_artifact.py")], cwd=ROOT)
    if rc.returncode != 0:
        errors.append("build_public_artifact failed")
        print("\n".join(errors))
        return 1

    receipt = json.loads((OUT / "publish-receipt.json").read_text(encoding="utf-8"))
    private = json.loads(
        (ROOT / "private-build/staging/public-artifact-manifest.private.json").read_text(encoding="utf-8")
    )
    site = json.loads(SITE_RIGHTS.read_text(encoding="utf-8"))
    works = json.loads(WORKS.read_text(encoding="utf-8"))

    approved = {
        a["path"]
        for a in site["assets"]
        if a.get("publicationStatus") == "approved-for-public-display"
        and a.get("licenseVerificationStatus") == "verified"
    }

    # Every published image must be rights-approved.
    for item in private["files"]:
        rel = item["path"]
        if not rel.startswith("images/"):
            continue
        if rel not in approved:
            errors.append(f"published image lacks positive rights: {rel}")
        mime = item.get("mime") or mimetypes.guess_type(rel)[0]
        if not mime or not mime.startswith("image/"):
            errors.append(f"bad image MIME for {rel}: {mime}")
        # integrity: sha matches source
        src = ROOT / rel
        import hashlib

        h = hashlib.sha256(src.read_bytes()).hexdigest()
        if h != item["sha256"]:
            errors.append(f"sha mismatch {rel}")

    # HTML refs resolve inside artifact and are approved.
    for html in OUT.rglob("*.html"):
        text = html.read_text(encoding="utf-8", errors="ignore")
        for m in IMG_RE.finditer(text):
            ref = m.group(1) or m.group(2)
            if ref.startswith("http"):
                local = "images/" + ref.split("/images/", 1)[1].split("?")[0]
            else:
                local = (html.parent / ref).resolve().relative_to(OUT.resolve()).as_posix()
            if not (OUT / local).is_file():
                errors.append(f"{html.relative_to(OUT)} missing asset {local}")
            elif local not in approved:
                errors.append(f"{html.relative_to(OUT)} references unapproved {local}")
        # local hrefs to html/css/js exist when relative
        for m in HREF_RE.finditer(text):
            href = m.group(1)
            if href.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            if href.endswith("/"):
                target = html.parent / href / "index.html"
            else:
                target = html.parent / href
            # skip pure language root switches that are absolute site paths
            if href.startswith("/"):
                continue
            if target.suffix.lower() in {".html", ".css", ".js", ".xml", ".txt", ".webp", ".svg", ".jpg", ".png"}:
                if not target.exists():
                    errors.append(f"{html.relative_to(OUT)} broken local href {href}")

    # Forbidden internals
    if list(OUT.rglob("manifest.json")) or list(OUT.rglob("rendered-inventory.json")):
        errors.append("inventory manifests leaked")
    if (OUT / "private-build").exists():
        errors.append("private-build leaked")
    if "excludedImages" in receipt or "excludedExhibitionDigests" in receipt:
        errors.append("public receipt must not expose exclusion digests/names")

    # Rights gate covers all published images (not a magic minimum).
    published_images = [f["path"] for f in private["files"] if f["path"].startswith("images/")]
    if set(published_images) - approved:
        errors.append("published images not subset of approved site assets")

    # Exhibition unverified digests absent
    denied = {
        w["image"]["sha256"]
        for ex in works["exhibitions"]
        for w in ex["works"]
        if not (
            w.get("publicationStatus") == "approved-for-public-display"
            and w.get("publicReleaseApproved") is True
            and w.get("licenseVerificationStatus") == "verified"
        )
    }
    pub_digests = {f["sha256"] for f in private["files"]}
    if denied & pub_digests:
        errors.append("unverified exhibition digests present in artifact")

    if errors:
        print("REGRESSION FAIL:")
        print("\n".join(errors))
        return 1
    print(
        f"REGRESSION PASS: publishedImages={len(published_images)} "
        f"files={receipt['fileCount']} missingRequired=0"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
