# Wix image sync / mirror transition

**Freeze date:** 2026-11-22 (Europe/Vienna)

## Decision
Automatic ingestion from live Wix / www.vipach.at into this repository is **frozen**.

| Workflow | Old behaviour | New behaviour |
|---|---|---|
| `sync-images.yml` | Weekly cron + dispatch pulled live site images and auto-committed | Cron removed; dispatch requires `FREEZE-ACK` |
| `mirror-wix-images.yml` | Push-to-main could re-crawl Wix and auto-commit mirrors | Push trigger removed; dispatch requires `FREEZE-ACK` |

## Authoritative image store after freeze
- Local first-party mirrors under `images/wix-mirror/` (plus brand assets under `images/`).
- Rights-gated exhibition candidates remain tracked in `private-build/staging/exhibition-works-2025.json`.
- Public Pages may only publish via `tools/build_public_artifact.py` allowlist (excludes unverified/withheld exhibition images and `private-build/`).

## After www domain cutover
Do **not** re-enable Wix sync. The GitHub-hosted first-party tree is the source. Emergency FREEZE-ACK runs are recovery-only and must be followed by rights re-checks.
