# GitHub Pages publishing source evidence

**Checked:** 2026-11-22 (Europe/Vienna)  
**Repo:** `880rzz/VIPACH`

## Observed controls
- Repository `has_pages: true` (GitHub API).
- Environment `github-pages` exists.
- Deployment branch policy for `github-pages`: **custom branch policies → `main` only** (API: `deployment-branch-policies` returns `main`).
- Therefore workflow deploys to the `github-pages` environment cannot target arbitrary feature branches without policy change.

## API limits in this agent token
- `GET /repos/880rzz/VIPACH/pages` returned **403** (Resource not accessible by integration).
- Exact UI “Source: Deploy from a branch / GitHub Actions / folder” could not be read via API.
- Operational rule enforced in-repo: **full source-tree publish is forbidden**; only `tools/build_public_artifact.py` → `public-dist/` may be uploaded as a Pages artifact.

## Required human confirmation before www cutover
1. In GitHub → Settings → Pages, set source to **GitHub Actions** (not “Deploy from a branch” root/`/docs`).
2. Confirm no parallel branch-root Pages source remains.
3. Keep `github-pages` environment restricted to `main` and add **required reviewers** if the org plan allows.
4. Cutover deploy must pass the release-gate workflow inputs (approved SHA + private manifest + E2E PASS).
