# Wix → GitHub Pages domain cutover preflight

**Status:** **NO DOMAIN CUTOVER** — plan only. Do **not** change `www.vipach.at` DNS yet.

**Date:** 2026-11-22 (Europe/Vienna)

Same-domain hosting move does **not** require Google Search Console Change of Address. URL path changes and the new sitemap still must be handled.

## Required evidence checklist

| # | Requirement | Current evidence / gap |
|---|---|---|
| 1 | Full Wix URL inventory (Blog, Events, CMS, forms, dynamic artist pages) | Partial in `docs/EXHIBITION_MIGRATION_INVENTORY.md` + Wix staging under `private-build/staging/`. **Gap:** complete crawl of Blog/Events/forms/dynamic `/artist/*` still required before cutover. |
| 2 | Old URL → new URL mapping table | Partial for main editorial + `/eletemkepe/`, `/asilikeit/`. **Gap:** publish a complete `docs/URL_REDIRECT_MAP.csv` covering every live Wix path. |
| 3 | Real HTTP 301/308 mechanism for path changes | **Gap:** GitHub Pages needs explicit redirect files / Actions / edge rules. Not implemented for www. |
| 4 | GitHub Pages custom domain + domain verification | VIPACH: **no `CNAME` in repo**. Exhibition already uses `exhibition.vipach.at`. **Gap:** add verified Pages custom domain for www only at cutover time. |
| 5 | HTTPS certificate + HSTS strategy | **Gap:** document Pages-managed cert + optional HSTS after stable HTTPS. |
| 6 | Apex + www both work | **Gap:** decide apex→www or www→apex; configure DNS + Pages accordingly. |
| 7 | `exhibition.vipach.at` unchanged | Keep Exhibition Pages + DNS untouched during www cutover. |
| 8 | MX/SPF/DKIM/DMARC preserved | **Gap:** export current DNS zone before any change; mail records must not be overwritten. |
| 9 | Full subdomain + critical DNS inventory | **Gap:** capture complete zone (www, exhibition, mail, verification TXT, etc.). |
| 10 | Contact / user journeys E2E | Contact forms and BMI registration links must be retested on Pages preview. **Gap:** formal E2E sign-off. |
| 11 | Canonical, hreflang, sitemap, robots validation | Present on consolidation branch; re-validate on the exact production commit after cutover. |
| 12 | Personal / internal file publication check | Staging moved to `private-build/`. **Gap:** selective public publish must omit `private-build/` (branch-wide Pages would still expose it). |
| 13 | GSC verification + new sitemap submit | After HTTPS www on Pages: submit sitemap; no Change of Address needed for same domain. |
| 14 | Documented DNS rollback / incident plan | Rollback = restore previous Wix DNS targets from zone export; keep Wix site unpublished-but-recoverable until soak period ends. |
| 15 | Production version == served commit proof | **Gap:** after cutover, record Pages deployed SHA and compare to approved release tag/commit. |

## Explicit non-permission
Technical PR mergeability ≠ domain readiness. Until every row above is evidenced: **NO DOMAIN CUTOVER**.


## Executable checks (V4 — strict)
Run `python3 tools/check_cutover_preflight.py` and read `docs/PREFLIGHT_CHECK_RESULTS.json` (regenerated from current HEAD every run).

Fail-closed rules:
- Any unresolved URL-matrix **gap** ⇒ not PASS
- DNS **plan docs** do not substitute for `private-build/staging/dns-zone-export.txt`
- CNAME / HTTPS / deployed SHA require evidence JSON tied to the current HEAD
- E2E PASS requires the exact line `**OVERALL: PASS**` **and** a citation of the current HEAD
- Image-rights gate covers **every** published artifact image (no arbitrary minimum)
- Negative suite: `python3 tools/test_release_gate_negatives.py`

Current expected outcome: **NO-GO** until those evidence files and licences exist. DNS is never modified by these tools.
