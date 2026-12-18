#!/usr/bin/env python3
"""Fail-closed selective public GitHub Pages artifact builder (V4)."""
from __future__ import annotations

import hashlib
from vfn_project import PAGE as VFN_PROJECT_PAGE
import json
import mimetypes
import re
from project_1956 import ASSETS as PROJECT_EVENT_PHOTOS, COVER as PROJECT_COVER, SOCIAL_IMAGE as PROJECT_SOCIAL, PAGE as PROJECT_PAGE
PROJECT_PHOTOS = (*PROJECT_EVENT_PHOTOS, PROJECT_COVER, PROJECT_SOCIAL)
PROJECT_PHOTO_USES = {
    PROJECT_COVER: ["club-1956-project-wix-cover"],
    PROJECT_SOCIAL: ["club-1956-project-social-metadata"],
    **{asset: ["club-1956-project-event-photos"] for asset in PROJECT_EVENT_PHOTOS},
}
import shutil
import sys
from pathlib import Path

from legacy_redirects import route_map, verify as verify_legacy_redirects

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public-dist"
PRIVATE_MANIFEST = ROOT / "private-build/staging/public-artifact-manifest.private.json"
PUBLIC_RECEIPT = OUT / "publish-receipt.json"
WORKS_CATALOG = ROOT / "private-build/staging/exhibition-works-2025.json"
SITE_RIGHTS = ROOT / "private-build/staging/site-asset-rights.json"

OPENING_FILM_ASSETS = {
    "vipach-film-mobile.mp4": "afd2d8af0ecd9ec612dd2940a182c09631f29306bf4d35285eb0a534417e61ef",
    "vipach-web.mp4": "fdd67c092c1b0a0a6e63eff2e795ea2852c0a882eadce33a4ada06cb12172f7e",
    "vipach-film-poster.webp": "1a215726c5e54e51f4c41ce2ca0476a73e88c441f97b2daa183c049149ab3977",
}

ALLOW_EXACT = {
    *OPENING_FILM_ASSETS,
    "index.html",
    "hu/index.html",
    "bemutatkozas.html",
    "fotokiallitasok.html",
    PROJECT_PAGE,
    VFN_PROJECT_PAGE,
    "fotoklub.html",
    "magyar-fotografusok.html",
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
    "digital-gallery-vienna.html",
    "csapatepites.html",
    "sitemap.xml",
    "robots.txt",
    "entity.jsonld",
    "ai-entry.json",
    "ai.txt",
    "llms.txt",
    "llms-full.txt",
    "machine-manifest.json",
    "data/partners.json",
    "data/logo-provenance.json",
}

LEGACY_PAGES = frozenset(route_map())

# Narrow path/type allowlists (no blanket directory publish).
ALLOW_PATTERNS = (
    re.compile(r"^css/[A-Za-z0-9._-]+\.css$"),
    re.compile(r"^js/[A-Za-z0-9._-]+\.js$"),
    re.compile(r"^en/[A-Za-z0-9._-]+\.html$"),
    re.compile(r"^de/[A-Za-z0-9._-]+\.html$"),
    re.compile(r"^eletemkepe/index\.html$"),
    re.compile(r"^asilikeit/index\.html$"),
    re.compile(r"^en/eletemkepe/index\.html$"),
    re.compile(r"^en/asilikeit/index\.html$"),
    re.compile(r"^de/eletemkepe/index\.html$"),
    re.compile(r"^de/asilikeit/index\.html$"),
)

FORBIDDEN_BASENAMES = {
    "manifest.json",
    "rendered-inventory.json",
    "artifact-manifest.json",
    "CNAME",
    "build.py",
}

GALLERY_CONCEPT_PATH = "images/projects/digital-gallery-vienna/vipach-63-inch-concept.webp"
GALLERY_CONCEPT_PAGES = {f"{prefix}digital-gallery-vienna.html" for prefix in ("", "en/", "de/")}
PARTNER_MARK_PATH = "images/partners/om-system-supporter.svg"

# The square SPONTÁN cover was supplied for a homepage card only. Public viewers
# can still reach its cover on the separate Exhibition site via the archive link.
RETIRED_HOME_ONLY_COVER = "images/exhibition-covers/spontan-2026-cover.webp"
EDITORIAL_COVER_PATHS = {
    "images/exhibition-covers/eletem-kepe-2025-cover.webp",
    "images/exhibition-covers/as-i-like-it-austria-2025-cover.webp",
}

