# Release Verification Report

**Date:** 2026-11-22 (Europe/Vienna)  
**Domain readiness:** **NO DOMAIN CUTOVER**

## VIPACH — PR #3
| Field | Value |
|---|---|
| PR | https://github.com/880rzz/VIPACH/pull/3 |
| Branch | `cursor/master-audit-remediation-419a` |
| HEAD | `9e5f2afd2425b8e6ec4775e672c415c077f540cd` (`9e5f2af`) — re-check CI on this SHA before merge |
| Base | `main` |
| Production URL | https://www.vipach.at/ **still Wix** |
| CNAME / Pages www | **not configured** |

### CI truthfulness
- Prior green CI on older SHAs (`7752f52`, `61d818f`) is **not** automatically valid for later commits.
- `94dabf3` (image credit inject): **Lighthouse failed** — accessibility **0.95** on `/eletemkepe/` and `/asilikeit/` (`aria-required-children` from invalid `role="list"`).
- `23421ab` (remove invalid list role): validate + editorial green; Lighthouse was in progress / must be re-checked on the **latest** HEAD after this remediation push.
- Do not claim Lighthouse 100 until the **current** HEAD run is green.

### Image publication integrity
| Metric | Count |
|---|---|
| Gallery-specific archive images | 40 |
| CMS-matched | 37 |
| Unresolved creator attribution (withheld) | 3 |
| Approved for public display | 37 |
| Published on detail pages | approved only |

Rights model: separated fields in `private-build/staging/exhibition-works-2025.json`. Owner decision is editorial only (`isCopyrightEvidence: false`). Unidentified works are `rights-review-required`, not VIPACH-owned.

### Staging protection
- Removed public `/review/` surfaces.
- Moved CMS/rights inventories under `private-build/staging/`.
- Remaining cutover gap: selective Pages publish must omit `private-build/` (see preflight #12).

### Exhibition inventory honesty
- Historical/planned stubs: `migrationCompleteness` ≠ fully-migrated.
- SPONTÁN closing date: `closingDateStatus: open-editorial-question` (21 vs 22 Nov 2026).

## Exhibition — PR #78
| Field | Value |
|---|---|
| PR | https://github.com/880rzz/Exhibition/pull/78 |
| Branch | `cursor/exhibition-engine-419a` |
| HEAD at last sync | `5dc5c16` + follow-up sync commit on branch |
| Host | https://exhibition.vipach.at/ |
| Role | **Canonical public exhibition SoT** |

## Entity / ZVR
- `entity.jsonld`: ZVR `079797621` on Központi Szövetség only; VIPACH has `memberOf` Központi; no current school `isPartOf`.
- HU impresszum aligned: VIPACH not an independent registered legal person; BMI is heritage/programme context, not parentOrganization.

## Remaining blockers (domain)
See `docs/DOMAIN_CUTOVER_PREFLIGHT.md` items 1–15. Until complete: **NO DOMAIN CUTOVER**.
