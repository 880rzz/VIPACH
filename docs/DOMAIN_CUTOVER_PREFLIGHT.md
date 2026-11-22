# Wix → GitHub Pages domain cutover preflight (V4.2)

**Status:** **NO-GO** for www DNS cutover. Plan and evidence tooling only. Agents must not change DNS.

**Date:** 2026-11-22 (Europe/Vienna)

## Dual gates (do not conflate)

| Gate | Meaning | Automatic DNS? |
|---|---|---|
| `pagesDeployReady` | Selective `public-dist` + workflow `RELEASE-GATE-ACK` + `PAGES-ONLY` + approved SHA + CI-bound E2E | No |
| `domainCutover` | Full redirect proofs + DNS zone export + CNAME/HTTPS/mail + Pages source API confirmation + E2E | No — human only |

Run: `python3 tools/check_cutover_preflight.py` → `docs/PREFLIGHT_CHECK_RESULTS.json`.

## Evidence checklist

| # | Requirement | Status |
|---|---|---|
| 1 | Full Wix URL inventory | `private-build/staging/wix-url-inventory.json` (~90 URLs from sitemap) |
| 2 | Redirect matrix | `docs/URL_REDIRECT_MAP.csv` — gaps + planned-308 remain ⇒ not PASS |
| 3 | Real 301/308 layer | `docs/REDIRECT_LAYER.md` + `redirects/proposed.json` — **not activated on www** |
| 4 | Pages custom domain + CNAME evidence | Missing runtime JSON |
| 5 | HTTPS evidence | Missing runtime JSON |
| 6 | Apex/www policy | Undecided in evidence files |
| 7 | `exhibition.vipach.at` untouched | Policy check PASS |
| 8 | MX/SPF/DKIM/DMARC | Missing `dns-mail-records-evidence.json` |
| 9 | Zone export | Missing `dns-zone-export.txt` |
| 10 | Machine E2E PASS bound to CI run + artifact SHA-256 | Produced by CI via `tools/run_preview_e2e.py` |
| 11 | Canonical/hreflang/sitemap/robots | Repo OK; re-validate on live www after cutover |
| 12 | No private-build / unverified images in artifact | Fail-closed build PASS |
| 13 | GSC + sitemap | After HTTPS only |
| 14 | DNS rollback plan | `docs/DNS_ROLLBACK_PLAN.md` |
| 15 | Deployed SHA == approved SHA | Missing `pages-deployed-sha.json` |
| 16 | Image rights gate | Catalogue + site-asset-rights; Exhibition SPONTÁN still OPEN |
| 17 | Pages source = GitHub Actions | **MANUAL BLOCKER** (API 403) — see `docs/PAGES_PUBLISHING_SOURCE.md` |

## Fail-closed rules
- `planned-308` / `planned-301` never count as redirect PASS.
- Markdown-only E2E PASS never counts.
- JSON E2E without CI run id / journey coverage / receipt hash match never counts.
- Completing this checklist does **not** authorize DNS mutation.

Current expected outcome: **domainCutover = NO-GO**.
