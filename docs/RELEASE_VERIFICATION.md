# Release Verification Report (V4.1)

**Date:** 2026-11-22 (Europe/Vienna)  
**Domain readiness:** **NO-GO / NO DOMAIN CUTOVER**  
**PR merge readiness:** evaluate separately from domain cutover (see below).

## Current HEADs
Record the SHA **after** the V4 push. Do not present older commit CI as the result of the newest HEAD.

| Repo | PR | Branch | Notes |
|---|---|---|---|
| VIPACH | https://github.com/880rzz/VIPACH/pull/3 | `cursor/master-audit-remediation-419a` | Fail-closed public artifact; Pages release gate; strict preflight |
| VIPACH freeze | (dedicated) | `cursor/wix-sync-freeze-main-419a` | Removes weekly sync/mirror from **main** |
| Exhibition | https://github.com/880rzz/Exhibition/pull/78 | `cursor/exhibition-engine-419a` | Counts regenerated from works[]; 0 licence-verified |

## V4 public artifact gates
1. Missing/invalid private legal catalogue → **build fails** (empty denylist forbidden while unverified works remain).
2. `images/wix-mirror/` is **not** blanket-allowed; only positively licensed site assets publish.
3. `manifest.json`, `rendered-inventory.json`, and full `artifact-manifest.json` stay out of the public artifact.
4. Public receipt (`publish-receipt.json`) omits excluded digests/paths; private manifest stays under `private-build/`.
5. Every HTML/CSS/OG local image reference must resolve inside the artifact **and** be rights-approved.
6. Site photos (hero/events/studio) are rights-checked via `site-asset-rights.json`, not only the 40 catalogue works.
7. Automated regression: `tools/check_public_regression.py` + `tools/test_release_gate_negatives.py`.
8. Narrow allowlists for `en/`, `de/`, `css/`, `js/` (typed paths only).

## Pages deploy gate
- PR builds upload a **preview** artifact only.
- Live deploy requires `workflow_dispatch` + `RELEASE-GATE-ACK` + `approved_sha == github.sha` + E2E `**OVERALL: PASS**` citing that SHA + private manifest.
- `github-pages` environment is main-only; add required reviewers in Settings when the plan allows.
- See `docs/PAGES_PUBLISHING_SOURCE.md`.

## Mandatory counts (V4)
1. Licence-verified publication permission: **0**
2. Prior Wix appearance only (`license-verification-required`): **37**
3. Withheld unidentified (`rights-review-required`): **3**
4. Published public-artifact images: CC0 brand marks only (OM SYSTEM SVG withheld until logo licence) (see `public-dist/publish-receipt.json` after build)
5. Missing HTML/CSS/OG assets in artifact: **0** (enforced)
6. Main Wix sync freeze: dedicated PR required (feature-branch FREEZE-ACK alone is insufficient)
7. Domain cutover: **NO-GO** until DNS export, CNAME/HTTPS/deployed-SHA evidence, E2E PASS, and licences exist

## Two separate decisions
1. **Safe to merge remediation PRs?** — after CI green on newest HEADs and main freeze PR reviewed (still no domain change).
2. **Safe to move www DNS?** — only when preflight `domainCutover=GO` on the exact release HEAD. Currently **NO-GO**.

## Entity / ZVR
- ZVR `079797621` on Központi Szövetség only
- VIPACH brand is not an automatic contracting legal person / licensee
