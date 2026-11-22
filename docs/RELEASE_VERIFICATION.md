# Release Verification Report

**Date:** 2026-11-22 (Europe/Vienna)

## VIPACH repository
| Field | Value |
|---|---|
| Base | `main` @ `1eafe84` (image sync commits; commercial-era live Wix still authoritative on domain) |
| PR #1 | open — `steward/ecosystem-first-principles-20260910` @ `c7db0ac` — validate ✅ lighthouse ❌ |
| PR #2 | open draft — `feat/editorial-press-hu-en-de-20261120` @ `eda21d7` — editorial/validate ✅ lighthouse ❌ |
| Consolidation branch | `cursor/master-audit-remediation-419a` @ `7752f52` |
| Merge to main | **not done** (policy + blockers) |
| Production URL | https://www.vipach.at/ still Wix |
| Static preview | GitHub Pages capable; cutover not verified |

## Exhibition repository
| Field | Value |
|---|---|
| Live | https://exhibition.vipach.at/ |
| Hosting | GitHub Pages (`CNAME` exhibition.vipach.at) |
| Content | SPONTÁN 2026 reference implementation |
| Engine branch | `cursor/exhibition-engine-419a` @ `5dc5c16` |
| Engine PR | https://github.com/880rzz/Exhibition/pull/78 (draft) |

## CI notes
- Lighthouse gates failed on both open VIPACH PRs historically; treat as release blocker until re-run green on consolidation branch.
- Editorial integrity + entity integrity must pass locally before merge.

## Explicit non-claims
- Not production-ready cutover.
- Not all exhibitions rights-cleared.
- Not merge-complete for PR #1/#2 into main.

## Lighthouse remediation (2026-11-22)
Root cause of CI performance failures: editorial pages used `images/logo.png` (~2.9 MB) as favicon. Replaced sitewide favicons with `images/logo-wikimedia.webp` (~32 KB). Local smoke: home performance score 1.0.

## CI status (VIPACH #3)
- Head `7752f52` — **validate**, **editorial**, **lighthouse** all green (2026-11-22 Europe/Vienna).
- Draft PR remains non-merged; live www.vipach.at is still Wix; cutover not claimed.
