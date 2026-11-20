# VIPACH 2025 exhibition archive — source reconciliation
**Date:** 2026-11-20 · **Status:** AUDITÁLT / JAVÍTOTT (staged) · **Release:** NOT APPROVED

## What was actually retrieved
Two independently originating sources were reconciled, not conflated:

| Source | Verified records | Interpretation |
|---|---:|---|
| Original Wix gallery page `/eletemkepe-gallery` | 20 unique gallery images | Public exhibition-gallery image selection, after excluding 14 shared Wix page/chrome images |
| Original Wix gallery page `/asilikeit-gallery` | 20 unique gallery images | Public exhibition-gallery image selection, after excluding 14 shared Wix page/chrome images |
| Wix CMS `EletemKepe` | 32 published items | Individual artist records for both projects, as identified by their source titles |
| Wix CMS `EletemKepeKozossegiKiallitas` | 2 published items | Extra overlapping artist/source records |
| Both CMS collections | 34 published items | Not the same concept as 34 separate exhibitors or 34 displayed works |
| All CMS image fields | 102 media references, 78 unique IDs | Includes artist portraits and a repeated default image |
| Wix Media Manager descriptors | 78/78 valid non-private original file URLs | Proves file availability, not third-party licensing |
| Published CMS text | 34 biographies and work-description source records | ~136k characters; basic email/URL removal applied before writing staging files |
| Gallery-to-CMS exact image ID matches | 37/40 | Direct, source-backed linkage to the original caption record |
| Gallery images without CMS match | 3/40 | Artist/work credit unresolved |
| Exhibition mismatch | 1 source pair | Edit Gärtner gallery photo on Életem képe maps to a Wix CMS item titled As I Like It Austria |
| Shared default placeholder | 23 occurrences | `asilikeit11.jpg` must NOT be treated as 23 independent artworks |

## Primary source files
- `data/exhibition-works-2025.json` — **40 local mirrored gallery-specific images**, display withheld; exact source evidence and 37 CMS source links
- `data/wix-2025-artworks-staging.json` — 34 Wix CMS records and verified 78 media URLs, non-rendered
- `data/2025-artwork-text-staging.json` — original published artist/work text, non-rendered editorial source
- `data/2025-artwork-candidates.json` — 44 roster-matched candidate Wix work-image references, **not** the final gallery and not a count of actual works shown
- `data/exhibitions.json` — canonical original historical exhibition summaries and **15 + 19** published artist profiles
- `review/index.html`, `en/review/index.html`, `de/review/index.html` — one controlled three-language, noindex curatorial review, based on 40 local gallery images
- `images/wix-mirror/manifest.json` — original media provenance

## Essential distinctions
The original public rosters are 15 artist profiles for *Életem képe* and 19 for *As I Like It Austria* (including Norbert Bánhalmi). The older press report's 18-person count is a separate source claim, not an instruction to remove any original artist entry.

The CMS source has 20 records titled *As I Like It Austria* and 12 titled *Életem képe*, plus 2 overlapping older collection items. It is **not** a reliable source for a definitive wall-hung exhibition total. Do not use source-record counts as visitor-facing artist or artwork totals.

The 40 gallery images (20 + 20) are stronger evidence of image appearance on the original gallery pages than the 44 cross-linked CMS candidates. For release, prioritize 40-image provenance and treat the extra CMS candidates as documentation until a curator verifies exact inclusion and sequence.

## Unresolved attribution
- `eletemkepe-6a0485e910a1` — no confirmed Wix CMS artist match
- `eletemkepe-ac4f36f8a01d` — no confirmed Wix CMS artist match
- `asilikeit-3c51b19aa027` — no confirmed Wix CMS artist match
- `eletemkepe` / Edit Gärtner — exact artwork media match exists, but Wix CMS title describes the other exhibition

## Publishing gate
1. Artist/work credit and image-title verification per individual image; reconcile the three unmatched images and the cross-exhibition discrepancy.
2. Verify existing exhibition/publication permissions for reusing each artist's image on the static site; preserve image copyright credit and record written evidence where required.
3. Validate curator-approved displayed works and order, including whether any 2025 source galleries contained documentation images rather than artworks.
4. Translate approved captions and alt text to HU/EN/DE-AT without inventing work titles or meanings.
5. Keep biographies, prices, contact data and unpublished terms out of automatically rendered public pages without a dedicated editorial/legal decision.
6. Use **local optimized mirrored assets**, not hotlinked Wix images, in the production galleries. The legacy CMS media URLs remain provenance only.
7. Maintain noindex on work review routes until curatorial and rights approval; validate responsive and keyboard-accessible lightbox behavior if activated.

**Current release claim:** source inventory and local preview exist, but public production gallery migration is NOT complete. No merge or deployment can be inferred from these source files.
