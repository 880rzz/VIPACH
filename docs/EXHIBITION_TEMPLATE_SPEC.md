# Exhibition Template Spec

**Owner repo:** 880rzz/Exhibition  
**Reference implementation:** SPONTÁN 2026 on https://exhibition.vipach.at/

## Stable chrome (do not fork per show)
Typography, colour, navigation, hero, concept, curator block, artist intros, artwork gallery + lightbox, partners/supporters slot, contact/legal footer, SEO/schema/language architecture (`/` EN, `/hu/`, `/de/`).

## Per-exhibition data
title, subtitle, cover, dates, venue, curator text, organizers, artists, works, photos, optional price list, sponsors, press, tickets/registration, status (`planned|active|closed`).

## Target layout
```
Exhibition/
  data/exhibitions/<slug>.json
  templates/
  scripts/build-exhibitions.mjs
  scripts/validate-schema.mjs
  exhibitions/<slug>/  (generated)
```

## URL policy
- Durable slug paths: `/spontan-2026/`, `/hu/spontan-2026/`, `/de/spontan-2026/`.
- Current featured landing may remain `/` but must not destroy previous archives.
- VIPACH `fotokiallitasok` links into Exhibition archive; do not maintain conflicting databases.

## Sponsor scoping
OM SYSTEM Shop appears only when the exhibition data marks it; never inherited by default.
