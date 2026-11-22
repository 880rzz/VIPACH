#!/usr/bin/env python3
"""Build a selective public GitHub Pages artifact.

Full source-tree Pages publish is forbidden. Only allowlisted paths are copied.
Withheld / licence-unverified exhibition images are excluded by path and SHA-256.
private-build/ and other internal inventories are excluded.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public-dist"
CATALOG = ROOT / "private-build/staging/exhibition-works-2025.json"
MANIFEST_OUT = OUT / "artifact-manifest.json"

ALLOW_EXACT = {
    "index.html",
    "bemutatkozas.html",
    "fotokiallitasok.html",
    "fotoklub.html",
    "kapcsolat.html",
    "media-megjelenesek.html",
    "events.html",
    "photostudio.html",
    "impresszum.html",
    "adatvedelem.html",
    "ai-trust.html",
    "eletemkepe.html",
    "asilikeit.html",
    "ajanlatkeres.html",
    "galeria.html",
    "csapatepites.html",
    "sitemap.xml",
    "robots.txt",
    "entity.jsonld",
    "ai-entry.json",
    "ai.txt",
    "llms.txt",
    "llms-full.txt",
    "machine-manifest.json",
    "lighthouserc.json",
}

ALLOW_PREFIXES = (
    "css/",
    "js/",
    "en/",
    "de/",
    "eletemkepe/",
    "asilikeit/",
    "data/exhibitions.json",
    "data/partners.json",
    "data/logo-provenance.json",
    "images/logo-wikimedia.webp",
    "images/logo-wikimedia.jpg",
    "images/logo.png",
    "images/om-system-partner.svg",
    "images/wix-mirror/",  # filtered further by deny digests/paths
)

DENY_PREFIXES = (
    "private-build/",
    ".git/",
    ".github/",
    "tools/",
    "scripts/",
    "docs/",
    "public-dist/",
    "__pycache__/",
)

DENY_NAMES = {
    "build.py",
    "download-images.sh",
    ".gitignore",
    "CNAME",  # www CNAME must be an intentional cutover step, not accidental publish
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_denied_images() -> tuple[set[str], set[str]]:
    """Return (relative posix paths, sha256 digests) that must not publish."""
    paths: set[str] = set()
    digests: set[str] = set()
    if not CATALOG.is_file():
        return paths, digests
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    for exhibition in catalog.get("exhibitions", []):
        for work in exhibition.get("works", []):
            approved = (
                work.get("publicationStatus") == "approved-for-public-display"
                and work.get("publicReleaseApproved") is True
                and work.get("licenseVerificationStatus") == "verified"
            )
            if approved:
                continue
            rel = work["image"]["path"].lstrip("/")
            paths.add(rel)
            digest = work["image"].get("sha256")
            if digest:
                digests.add(digest)
    return paths, digests


def is_allowlisted(rel: str) -> bool:
    if rel in DENY_NAMES or any(rel.startswith(p) for p in DENY_PREFIXES):
        return False
    if rel in ALLOW_EXACT:
        return True
    return any(rel == p or rel.startswith(p) for p in ALLOW_PREFIXES)


def iter_source_files():
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(".git/") or "/.git/" in f"/{rel}/":
            continue
        yield path, rel


def main() -> int:
    denied_paths, denied_digests = load_denied_images()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    copied = []
    skipped_denied_image = []
    for path, rel in iter_source_files():
        if not is_allowlisted(rel):
            continue
        digest = sha256(path)
        if rel in denied_paths or digest in denied_digests:
            skipped_denied_image.append({"path": rel, "sha256": digest})
            continue
        # Never publish private-build even if mis-allowlisted.
        if rel.startswith("private-build/"):
            continue
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
        copied.append({"path": rel, "sha256": digest, "bytes": path.stat().st_size})

    # Proof checks
    errors = []
    if (OUT / "private-build").exists():
        errors.append("private-build leaked into public-dist")
    for item in skipped_denied_image:
        leaked = OUT / item["path"]
        if leaked.exists():
            errors.append(f"denied image present in artifact: {item['path']}")
    # Also scan artifact digests
    artifact_digests = {}
    for path in OUT.rglob("*"):
        if path.is_file() and path.name != "artifact-manifest.json":
            artifact_digests[sha256(path)] = path.relative_to(OUT).as_posix()
    for digest in denied_digests:
        if digest in artifact_digests:
            errors.append(
                f"denied sha256 present in artifact as {artifact_digests[digest]} ({digest[:16]}…)"
            )
    for rel in denied_paths:
        if (OUT / rel).exists():
            errors.append(f"denied path present: {rel}")

    # Ensure no review surface
    for rel in ("review/index.html", "en/review/index.html", "de/review/index.html"):
        if (OUT / rel).exists():
            errors.append(f"review UI present: {rel}")

    manifest = {
        "builtFromRepoRoot": True,
        "selectivePublish": True,
        "fullSourceTreePublishForbidden": True,
        "fileCount": len(copied),
        "excludedRightsReviewOrUnverifiedLicenceImages": len(skipped_denied_image),
        "excludedImageSha256Count": len(denied_digests),
        "files": copied,
        "excludedImages": skipped_denied_image,
        "errors": errors,
    }
    MANIFEST_OUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"public-dist ready: {len(copied)} files; "
        f"excluded unverified/withheld images: {len(skipped_denied_image)}"
    )
    if errors:
        print("PUBLIC ARTIFACT INTEGRITY FAILED:")
        print("\n".join(errors))
        return 1
    print("PUBLIC ARTIFACT INTEGRITY PASS: no private-build or denied image digests present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
