# VIPACH design update — completed package

This package uses the uploaded redesign as the visual base and restores the missing production content/trust layers from the current repository.

## Restored / added
- working `js/main.js` accessible menu and privacy-first mailto form handler
- missing image/logo assets referenced by the redesign
- Életem képe and As I Like It Austria HU/EN/DE project pages
- current 1956 project link (`https://1956.vipach.at/`)
- Vienna + Budapest WhatsApp community links from the current live navigation
- SEO canonicals/hreflang plus stable entity graph
- `entity.jsonld`, `robots.txt`, `sitemap.xml`
- `llms.txt`, `llms-full.txt`, `ai.txt`
- standalone Privacy and AI Trust pages in HU/EN/DE
- `.well-known/security.txt`
- Központi ecosystem relationship using stable entity IDs
- retained Lighthouse and SEO/entity integrity GitHub workflows

## Important pre-deploy check
The static inquiry form intentionally does not claim server-side submission. It opens a mail client draft. If a real form backend is added later, update the privacy notice and implement consent/security appropriate to that provider.

## Legal note
The legal/privacy text is an operational website draft based on the current public ecosystem facts and does not replace individual Austrian legal advice. Re-check bank/payment/provider details before launch if those details are used operationally.
