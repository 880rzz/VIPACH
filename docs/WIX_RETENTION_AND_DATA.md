# Wix retention and data handling (pre-cutover)

**Status:** planning only — DNS unchanged.

## Keep on Wix until explicitly migrated
- Dynamic `/artist/*` profile pages not yet rebuilt as static VIPACH routes
- Blog / article surfaces (unless redirected to `blog.banhalmi.art` with a complete map)
- Wix Events registration deep links still referenced by partners/press
- Forms that post into Wix collections

## Migrate / replace on GitHub Pages
- Editorial HU/EN/DE marketing + legal pages already in VIPACH static tree
- Exhibition index + Életem képe / As I Like It detail pages (text/roster; artworks withheld until licence verification)

## Data classes
| Class | Location | Public? |
|---|---|---|
| CMS staging / rights catalogue | `private-build/staging/` | No |
| First-party image mirrors | `images/wix-mirror/` | Only via selective artifact allowlist; unverified exhibition works excluded |
| Public exhibition SoT metadata | Exhibition repo JSON | Yes (public-safe fields only) |
