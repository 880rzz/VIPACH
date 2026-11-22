# Wix image sync / mirror transition

**Freeze date:** 2026-11-22 (Europe/Vienna)

## Decision
Automatic ingestion from live Wix / www.vipach.at into this repository is **frozen**.

| Workflow | Old behaviour | New behaviour |
|---|---|---|
| `sync-images.yml` | Weekly cron + dispatch pulled live site images and auto-committed to the checked-out branch | **Cron removed.** Dispatch requires `FREEZE-ACK` and opens a dedicated emergency branch + PR against `main` (no direct main write). |
| `mirror-wix-images.yml` | Push-to-main could re-crawl Wix and auto-commit mirrors | **Push trigger removed.** Dispatch requires `FREEZE-ACK` and opens a dedicated emergency branch + PR against `main`. |

## Main-branch freeze is separate from this remediation PR
FREEZE-ACK on a feature branch does **not** stop `main` schedules. A dedicated PR targeting `main` (`cursor/wix-sync-freeze-main-419a`) removes the weekly cron / push triggers on the default branch. Until that PR merges, treat main as still auto-sync capable.

## Authoritative image store after freeze
- Local first-party mirrors under `images/wix-mirror/` (plus brand assets under `images/`).
- Rights-gated exhibition candidates remain tracked in `private-build/staging/exhibition-works-2025.json`.
- Public Pages may only publish via `tools/build_public_artifact.py` fail-closed allowlist (positive site-asset rights only; no blanket `images/wix-mirror/` publish; excludes `private-build/` and internal manifests).

## After www domain cutover
Do **not** re-enable Wix sync. The GitHub-hosted first-party tree is the source. Emergency FREEZE-ACK runs are recovery-only, land as reviewable PRs, and must be followed by rights re-checks before any Pages publish.
