# Forensic Audit — VIPACH & Exhibition

**Date:** 2026-11-22 (Europe/Vienna)

## What existed on `main`
- Commercial-era static pages + Wix image sync automation.
- Incorrect school hierarchy in `entity.jsonld` (`isPartOf` BMI school; school lists VIPACH as `subOrganization`).
- `ai-entry.json` ambiguous `ecosystem.parent`.
- No merged PR #1/#2 content.

## What PR #1 completed
Files: `entity.jsonld`, `ai-entry.json`, `llms.txt`, `js/main.js`, `.github/workflows/seo-entity-integrity.yml`.  
Fix: remove false current school subordination; keep Központi `memberOf`; CI guards.

## What PR #2 completed
78 files: trilingual editorial IA, press archive, OM SYSTEM partner block, Commons logo import, 2025 exhibition staging/mirrors, integrity tooling, commercial route retirement, SPONTÁN index link.  
**Gap:** did **not** include PR #1 entity semantics (still had school `isPartOf`).

## What works live
- www.vipach.at = Wix Premium published site (updated 2026-11-10).
- exhibition.vipach.at = GitHub Pages SPONTÁN site (on-view window published as 15–21 Nov 2026).
- Wix Events API: SPONTÁN end timestamp 2026-11-22T22:59:00Z.

## What was missing / risky
1. PR #2 overwriting PR #1 identity fix if merged alone.
2. Incomplete historical exhibition migration (Touch / Én a NŐ / Famme Fatale).
3. Artwork rights owner-resolved 2026-11-22: named artists credited; 3 unmatched images → VIPACH license; placeholder duplication remains documented in CMS staging.
4. Lighthouse CI red.
5. Domain cutover not prepared; claiming “live static” would be false.
6. Title spelling Famme vs Femme; year SEO inconsistencies on historical pages.

## Consolidation actions in this branch
- Applied PR #1 entity/CI/js heading semantics onto PR #2 base.
- Expanded `data/exhibitions.json` inventory + migration matrix docs.
- Updated official positioning copy HU/EN/DE.
- Documented SPONTÁN date dual-source reconciliation.
- Exhibition engine templating delegated to Exhibition repo PR.