IMAGE_REF_RE = re.compile(
    r"""(?:src|href)=["']([^"']*images/[^"']+\.(?:jpg|jpeg|png|webp|svg|gif))["']"""
    r"""|content=["'](https://(?:www\.)?vipach\.at/images/[^"']+)["']"""
    r"""|url\((['"]?)([^)]*images/[^)]+\.(?:jpg|jpeg|png|webp|svg|gif))\3\)""",
    re.I,
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> dict:
    if not path.is_file():
        raise SystemExit(f"FAIL-CLOSED: required private catalogue missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def approved_site_assets(site_rights: dict) -> dict[str, dict]:
    out = {}
    for asset in site_rights.get("assets", []):
        if asset.get("path") in EDITORIAL_COVER_PATHS | {RETIRED_HOME_ONLY_COVER}:
            continue
        if (
            asset.get("publicationStatus") == "approved-for-public-display"
            and (
                asset.get("licenseVerificationStatus") == "verified"
                or (
                    asset.get("path") in EDITORIAL_COVER_PATHS
                    and asset.get("licenseVerificationStatus") == "organizer-attested-exact-cover-use"
                    and asset.get("permissionSource") == "vipach-organizer-cover-submission"
                    and asset.get("permittedUses") == ["club-archive-exhibition-card"]
                )
                or (
                    asset.get("path") in PROJECT_PHOTOS
                    and asset.get("licenseVerificationStatus") == "organizer-attested-exact-project-use"
                    and asset.get("permissionSource") == "vipach-organizer-project-photo-submission"
                    and asset.get("permittedUses") == PROJECT_PHOTO_USES[asset["path"]]
                )
                or (
                    asset.get("path") == GALLERY_CONCEPT_PATH
                    and asset.get("licenseVerificationStatus") == "organizer-attested-exact-generated-concept-use"
                    and asset.get("permissionSource") == "vipach-organizer-gallery-concept-request"
                    and asset.get("permittedUses") == ["vipach-digital-gallery-concept-illustration"]
                )
                or (
                    asset.get("path") == PARTNER_MARK_PATH
                    and asset.get("licenseVerificationStatus") == "organizer-attested-exact-partner-mark-use"
                    and asset.get("permissionSource") == "vipach-organizer-exhibition-mark"
                    and asset.get("permittedUses") == ["club-home-and-about-professional-partner"]
                )
            )
            and asset.get("permissionEvidence")
            and asset.get("permittedUses")
        ):
            out[asset["path"]] = asset
    if not out:
        raise SystemExit("FAIL-CLOSED: site-asset-rights has zero positively licensed assets")
    return out


def exhibition_denylist(works_catalog: dict) -> tuple[set[str], set[str], int]:
    """Every non-verified exhibition work image is denied. Empty denylist is forbidden."""
    paths: set[str] = set()
    digests: set[str] = set()
    total = 0
    for exhibition in works_catalog.get("exhibitions", []):
        for work in exhibition.get("works", []):
            total += 1
            ok = (
                work.get("publicationStatus") == "approved-for-public-display"
                and work.get("publicReleaseApproved") is True
                and work.get("licenseVerificationStatus") == "verified"
                and work.get("permissionEvidence")
                and work.get("permittedUses")
            )
            rel = work["image"]["path"].lstrip("/")
            digest = work["image"].get("sha256")
            if ok:
                continue
            paths.add(rel)
            if digest:
                digests.add(digest)
    if total == 0:
        raise SystemExit("FAIL-CLOSED: exhibition works catalogue is empty")
    if not paths and not digests:
        # Only legal if every work is verified — still require explicit non-empty verified set proof.
        verified = sum(
            1
            for ex in works_catalog["exhibitions"]
            for w in ex["works"]
            if w.get("licenseVerificationStatus") == "verified"
            and w.get("publicReleaseApproved") is True
        )
        if verified != total:
            raise SystemExit("FAIL-CLOSED: empty denylist while unverified works remain")
    if not paths and not digests and total > 0:
        # all verified — denylist may be empty only then
        return paths, digests, total
    if not paths:
        raise SystemExit("FAIL-CLOSED: denylist paths empty despite catalogue works")
    return paths, digests, total


def path_allowed_structure(rel: str) -> bool:
    if rel in FORBIDDEN_BASENAMES or Path(rel).name in FORBIDDEN_BASENAMES:
        return False
    if rel.startswith(("private-build/", ".git/", ".github/", "tools/", "scripts/", "docs/", "public-dist/")):
        return False
    if rel.startswith("images/wix-mirror/"):
        return False  # never blanket-allow; only positive site-rights / verified exhibition allow below
    if rel in ALLOW_EXACT or rel in LEGACY_PAGES:
        return True
    return any(p.match(rel) for p in ALLOW_PATTERNS)


def collect_required_local_images(html_css_roots: list[Path]) -> dict[str, list[str]]:
    required: dict[str, list[str]] = {}
    for root in html_css_roots:
        if not root.exists():
            continue
        paths = [root] if root.is_file() else list(root.rglob("*"))
        for path in paths:
            if not path.is_file() or path.suffix.lower() not in {".html", ".css"}:
                continue
            if any(x in path.parts for x in ("private-build", "public-dist", ".git")):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for match in IMAGE_REF_RE.finditer(text):
                ref = match.group(1) or match.group(2) or match.group(4)
                if not ref:
                    continue
                if ref.startswith("http"):
                    if "vipach.at/images/" not in ref:
                        continue
                    local = "images/" + ref.split("/images/", 1)[1].split("?")[0]
                else:
                    local = (path.parent / ref).resolve()
                    try:
                        local = local.relative_to(ROOT.resolve()).as_posix()
                    except Exception:
                        continue
                required.setdefault(local, []).append(path.relative_to(ROOT).as_posix())
    return required


def main() -> int:
    errors: list[str] = []
    verify_legacy_redirects()
    works = load_json(WORKS_CATALOG)
    site_rights = load_json(SITE_RIGHTS)
    approved_site = approved_site_assets(site_rights)
    denied_paths, denied_digests, work_total = exhibition_denylist(works)
    if work_total < 40:
        errors.append(f"exhibition catalogue unexpected size: {work_total}")

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # Candidate files by structural allowlist + positively licensed images only.
    candidates: list[tuple[Path, str]] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(".git/"):
            continue
        if Path(rel).name in FORBIDDEN_BASENAMES:
            continue
        if rel.startswith("images/"):
            # Positive allow only.
            if rel in approved_site:
                # Also ensure not an exhibition-denied digest.
                digest = sha256(path)
                if rel.startswith("images/heritage/") and approved_site[rel].get("sha256") != digest:
                    errors.append(f"heritage image bytes do not match the approved Commons record: {rel}")
                    continue
                if rel in EDITORIAL_COVER_PATHS | {PARTNER_MARK_PATH, GALLERY_CONCEPT_PATH, *PROJECT_PHOTOS} and approved_site[rel].get("sha256") != digest:
                    errors.append(f"asset bytes differ from the organizer-supplied record: {rel}")
                    continue
                if digest in denied_digests or rel in denied_paths:
                    errors.append(f"approved site asset collides with denied exhibition digest: {rel}")
                    continue
                candidates.append((path, rel))
            continue
        if path_allowed_structure(rel):
            candidates.append((path, rel))

    copied = []
    for path, rel in candidates:
        digest = sha256(path)
        if rel in denied_paths or digest in denied_digests:
            errors.append(f"attempted to copy denied exhibition image: {rel}")
            continue
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
        mime, _ = mimetypes.guess_type(rel)
        copied.append({"path": rel, "sha256": digest, "bytes": path.stat().st_size, "mime": mime})

    verify_legacy_redirects(OUT)
    copied.sort(key=lambda item: item["path"])

    # Required image closure from published HTML/CSS
    published_html_css = [OUT]
    required = collect_required_local_images([OUT])
    missing_required = []
    unverified_required = []
    for rel, sources in sorted(required.items()):
        target = OUT / rel
        if not target.is_file():
            missing_required.append({"path": rel, "referencedFrom": sources})
            continue
        if rel not in approved_site and not rel.startswith("images/"):
            continue
        if rel.startswith("images/") and rel not in approved_site:
            unverified_required.append({"path": rel, "referencedFrom": sources})

    if missing_required:
        errors.append(f"missing required assets in artifact: {len(missing_required)}")
    if unverified_required:
        errors.append(f"unverified image referenced by published HTML/CSS: {len(unverified_required)}")

    # Require exact, in-context usage and disallow all article/metadata reuse elsewhere.
    partner_pages = {"bemutatkozas.html", "en/bemutatkozas.html", "de/bemutatkozas.html"}
    if not (OUT / PARTNER_MARK_PATH).is_file():
        errors.append("missing organizer-supplied partner mark from artifact")
    for path in list(OUT.rglob("*.html")) + list((OUT / "css").rglob("*.css")):
        content = path.read_text(encoding="utf-8")
        allowed = path.relative_to(OUT).as_posix() in partner_pages
        if content.count(PARTNER_MARK_PATH) != int(allowed) or (allowed and not re.search(
            r'<a class="partner-mark-link" [^>]+><img src="(?:\./|\.\./)' + re.escape(PARTNER_MARK_PATH) + '"', content
        )):
            errors.append(f"partner mark used outside approved placement: {path.relative_to(OUT)}")

    project_pages = {PROJECT_PAGE, f"en/{PROJECT_PAGE}", f"de/{PROJECT_PAGE}"}
    for html_page in OUT.rglob("*.html"):
        page = html_page.relative_to(OUT).as_posix()
        expected = int(page in GALLERY_CONCEPT_PAGES)
        if html_page.read_text(encoding="utf-8").count(GALLERY_CONCEPT_PATH) != expected:
            errors.append(f"unexpected gallery concept image use on {page}")

    for rel in PROJECT_PHOTOS:
        if not (OUT / rel).is_file():
            errors.append(f"missing supplied project photo: {rel}")
        for path in list(OUT.rglob("*.html")) + list((OUT / "css").rglob("*.css")):
            allowed = path.relative_to(OUT).as_posix() in project_pages
            content = path.read_text(encoding="utf-8")
            expected = (3 if rel == PROJECT_SOCIAL else 1) if allowed else 0
            if content.count(rel) != expected or (
                rel == PROJECT_SOCIAL and allowed and content.split("</head>", 1)[0].count(rel) != expected
            ):
                errors.append(f"project photo used outside approved placement: {rel} / {path.relative_to(OUT)}")

    for rel, expected_hash in OPENING_FILM_ASSETS.items():
        media = OUT / rel
        if not media.is_file() or sha256(media) != expected_hash:
            errors.append(f"club opening film asset missing or does not match the verified upload: {rel}")

    # Hard exclusions
    if (OUT / "private-build").exists():
        errors.append("private-build leaked")
    for name in ("manifest.json", "rendered-inventory.json", "artifact-manifest.json"):
        if list(OUT.rglob(name)):
            errors.append(f"forbidden basename present: {name}")
    if (OUT / "images/wix-mirror").exists():
        # only allowed if specifically approved files copied; directory presence with files checked
        for p in (OUT / "images/wix-mirror").rglob("*"):
            if p.is_file():
                rel = p.relative_to(OUT).as_posix()
                digest = sha256(p)
                if rel in denied_paths or digest in denied_digests or rel not in approved_site:
                    errors.append(f"unapproved wix-mirror file in artifact: {rel}")

    # Digest leak check for denied exhibition images
    artifact_digests = {item["sha256"]: item["path"] for item in copied}
    for digest in denied_digests:
        if digest in artifact_digests:
            errors.append(f"denied digest published as {artifact_digests[digest]}")

    git_head = subprocess_head()
    private_manifest = {
        "gitHead": git_head,
        "fileCount": len(copied),
        "files": copied,
        "excludedExhibitionImageCount": len(denied_paths),
        "excludedExhibitionDigests": sorted(denied_digests),
        "excludedExhibitionPaths": sorted(denied_paths),
        "approvedSiteAssets": sorted(approved_site),
        "missingRequiredAssets": missing_required,
        "unverifiedRequiredAssets": unverified_required,
        "errors": errors,
    }
    PRIVATE_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    PRIVATE_MANIFEST.write_text(json.dumps(private_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Public receipt: no excluded names/hashes
    artifact_content = [[f["path"], f["sha256"]] for f in copied]
    artifact_sha256 = hashlib.sha256(
        json.dumps(artifact_content, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    receipt = {
        "gitHead": git_head,
        "artifactContentSha256": artifact_sha256,
        "selectivePublish": True,
        "fullSourceTreePublishForbidden": True,
        "fileCount": len(copied),
        "publishedImageCount": sum(1 for f in copied if f["path"].startswith("images/")),
        "publishedImagePaths": [f["path"] for f in copied if f["path"].startswith("images/")],
        "missingRequiredAssetCount": len(missing_required),
        "unverifiedRequiredAssetCount": len(unverified_required),
        "ok": not errors and not missing_required and not unverified_required,
    }
    PUBLIC_RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"public-dist files={len(copied)} images={receipt['publishedImageCount']} "
        f"missing={len(missing_required)} unverifiedRefs={len(unverified_required)}"
    )
    if errors or missing_required or unverified_required:
        print("PUBLIC ARTIFACT INTEGRITY FAILED:")
        for e in errors:
            print(" -", e)
        for item in missing_required[:20]:
            print(" - missing", item)
        for item in unverified_required[:20]:
            print(" - unverified", item)
        return 1
    print("PUBLIC ARTIFACT INTEGRITY PASS (fail-closed)")
    return 0


def subprocess_head() -> str:
    import subprocess

    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "unknown"


if __name__ == "__main__":
    sys.exit(main())
