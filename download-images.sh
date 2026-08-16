#!/usr/bin/env bash
# Thin wrapper kept for convenience / muscle memory.
# The actual logic now lives in scripts/sync_vipach_images.py, which
# re-crawls www.vipach.at live (instead of relying on hardcoded, easily
# stale Wix CDN URLs) and is also what runs automatically in CI — see
# .github/workflows/sync-images.yml.
#
# Usage: bash download-images.sh
set -e
cd "$(dirname "$0")"
python3 scripts/sync_vipach_images.py
