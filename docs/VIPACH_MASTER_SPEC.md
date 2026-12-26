# VIPACH Master Spec

**Date:** 2026-11-22 (Europe/Vienna)  
**Repos:** 880rzz/VIPACH  
**Working branch:** `cursor/master-audit-remediation-419a` (consolidates PR #2 editorial work + PR #1 ecosystem semantics)

## Positioning (canonical meaning)
VIPACH is a Hungarian-founded, internationally open photographic arts community based in Vienna. It is **not** a commercial photo studio, video service, corporate photography team or team-building business.

Central communication idea: **Photography is a shared language.**  
Tagline retained: **Hozd elő magadból a Művészt! / Bring out the Artist in you! / Entdecke die Künstlerin oder den Künstler in dir!**

Official trilingual introductions live on `index.html` / `bemutatkozas.html` and language mirrors.

## Institutional relationships (machine-readable)
- `memberOf` Központi Szövetség (`https://www.kozpontiszovetseg.at/#organization`, ZVR 079797621).
- BMI Fotóklub / Bécsi Magyar Iskola = **heritage and programme context only**.
- Forbidden: VIPACH `isPartOf` / `parentOrganization` school; school `subOrganization` VIPACH; ambiguous `ecosystem.parent` key in `ai-entry.json`.
- Protected by `.github/workflows/seo-entity-integrity.yml`.

## VIPACH for Business / VIPACH Form (2026-12-26 transition)
The founding team of UKKV Wien (association in formation) intends to take these separate digital market-entry initiatives forward for Hungarian companies entering Austria. Neither the association's legal registration nor the transfer of legal operation and data processing is verified in this source. Treat current Business/Form legal notices as authoritative and do not infer shared control/consent or affiliate the photography enterprise with these planned activities. The cultural photo club remains independent of participation in these initiatives.

## Partners
- **OM SYSTEM** — VIPACH professional partner (site-level, restrained).
- **OM SYSTEM Shop** — featured supporter of **SPONTÁN 2026 only** (event-level).
- Registry: `data/partners.json`.

## Logo
- Wikimedia Commons `File:VIPACH-logo.jpg` (CC0), provenance in `data/logo-provenance.json`.
- Site uses `images/logo-wikimedia.webp`; original `images/logo-wikimedia.jpg` retained; legacy `images/logo.png` compatibility only.

## Information architecture
Primary cultural nav: Főoldal · Rólunk · Kiállításaink · Sajtó · Fotóklub · Kapcsolat (HU/EN/DE).
Retired commercial routes remain noindex refresh landings.

## Exhibition strategy
- VIPACH site = community home + archive index + press + club.
- `880rzz/Exhibition` / https://exhibition.vipach.at/ = reusable exhibition presentation engine.
- Engine PR: https://github.com/880rzz/Exhibition/pull/78 (`cursor/exhibition-engine-419a`).
- VIPACH inventory mirror: `data/exhibitions.json` (expanded 2026-11-22); keep Exhibition data files as the presentation source of truth once merged.

## Release posture
- Live production www.vipach.at remains **Wix** as of 2026-11-22.
- This repository is the static migration candidate; do **not** claim cutover until DNS/hosting verification.
- Exhibition subdomain is already on **GitHub Pages**.
