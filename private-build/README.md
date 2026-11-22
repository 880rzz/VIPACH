# Private build sources

This tree holds **non-public** staging inventories used by CI and local generators.

## Why
`noindex` is not an access-control mechanism. On a GitHub Pages branch publish, every file in the published tree is reachable by URL unless a **selective public publish** excludes it.

## Contents
- `staging/` — Wix CMS exports, artwork text staging, candidates, artist roster, full 2025 works catalogue with rights fields
- `tools/` — local-only curatorial helpers (not linked from public HTML)

## Policy
- Do not link these paths from public pages, sitemaps, or robots Allow rules that imply they are public content.
- Before www cutover, publish via a filtered public tree / Pages artifact that **omits** `private-build/`.
- Integrity CI reads these files from `private-build/staging/` and fails if they reappear under public `data/`.
