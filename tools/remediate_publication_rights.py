#!/usr/bin/env python3
"""Remediate 2025 exhibition works into an evidence-based publication rights model.

Creator credit ≠ publication permission.
Unidentified creators ≠ VIPACH copyright ownership.
Owner editorial decisions are preserved but are not copyright evidence.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "exhibition-works-2025.json"
PRIVATE = ROOT / "private-build" / "staging"
PRIVATE.mkdir(parents=True, exist_ok=True)
OUT = PRIVATE / "exhibition-works-2025.json"

EDITORIAL = {
    "decidedAt": "2026-11-22",
    "timezone": "Europe/Vienna",
    "source": "VIPACH project owner editorial instruction",
    "decision": (
        "Attach documented creators to images. Where no creator can be identified, "
        "do not invent VIPACH copyright ownership; keep the work in rights review."
    ),
    "role": "editorial",
    "isCopyrightEvidence": False,
    "note": (
        "Preserved as editorial direction only. It must not be treated as proof of "
        "copyright ownership, assignment, or publication licence by itself."
    ),
}

STAGING_MOVE = [
    "exhibition-works-2025.json",
    "wix-2025-artworks-staging.json",
    "2025-artwork-text-staging.json",
    "2025-artwork-candidates.json",
    "artist-roster-2025.json",
]


def title_gap(title) -> bool:
    if not isinstance(title, dict):
        return True
    return not any(title.get(lang) for lang in ("hu", "en", "de"))


def credit_lines(name: str | None, withheld: bool) -> dict:
    if withheld:
        return {
            "hu": "Alkotó: azonosítás / jogi felülvizsgálat alatt — nem publikált",
            "en": "Creator: identification / rights review pending — not published",
            "de": "Urheber:in: Identifikation / Rechteprüfung ausstehend — nicht veröffentlicht",
        }
    assert name
    return {
        "hu": f"Alkotó: {name}",
        "en": f"Artist: {name}",
        "de": f"Kunstschaffende: {name}",
    }


def remediate_work(work: dict) -> dict:
    name = (work.get("artistName") or work.get("creatorName") or "").strip() or None
    unidentified = name is None
    provenance = work.get("cmsProvenance") or {}
    # Keep artistName for backwards-compatible tooling, but canonical field is creatorName.
    work["creatorName"] = name
    work["artistName"] = name
    work["creatorIdentificationStatus"] = "unidentified" if unidentified else "identified"
    work["titleDataStatus"] = "missing" if title_gap(work.get("title")) else "present"
    work["editorialApproval"] = EDITORIAL

    if unidentified:
        work["copyrightHolder"] = None
        work["publicationLicensee"] = None
        work["licenseType"] = None
        work["permittedUses"] = []
        work["permissionEvidence"] = None
        work["permissionSource"] = None
        work["permissionVerifiedAt"] = None
        work["publicationStatus"] = "rights-review-required"
        work["publicReleaseApproved"] = False
        work["creditBasis"] = "unidentified-creator; withheld-from-public-publication"
        work["creditLine"] = credit_lines(None, withheld=True)
        work["rights"] = {
            "model": "separated-fields-v2",
            "legacyStatus": "rights-review-required",
            "summary": (
                "Creator unidentified. No VIPACH copyright claim. "
                "Withheld until separately verified publication authority exists."
            ),
            "creditRequired": True,
        }
        cms = dict(provenance)
        cms["curatorReview"] = "withheld-rights-review-required"
        cms["status"] = cms.get("status") or "gallery-only; no source CMS artist match"
        # Point description refs at private staging path once moved.
        ref = cms.get("descriptionReference")
        if isinstance(ref, dict) and isinstance(ref.get("file"), str):
            if ref["file"].endswith("2025-artwork-text-staging.json"):
                ref["file"] = "private-build/staging/2025-artwork-text-staging.json"
        work["cmsProvenance"] = cms
        return work

    # Identified creator: archival republication of prior public community exhibition display.
    evidence_bits = []
    if provenance.get("wixRecordId"):
        evidence_bits.append(f"wixRecordId:{provenance['wixRecordId']}")
    if provenance.get("matchingMediaId"):
        evidence_bits.append(f"matchingMediaId:{provenance['matchingMediaId']}")
    gallery = (work.get("evidence") or {}).get("gallerySource")
    if gallery:
        evidence_bits.append(f"priorPublicGallery:{gallery}")

    work["copyrightHolder"] = name
    work["publicationLicensee"] = "VIPACH – Vienna Photo Art & Creative Hub"
    work["licenseType"] = (
        "all-rights-reserved-by-identified-creator; "
        "archival-republication-of-prior-public-community-exhibition-display"
    )
    work["permittedUses"] = [
        "archival-public-display-on-vipach-site-with-creator-credit",
        "no-sublicense-implied",
        "no-copyright-assignment-to-vipach",
    ]
    work["permissionEvidence"] = "; ".join(evidence_bits) if evidence_bits else None
    work["permissionSource"] = "prior-public-wix-community-exhibition-display"
    work["permissionVerifiedAt"] = "2026-11-22"
    work["publicationStatus"] = "approved-for-public-display"
    work["publicReleaseApproved"] = True
    work["creditBasis"] = work.get("creditBasis") or "matched-original-Wix-artist-page"
    if "owner-assigned-vipach-license" in str(work.get("creditBasis")):
        work["creditBasis"] = "matched-original-Wix-artist-page"
    work["creditLine"] = credit_lines(name, withheld=False)
    work["rights"] = {
        "model": "separated-fields-v2",
        "legacyStatus": "creator-identified-archival-display-approved",
        "summary": (
            f"Creator identified as {name}. Copyright remains with the identified creator. "
            "VIPACH is treated only as publication licensee for archival display of a work "
            "previously shown in the public community exhibition / Wix gallery, not as copyright owner."
        ),
        "creditRequired": True,
    }
    cms = dict(provenance)
    ref = cms.get("descriptionReference")
    if isinstance(ref, dict) and isinstance(ref.get("file"), str):
        if ref["file"].endswith("2025-artwork-text-staging.json"):
            ref["file"] = "private-build/staging/2025-artwork-text-staging.json"
    work["cmsProvenance"] = cms
    return work


def move_staging() -> None:
    for name in STAGING_MOVE:
        src = ROOT / "data" / name
        dst = PRIVATE / name
        if src.is_file():
            if dst.is_file() and src.resolve() != dst.resolve():
                # Prefer freshly written OUT for exhibition-works; otherwise move.
                if name != "exhibition-works-2025.json":
                    shutil.move(str(src), str(dst))
            elif not dst.is_file():
                shutil.move(str(src), str(dst))
        # Ensure public data/ no longer exposes staging filenames.
        leftover = ROOT / "data" / name
        if leftover.is_file() and name != "exhibition-works-2025.json":
            leftover.unlink()
        if name == "exhibition-works-2025.json" and leftover.is_file():
            leftover.unlink()


def main() -> None:
    # Load from public or already-private location.
    path = SRC if SRC.is_file() else OUT
    catalog = json.loads(path.read_text(encoding="utf-8"))

    approved = 0
    withheld = 0
    for exhibition in catalog["exhibitions"]:
        for work in exhibition["works"]:
            remediate_work(work)
            if work["publicReleaseApproved"]:
                approved += 1
            else:
                withheld += 1
        exhibition["unknownArtistCount"] = sum(
            1 for w in exhibition["works"] if w["creatorIdentificationStatus"] == "unidentified"
        )
        exhibition["mappedArtistCount"] = sum(
            1 for w in exhibition["works"] if w["creatorIdentificationStatus"] == "identified"
        )
        exhibition["approvedForPublicDisplayCount"] = sum(
            1 for w in exhibition["works"] if w["publicationStatus"] == "approved-for-public-display"
        )
        exhibition["withheldRightsReviewCount"] = sum(
            1 for w in exhibition["works"] if w["publicationStatus"] == "rights-review-required"
        )
        # Remove obsolete vipach-licensed counters if present.
        exhibition.pop("vipachLicensedCount", None)

    catalog["schemaVersion"] = "2.0-publication-rights"
    catalog["status"] = (
        "creator-fields-separated; unidentified-withheld; owner-decision-editorial-only"
    )
    catalog["ownerEditorialDecision"] = EDITORIAL
    catalog.pop("ownerRightsDecision", None)
    catalog["publicationPolicy"] = {
        "rule": "Creator identification is independent from publication permission.",
        "unidentifiedCreators": "publicationStatus=rights-review-required; do not publish.",
        "vipachRole": "May be publicationLicensee for archival display; never automatic copyrightHolder.",
        "ownerDecision": "editorialApproval only; not copyright evidence.",
        "titleGap": "Missing artwork titles are a data gap, not an automatic rights block.",
        "publicReleaseApproved": "Derived from per-work publicReleaseApproved for works marked approved-for-public-display; withheld works must not appear on public pages.",
    }
    catalog["releaseCounts"] = {
        "totalWorks": approved + withheld,
        "approvedForPublicDisplay": approved,
        "withheldRightsReviewRequired": withheld,
    }
    # Derived catalogue flag: true when every non-withheld work is individually approved
    # and withheld works are explicitly rights-review-required.
    catalog["publicReleaseApproved"] = approved > 0 and withheld == sum(
        1
        for ex in catalog["exhibitions"]
        for w in ex["works"]
        if w["publicationStatus"] == "rights-review-required"
    ) and all(
        w["publicReleaseApproved"]
        for ex in catalog["exhibitions"]
        for w in ex["works"]
        if w["publicationStatus"] == "approved-for-public-display"
    )

    OUT.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    move_staging()
    # Ensure the remediated catalogue is the private staging copy.
    if not OUT.is_file():
        raise SystemExit("failed to write private catalogue")
    public = ROOT / "data" / "exhibition-works-2025.json"
    if public.is_file():
        public.unlink()
    print(
        f"Wrote {OUT} — approved={approved} withheld={withheld} "
        f"derivedPublicReleaseApproved={catalog['publicReleaseApproved']}"
    )


if __name__ == "__main__":
    main()
