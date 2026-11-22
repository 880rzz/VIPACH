# VIPACH exhibition catalogue migration — factual audit (2026-11-20)

## Scope and identity
VIPACH is a Hungarian-founded, internationally open photography club operating in the institutional context of the Vienna Hungarian School and the Central Federation. Do not mix BANHALMI commercial services or corporate team-building with the cultural club.

## Existing data already in this repository
- `data/exhibitions.json` contains **Életem képe / The Image of My Life** and **As I Like It Austria** (2025), each with HU/EN/DE texts, dates, curatorial attribution, venue and artists.
- `tools/generate_exhibitions.py` generates three-language project detail and exhibition index pages.
- Életem képe: 15 artist records; 20 works claimed. 2025-12-07 to 2025-12-13.
- As I Like It Austria: **19 artist profiles are confirmed on the original VIPACH Wix exhibition page, with Norbert Bánhalmi listed last**, while the independently published Rólunk.at report refers to **18 exhibiting photographers**. Both counts have distinct source meanings: a published artist-profile roster versus a reported exhibition headcount. Preserve all 19 profiles; do not assert that all 19 had exhibited works without checking installation photographs and work records. Sources: https://www.vipach.at/asilikeit and https://rolunk.at/kultura/egyeves-a-bmi-fotoklub-hogyan-teremt-kozosseget-a-muveszet/ .
- Both projects: CITYgalleryVIENNA, Mahlerstraße 11, 1010 Wien; curator Dávid Balogh.
- Current records include artist-page URLs but **not** a complete rights-cleared work registry or individual image metadata.

## Required before claiming a full migrated archive
1. For each artist, establish a canonical artist ID (preserve original credit line and preferred display name).
2. For every exhibited photo, record `workId`, `artistId`, `exhibitionId`, `title[hu,en,de]`, `year`, `medium`, `image`, `width`, `height`, `alt[hu,en,de]`, `description[hu,en,de]`, `copyright`, `license`, `usagePermissionEvidence`, `sourceURL`, and `sourceVerifiedAt`.
3. Collect original images without cropping artwork, preserve color profile when possible, create responsive derivatives and license/copyright captions.
4. Reconcile work and artist counts with installation photographs, posters and artist submissions. Explicitly mark missing facts instead of inventing.
5. Validate that legacy Wix URLs are alive before linking. Retain non-working URLs solely in internal provenance, not front-end cards.
6. Use the editorial structure, trilingual language parity and accessibility design from the Exhibition repository; do not copy SPONTÁN's separate image rights or artists onto 2025 shows.
7. Audit static generator outputs, canonical, hreflang, x-default, sitemap, structured data, responsive images, GDPR and editorial authorship before release.

## Verified independent reference material
- ORF: https://volksgruppen.orf.at/magyarok/stories/3332313/ — 2025 exhibition and ten-month photographic-history course.
- Rólunk.at: https://rolunk.at/kultura/egyeves-a-bmi-fotoklub-hogyan-teremt-kozosseget-a-muveszet/ — artists, exhibition and Dávid Balogh's course.
- Rólunk.at: https://rolunk.at/aktualis/a-fiataloknak-ma-mar-bizonyitek-kell-egy-becsi-kreativ-kozosseg-uj-generaciot-epit/ — 2026 youth involvement.
- ORF retrospective: https://volksgruppen.orf.at/magyarok/stories/3336654/.

## Logo requirement
The Wikipedia entry displays `VIPACH-logo.jpg` in Wikimedia Commons. Compare its actual bytes, license and logo variant with the existing `images/logo.png` before replacing assets. Logo source provenance remains open; do not mark it completed.

## Release status
Only the editorial press pages are implemented in the associated draft PR. Full exhibition work/image ingestion, sitewide removal of commercial navigation and a verified brand asset update remain OPEN. Do not merge as a complete website migration.


## Additional source discovery (2026-11-20)
The connected VIPACH Wix site-search index confirms **two separate gallery-source page records**:
- `/eletemkepe-gallery` — described by the Wix search index as the complete photographic gallery for *Életem képe*.
- `/asilikeit-gallery` — described as the complete photographic gallery for *As I Like It Austria*.

Both gallery records are flagged `visible: false` in site search. External direct-URL access could not be independently verified; therefore DO NOT add these as user-facing links. Treat them as source inventory pointers for a subsequent CMS/media export, not evidence that individual photographs have migrated.

The artist profiles are Wix CMS dynamic item pages under `/artist`. The connected visitor API can enumerate live dynamic page titles and URLs, **but cannot read their image/content records**. A CMS export or administrator-level media collection/API access is required for a complete work-to-artist gallery transfer. Do not fabricate filenames, image IDs, permissions, descriptions, authorship or live availability.

The verified official logo record is Wikimedia Commons `File:VIPACH-logo.jpg`: author `VargaZsuzsi1`, uploaded 2 December 2025, CC0 1.0. The official original 2048×2048-pixel JPEG has now been imported from Commons, with the CC0 rights metadata and SHA-256 recorded in `data/logo-provenance.json`. An optimized, first-party 480×480 WebP (31,966 bytes) is used for the website header. The original is preserved as `images/logo-wikimedia.jpg`, the derivative as `images/logo-wikimedia.webp`. Legacy `images/logo.png` is retained for compatibility only.

## Current publication integrity note
As of 2026-11-20, the verified Wikimedia logo is integrated in the main navigation, press pages, exhibition indexes, and the six 2025 exhibition detail pages, across HU/EN/DE. Artist-level photo assets and public usage rights remain open. The current pull request remains draft until required CI and responsive live checks pass.
