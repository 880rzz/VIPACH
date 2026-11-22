# GitHub Pages publishing source evidence

**Checked:** 2026-11-22 (Europe/Vienna)  
**Repo:** `880rzz/VIPACH`

## Observed controls (API)
- Repository `has_pages: true`
- Environment `github-pages` exists
- Deployment branch policy: **custom branch policies → `main` only**
- Environment protection_rules currently expose **branch_policy** only (no required-reviewers rule visible to this token)

## API limits
- `GET /repos/880rzz/VIPACH/pages` returned **403** (Resource not accessible by integration)
- Exact UI “Source: Deploy from a branch / GitHub Actions / folder” could not be read via API

## Required human confirmation before www cutover
1. GitHub → Settings → Pages → Source = **GitHub Actions** (not branch root / `/docs`)
2. Confirm no parallel branch-root Pages publish path remains
3. Add **required reviewers** on `github-pages` if the org plan allows
4. Cutover deploy must pass V4.1 release-gate inputs: `RELEASE-GATE-ACK` + approved SHA + **machine** E2E evidence JSON + rebuilt fail-closed artifact
