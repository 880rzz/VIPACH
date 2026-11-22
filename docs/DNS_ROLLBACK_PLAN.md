# DNS rollback plan (www.vipach.at)

**Status:** PLAN ONLY — no DNS changes authorized by tooling.

## Preconditions before any cutover
1. Complete zone export saved at `private-build/staging/dns-zone-export.txt`
2. Mail records evidence (`MX`/`SPF`/`DKIM`/`DMARC`) captured in `private-build/staging/dns-mail-records-evidence.json`
3. GitHub Pages custom domain + HTTPS evidence for the approved SHA
4. Redirect matrix with proven 301/308 (not `planned-*`)
5. Machine E2E PASS bound to CI run + artifact hash
6. Human confirmation of Pages source = GitHub Actions

## Rollback
If www cutover misbehaves:
1. Restore previous Wix DNS targets from the zone export (A/CNAME for www/apex as recorded)
2. Keep GitHub Pages deployment intact but unused by DNS
3. Re-verify mail records unchanged
4. Leave `exhibition.vipach.at` untouched

## Non-actions
- This document is not a GO
- Agents must not mutate DNS
