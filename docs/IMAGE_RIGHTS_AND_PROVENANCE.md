# Image Rights and Provenance

**Date:** 2026-11-22 (Europe/Vienna)

## Brand logo
- Source: Wikimedia Commons `File:VIPACH-logo.jpg`, author VargaZsuzsi1, CC0 1.0.
- Local original: `images/logo-wikimedia.jpg` (2048×2048), SHA-256 in `data/logo-provenance.json`.
- Web derivative: `images/logo-wikimedia.webp` (480×480).
- Rule: do not regenerate or restyle the mark; keep legacy `images/logo.png` only for compatibility.

## OM SYSTEM marks
- VIPACH partner SVG: `images/om-system-partner.svg`.
- Exhibition supporter SVG: Exhibition repo `assets/om-system-supporter.svg`.
- No exclusivity / fee / ambassador claims without evidence.

## Separated publication-rights model (required)
Catalogue (private build only): `private-build/staging/exhibition-works-2025.json`

Per work, these fields are independent:

| Field | Meaning |
|---|---|
| `creatorName` | Identified creator, or null |
| `creatorIdentificationStatus` | `identified` \| `unidentified` |
| `copyrightHolder` | Copyright claimant (identified creator, or null) |
| `publicationLicensee` | Who may publish/display (VIPACH only when evidenced) |
| `licenseType` | Licence characterisation |
| `permittedUses` | Explicit allowed uses |
| `permissionEvidence` | Concrete evidence string/refs |
| `permissionSource` | Where permission comes from |
| `permissionVerifiedAt` | Verification date |
| `editorialApproval` | Owner/editor decision; **`isCopyrightEvidence: false`** |
| `publicationStatus` | `approved-for-public-display` \| `rights-review-required` |
| `publicReleaseApproved` | Per-image boolean |

Rules:
- Naming a creator does **not** prove publication permission.
- Unidentified creators do **not** become VIPACH copyright property.
- Owner editorial instructions are preserved under `editorialApproval` / `ownerEditorialDecision` and are **not** copyright evidence by themselves.
- VIPACH may be a **publication licensee** for archival display; do not claim VIPACH is the copyright holder unless separately evidenced.
- Missing artwork titles are a **data gap** (`titleDataStatus`), not an automatic rights block.
- Catalogue-level `publicReleaseApproved` is **derived** from per-work states.

### Current 2025 counts
- Total gallery-specific works: **40**
- Approved for public display: **37**
- Withheld (`rights-review-required`): **3**  
  `eletemkepe-6a0485e910a1`, `eletemkepe-ac4f36f8a01d`, `asilikeit-3c51b19aa027`

### Public surfaces
- HU/EN/DE `/eletemkepe/` and `/asilikeit/` inject **approved works only**.
- Staging JSON, CMS exports, artist roster, and review UI are **not** public catalogue surfaces (`private-build/`).

## Local mirrors
- First-party mirrors under `images/wix-mirror/` with `manifest.json`.
- Do not delete mirrored files; do not hotlink Wix media on final public pages.

## Domain cutover
Image-rights remediation ≠ DNS/hosting cutover. See `docs/DOMAIN_CUTOVER_PREFLIGHT.md`. **NO DOMAIN CUTOVER** until that checklist is fully evidenced.
