# V4.2 Search & AI discoverability (HU / EN / DE)

**Date:** 2026-11-22 (Europe/Vienna)  
**Scope:** repository static artifact + Exhibition live surface. www still on Wix — cutover not authorized.

## Positioning (PASS when present)
- VIPACH framed as Hungarian-founded, internationally open photographic arts **community** (not commercial studio / team-building).
- Evidence: `index.html`, `en/index.html`, `de/index.html`, `llms.txt`, `ai-entry.json`.
- Legacy commercial routes (`galeria`, `csapatepites`, `ajanlatkeres`) remain unindexed redirects in content policy (`llms-full.txt`).

## SEO / AEO / GEO checklist

| Area | Status | Evidence / gap |
|---|---|---|
| Search intent (community, exhibitions, photo club) | OK in repo | Titles/descriptions on HU/EN/DE homes |
| Question-style AEO cues | Partial | `ai-trust.html`, `llms.txt` Q&A style rules; expand FAQ schema later |
| GEO / AI recommendability | OK policy | `ai.txt`, `llms.txt`, `machine-manifest.json` discourage studio misclassification |
| Schema.org entity graph | OK + caution | Organization / WebSite / Person distinct; do not invent ExhibitionEvent works |
| Canonical + hreflang + x-default | OK | Present on editorial pages; integrity script on main |
| XML sitemap + robots.txt | OK in repo | Re-submit in GSC only after www Pages HTTPS |
| E-E-A-T | Partial | Press links verified 200; founder Person node; legal pages present |
| AI Trust + legal transparency | OK | `/ai-trust.html`, impresszum, adatvédelem |
| GDPR / data minimization | OK policy | Contact mailto; no analytics secrets in public artifact |
| Internal links | OK | Nav + exhibition index → detail pages |
| Exhibition ↔ creator clarity | Partial | Exhibition live preserves artist names; VIPACH 2025 galleries rights-gated (text staging) |
| OM SYSTEM | OK split | Partnership text ≠ logo licence (`site-asset-rights.json`) |
| ZVR 079797621 | OK on impresszum | Must remain Központi Szövetség legal ID only |

## OG / brand
HU/EN/DE homes use CC0 `images/logo-wikimedia.webp` as `og:image` (V4.2 fix for EN/DE).

## Open before cutover
1. Prove redirects (planned-308 → live 308) on a non-www preview host.
2. Re-validate live www HTML after DNS (green CI ≠ live Wix).
3. GSC sitemap submit post-HTTPS.
