# SEO / GEO / AI Trust Audit

**Date:** 2026-11-22 (Europe/Vienna)

## Live vs repository
| Surface | Hosting observed 2026-11-22 | Notes |
|---|---|---|
| https://www.vipach.at/ | Wix (parastorage / x-wix-request-id) | Production still Wix; static repo not cut over |
| https://exhibition.vipach.at/ | GitHub Pages | SPONTÁN live |

## Entity / AI files checked
- `entity.jsonld` — PR #1 semantics restored on consolidation branch (no school `isPartOf`).
- `ai-entry.json` v1.2 — `community_framework` + `relationship_to_school` (no ambiguous `parent`).
- `llms.txt` / `llms-full.txt` — relationship rules + OM SYSTEM scope + expanded exhibition list.
- `ai.txt`, `machine-manifest.json`, robots + sitemap present.

## Hreflang / canonical
Editorial HU/EN/DE pages carry hu, en, de-AT, x-default. Integrity script enforces parity.

## Press link HTTP check (2026-11-22)
All primary press URLs in `media-megjelenesek.html` returned HTTP 200 (Rólunk.at, ORF Volksgruppen, magyarforradalom1956.hu, Wikipedia, Wikidata).

## Schema risks remaining
- Do not assert VIPACH as independent legal person without source.
- ExhibitionEvent entities for incomplete historical shows must not invent works/artists.
- Keep Organization / Person / ExhibitionEvent / VisualArtwork distinct.

## V4.2 updates
- EN/DE homes now include CC0 `og:image` (`images/logo-wikimedia.webp`).
- Discoverability matrix: `docs/V42_DISCOVERABILITY.md`.
- Redirect inventory expanded from Wix sitemap; `planned-308` ≠ PASS (`docs/REDIRECT_LAYER.md`).

## Cutover SEO plan (not executed)
1. Finish rights-cleared exhibition pages.
2. Map every indexed Wix URL → static canonical with proven 301/308.
3. Publish redirects for `/fotokiallitasok/touch|enano|femmefatale`, artist CMS, event-details.
4. Re-verify live HTML on www after DNS change — green CI ≠ live.
