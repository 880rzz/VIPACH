# Exhibition Migration Inventory

**Audit date:** 2026-11-22 (Europe/Vienna)  
**Primary machine inventory:** `data/exhibitions.json`

| exhibitionId | Original Wix URL | New URL | Year/dates | Artists | Works | Images | Rights | Languages | Status | Source | Missing |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vipach-exhibition-touch-2-0-2024 | https://www.vipach.at/fotokiallitasok/touch | planned https://exhibition.vipach.at/touch-2-0/ | 2024 (index); page SEO inconsistently says 2025 | MISSING | MISSING | not migrated | not_migrated | HU/EN/DE text stubs | inventory | Wix fotokiallitasok | dates, venue address, curator, artists, works, images, rights |
| vipach-exhibition-en-a-no-2024 | https://www.vipach.at/fotokiallitasok/enano | planned https://exhibition.vipach.at/en-a-no/ | 2024 | MISSING | MISSING | not migrated | not_migrated | HU/EN/DE text stubs | inventory | Wix | venue, dates, curator, artists, works, images |
| vipach-exhibition-famme-fatale-2025 | https://www.vipach.at/fotokiallitasok/femmefatale | planned https://exhibition.vipach.at/famme-fatale/ | opened 2025-03-02; end MISSING | Barabás Eszter, Bánhalmi Norbert (documented) | MISSING | not migrated | not_migrated | HU/EN/DE | inventory | Wix | closing date, full catalogue, images, rights; spelling Famme vs Femme |
| vipach-exhibition-as-i-like-it-austria-2025 | https://www.vipach.at/asilikeit | https://www.vipach.at/asilikeit/ (+ planned exhibition engine slug) | 2025-11-30 – 2025-12-06 | 19 profiles | claimed incomplete | 20 mirrored gallery candidates | artist-attributed or VIPACH-licensed (1 unmatched → VIPACH) | HU/EN/DE | credited gallery on detail pages | Wix + local mirror | domain cutover still separate |
| vipach-exhibition-eletem-kepe-2025 | https://www.vipach.at/eletemkepe | https://www.vipach.at/eletemkepe/ | 2025-12-07 – 2025-12-13 (static); Wix event end 2025-12-12 | 15 profiles | 20 claimed | 20 mirrored gallery candidates | artist-attributed or VIPACH-licensed (2 unmatched → VIPACH) | HU/EN/DE | credited gallery on detail pages | Wix + local mirror | closing-date dual source; domain cutover still separate |
| vipach-exhibition-spontan-2026 | https://www.vipach.at/event-details/spontan-vipach-fotokiallitas-2026 | https://exhibition.vipach.at/ (+ planned /spontan-2026/) | Opening 2026-11-15 17:00; Exhibition site on-view 15–21 Nov; Wix Events end 2026-11-22 | 16 | 20 | in Exhibition repo | managed-in-exhibition-repo | HU/EN/DE | live-on-exhibition-subdomain | Exhibition + Wix Events | public closing-date single-statement decision |
| vipach-exhibition-eletem-kepe-2-0-2027-planned | n/a | planned https://exhibition.vipach.at/eletem-kepe-2-0/ | planned 2027-04 | n/a | n/a | n/a | n/a | HU/EN/DE | planned | brief | all realisation facts |
| vipach-exhibition-famme-fatale-2-0-2027-planned | n/a | planned https://exhibition.vipach.at/famme-fatale-2-0/ | planned 2027-04 | related: Barabás Eszter, Bánhalmi Norbert | n/a | n/a | n/a | HU/EN/DE | planned | brief | all realisation facts |

## Open image issues (2025)
- Unattributed mirrored IDs: `eletemkepe-6a0485e910a1`, `eletemkepe-ac4f36f8a01d`, `asilikeit-3c51b19aa027`.
- Edit Gärtner exhibition assignment conflict in one Wix CMS record.
- `asilikeit11.jpg` placeholder repeated 23 times — must not become 23 artworks.
- Curatorial preview remains noindex: `/review/`.

## Hidden Wix gallery pointers
- `/eletemkepe-gallery`, `/asilikeit-gallery` — `visible: false` in site search; not public links.
