#!/usr/bin/env python3
"""V3: separate Wix provenance from verified publication licence evidence.

Searched docs/private-build for exhibitor declarations, entry terms, contracts,
and written licences — none found as verifiable licence instruments. Therefore
identified works with only prior Wix/gallery provenance move to
license-verification-required and are withheld from public publication.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "private-build/staging/exhibition-works-2025.json"

EDITORIAL = {
    "decidedAt": "2026-11-22",
    "timezone": "Europe/Vienna",
    "source": "VIPACH project owner editorial instruction + professional audit V3",
    "decision": (
        "Keep creator attribution where identified. Do not treat prior Wix publication "
        "as a verified publication licence. Do not invent VIPACH copyright ownership."
    ),
    "role": "editorial",
    "isCopyrightEvidence": False,
    "isPublicationLicenceEvidence": False,
}

LICENCE_AUDIT = {
    "auditedAt": "2026-11-22",
    "timezone": "Europe/Vienna",
    "searchedFor": [
        "exhibitor declarations",
        "entry / nomination terms",
        "artist contracts",
        "written publication licences",
        "usage-scope grants",
    ],
    "locationsChecked": [
        "docs/",
        "private-build/staging/",
        "data/",
    ],
    "verifiableLicenceInstrumentsFound": 0,
    "conclusion": (
        "No exhibitor declaration, nomination terms, contract, or written licence "
        "instrument was found in-repo that proves the scope of ongoing archival "
        "republication rights. Prior Wix/community-gallery appearance is retained "
        "only as provenance."
    ),
}


def credit_lines(name: str | None, status: str) -> dict:
    if status == "rights-review-required":
        return {
            "hu": "Alkotó: azonosítás / jogi felülvizsgálat alatt — nem publikált",
            "en": "Creator: identification / rights review pending — not published",
            "de": "Urheber:in: Identifikation / Rechteprüfung ausstehend — nicht veröffentlicht",
        }
    assert name
    return {
        "hu": f"Alkotó: {name} (publikációs licenc ellenőrzés alatt)",
        "en": f"Artist: {name} (publication licence under verification)",
        "de": f"Kunstschaffende: {name} (Publikationslizenz in Prüfung)",
    }


def remediate_work(work: dict) -> None:
    name = (work.get("creatorName") or work.get("artistName") or "").strip() or None
    work["creatorName"] = name
    work["artistName"] = name
    work["editorialApproval"] = EDITORIAL

    # Preserve prior public appearance as provenance only.
    evidence = work.get("evidence") or {}
    provenance = work.get("cmsProvenance") or {}
    prior_bits = []
    if provenance.get("wixRecordId"):
        prior_bits.append(f"wixRecordId:{provenance['wixRecordId']}")
    if provenance.get("matchingMediaId"):
        prior_bits.append(f"matchingMediaId:{provenance['matchingMediaId']}")
    gallery = evidence.get("gallerySource")
    if gallery:
        prior_bits.append(f"priorPublicGallery:{gallery}")
    work["priorPublicationProvenance"] = {
        "observedPriorPublicDisplay": bool(prior_bits or gallery or name),
        "evidenceType": "provenance-only",
        "evidence": "; ".join(prior_bits) if prior_bits else None,
        "source": "prior-wix-community-gallery-and-or-cms-record",
        "provenanceCheckedAt": "2026-11-22",
        "note": (
            "Records that the image/creator mapping was observed on prior public "
            "VIPACH Wix surfaces. This is not a verified publication licence."
        ),
    }
    # CMS/source check timestamp is provenance, not licence verification.
    work["provenanceVerifiedAt"] = "2026-11-22"
    work["permissionVerifiedAt"] = None
    work["permissionEvidence"] = None
    work["permissionSource"] = None
    work["permittedUses"] = []
    work["publicationLicensee"] = None
    work["licenseType"] = None
    work["licenseVerificationStatus"] = (
        "absent"
        if name is None
        else "license-verification-required"
    )

    if name is None:
        work["creatorIdentificationStatus"] = "unidentified"
        work["copyrightHolder"] = None
        work["copyrightHolderVerification"] = "unknown"
        work["publicationStatus"] = "rights-review-required"
        work["publicReleaseApproved"] = False
        work["creditBasis"] = "unidentified-creator; withheld"
        work["creditLine"] = credit_lines(None, "rights-review-required")
        work["rights"] = {
            "model": "separated-fields-v3",
            "summary": (
                "Creator unidentified. No VIPACH copyright claim. Withheld until "
                "creator identity and publication authority are separately verified."
            ),
        }
        return

    work["creatorIdentificationStatus"] = "identified"
    work["copyrightHolder"] = name
    work["copyrightHolderVerification"] = "attributed-unverified"
    work["publicationStatus"] = "license-verification-required"
    work["publicReleaseApproved"] = False
    work["creditBasis"] = work.get("creditBasis") or "matched-original-Wix-artist-page"
    if "owner-assigned-vipach-license" in str(work.get("creditBasis")):
        work["creditBasis"] = "matched-original-Wix-artist-page; licence-unverified"
    work["creditLine"] = credit_lines(name, "license-verification-required")
    work["rights"] = {
        "model": "separated-fields-v3",
        "summary": (
            f"Creator attributed as {name}. Copyright holder remains the attributed "
            "person pending verification. Prior Wix publication is provenance only. "
            "No verified publication licence instrument found in-repo; VIPACH brand "
            "is not recorded as contracting legal person/licensee."
        ),
    }


def main() -> None:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    licence_verified = 0
    prior_wix_only = 0
    rights_review = 0
    for exhibition in catalog["exhibitions"]:
        for work in exhibition["works"]:
            remediate_work(work)
            status = work["publicationStatus"]
            if status == "approved-for-public-display" and work.get("publicReleaseApproved"):
                licence_verified += 1
            elif status == "license-verification-required":
                prior_wix_only += 1
            elif status == "rights-review-required":
                rights_review += 1
        exhibition["mappedArtistCount"] = sum(
            1 for w in exhibition["works"] if w.get("creatorIdentificationStatus") == "identified"
        )
        exhibition["unknownArtistCount"] = sum(
            1 for w in exhibition["works"] if w.get("creatorIdentificationStatus") == "unidentified"
        )
        exhibition["licenceVerifiedCount"] = sum(
            1
            for w in exhibition["works"]
            if w.get("publicationStatus") == "approved-for-public-display"
            and w.get("publicReleaseApproved") is True
        )
        exhibition["priorWixPublicationOnlyCount"] = sum(
            1 for w in exhibition["works"] if w.get("publicationStatus") == "license-verification-required"
        )
        exhibition["withheldRightsReviewCount"] = sum(
            1 for w in exhibition["works"] if w.get("publicationStatus") == "rights-review-required"
        )
        exhibition.pop("approvedForPublicDisplayCount", None)
        exhibition.pop("vipachLicensedCount", None)

    catalog["schemaVersion"] = "3.0-licence-evidence"
    catalog["status"] = (
        "provenance-separated-from-licence; no-verified-licence-instruments-in-repo; partial"
    )
    catalog["ownerEditorialDecision"] = EDITORIAL
    catalog["licenceInstrumentAudit"] = LICENCE_AUDIT
    catalog["publicationPolicy"] = {
        "priorPublication": "Provenance only; never sufficient alone for publicReleaseApproved.",
        "licence": "Requires exhibitor declaration / terms / contract / written licence with scope.",
        "vipachBrand": "Community brand name is not an automatic contracting legal person.",
        "legalSponsorCandidate": (
            "Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetsége (ZVR 079797621) "
            "may be recorded as publicationLicensee only after a verified instrument names it."
        ),
        "titleGap": "Missing titles remain a data gap, not a licence proof.",
    }
    catalog["releaseCounts"] = {
        "totalWorks": licence_verified + prior_wix_only + rights_review,
        "licenceVerifiedApprovedForPublicDisplay": licence_verified,
        "priorWixPublicationOnlyLicenseVerificationRequired": prior_wix_only,
        "rightsReviewRequiredUnidentified": rights_review,
        "withheldFromPublicArtifact": licence_verified + prior_wix_only + rights_review - licence_verified,
    }
    # Aggregate must not look fully approved.
    catalog["publicationApprovalStatus"] = "partial"
    catalog["publicReleaseApproved"] = False
    if licence_verified == 0 and prior_wix_only == 37 and rights_review == 3:
        catalog["releaseCounts"]["withheldFromPublicArtifact"] = 40

    CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "licenceVerified": licence_verified,
                "priorWixOnly": prior_wix_only,
                "rightsReview": rights_review,
                "publicationApprovalStatus": catalog["publicationApprovalStatus"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
