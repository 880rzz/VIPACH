# DNS zone export and rollback

**Status:** template — execute before any www cutover. Do not change DNS in this PR.

## Before cutover
1. Export the full `vipach.at` zone (apex, www, exhibition, mail, TXT, CAA, etc.).
2. Record current www target (Wix) and exhibition target (GitHub Pages).
3. Confirm MX / SPF / DKIM / DMARC records are copied verbatim into the rollback pack.
4. Store the export offline and in a private ops location (not in the public site artifact).

## Cutover order (future manual release)
1. Selective `public-dist` Pages deploy from approved SHA.
2. Verify HTTPS on the Pages hostname.
3. Point www (and decided apex strategy) to GitHub Pages.
4. Keep exhibition.vipach.at unchanged.
5. Watch mail + neighboring subdomains.

## Rollback
1. Restore www/apex records to the pre-cutover Wix targets from the zone export.
2. Leave Exhibition DNS untouched unless it was mistakenly edited.
3. Keep the GitHub Pages deployment intact for forensics; traffic returns to Wix.
