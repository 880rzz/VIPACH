# Image Rights and Provenance (V3)

**Date:** 2026-11-22 (Europe/Vienna)

## Separated model
Private catalogue: `private-build/staging/exhibition-works-2025.json`

| Concept | Field(s) | Meaning |
|---|---|---|
| Prior public appearance | `priorPublicationProvenance` | Provenance only (Wix gallery/CMS observation) |
| Licence verification | `licenseVerificationStatus`, `permissionEvidence`, `permissionSource`, `permittedUses`, `permissionVerifiedAt` | Real publication authority |
| Attribution | `creatorName`, `copyrightHolder`, `copyrightHolderVerification` | Creator identity / attributed holder |
| Licensee | `publicationLicensee` | Actual legal person/org only when instrument names it — **not** the VIPACH brand alone |
| Editorial decision | `editorialApproval` | `isCopyrightEvidence: false`, `isPublicationLicenceEvidence: false` |

## Current counts
- Licence-verified approved for public display: **0**
- Prior Wix publication only (`license-verification-required`): **37**
- Unidentified (`rights-review-required`): **3**
- Aggregate: `publicationApprovalStatus: partial`, `publicReleaseApproved: false`

In-repo search for exhibitor declarations / nomination terms / contracts / written licences: **0 instruments found**.

## Public surfaces
- Detail pages do **not** embed unverified artworks.
- Selective Pages artifact excludes all 40 unverified/withheld exhibition image digests.
- Originals remain in `images/wix-mirror/` for private/archive use.
