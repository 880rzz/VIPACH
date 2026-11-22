# Release Verification Report (V3)

**Date:** 2026-11-22 (Europe/Vienna)  
**Domain readiness:** **NO-GO / NO DOMAIN CUTOVER**

## Current HEADs
Record the SHA **after** the V3 push. Do not present older commit CI (including former green `33bc4f9`) as the result of the newest HEAD.

| Repo | PR | Branch | Notes |
|---|---|---|---|
| VIPACH | https://github.com/880rzz/VIPACH/pull/3 | `cursor/master-audit-remediation-419a` | Re-run validate + editorial + lighthouse + public-artifact on newest HEAD |
| Exhibition | https://github.com/880rzz/Exhibition/pull/78 | `cursor/exhibition-engine-419a` | Public JSON sanitized; detailed licence evidence not published |

## Mandatory counts
1. Licence-verified publication permission: **0**
2. Prior Wix appearance only (`license-verification-required`): **37**
3. Withheld unidentified (`rights-review-required`): **3**
4. Public artifact excludes unverified/withheld exhibition images: **40 digests excluded** (`tools/build_public_artifact.py`)
5. Legacy workflow conflicts: closed (validate-only archive/cutover; Wix sync/mirror frozen)
6. CI: must be re-checked on newest HEAD after V3 push
7. Domain cutover: **NO-GO** (no CNAME, no deployment SHA binding, E2E NOT_RUN, licences unverified)

## Entity / ZVR
- ZVR `079797621` on Központi Szövetség only
- VIPACH brand is not an automatic contracting legal person / licensee
