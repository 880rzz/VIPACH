# Wix image sync / mirror transition

**Freeze date:** 2026-11-22 (Europe/Vienna)

## Decision
Automatic ingestion from live Wix / www.vipach.at into this repository is **frozen**.

| Workflow | Old behaviour | New behaviour |
|---|---|---|
| `sync-images.yml` | Weekly cron + dispatch auto-committed to the checked-out branch (could be main) | **Cron removed.** `FREEZE-ACK` + `target_base=main` required. Commits land only on `cursor/emergency-image-sync-*-419a` and open a PR. **No `git push` to main.** |
| `mirror-wix-images.yml` | Push-to-main could re-crawl Wix and auto-commit | **Push trigger removed.** Same FREEZE-ACK + target_base gate. Mirror integrity + no-Wix-CDN checks run on the review branch **before** PR open. |

## Guards
1. `acknowledge_freeze` must equal `FREEZE-ACK`
2. `target_base` must equal `main`
3. Checkout starts from `main`, then immediately creates a side branch before any commit
4. Push uses `HEAD:refs/heads/$BRANCH` only; HEAD must not be `main`
5. Human review required; rights re-check before Pages publish

## Authoritative image store after freeze
- Local first-party mirrors under `images/wix-mirror/` (plus brand assets under `images/`).
- Public Pages may only publish via selective fail-closed artifact builder on the remediation branch.

## After www domain cutover
Do **not** re-enable Wix sync. Emergency FREEZE-ACK runs are recovery-only and land as reviewable PRs.
