# Redirect layer (V4.2)

**Activation:** NOT active on www.vipach.at.

## Why
GitHub Pages does not provide general-purpose server-side 301/308 for arbitrary legacy Wix paths. A separate redirect layer is required at cutover (e.g. Cloudflare Redirect Rules, or a tiny Workers/proxy front).

## Inventory source
Wix sitemap crawl → `private-build/staging/wix-url-inventory.json` (90 URLs).

## Matrix
`docs/URL_REDIRECT_MAP.csv` — **93** rows; gaps=39; planned_unproven=53; proven HTTP=0.

## Rule
`planned-308` / `planned-301` is **never** preflight PASS. PASS requires live proven status codes after the redirect layer is enabled on a non-www preview host (not done in V4.2).

## Proposed rules file
`redirects/proposed.json` (inactive).
