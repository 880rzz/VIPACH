#!/usr/bin/env python3
"""Shared schema + validation for machine E2E cutover evidence (V4.2)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

REQUIRED_JOURNEYS = (
    "home-hu",
    "home-en",
    "home-de",
    "nav-mobile",
    "nav-desktop",
    "exhibitions-index",
    "exhibition-detail-eletemkepe",
    "exhibition-detail-asilikeit",
    "contact",
    "privacy",
    "impressum",
    "ai-trust",
    "external-bmi-link-present",
    "no-private-build-leak",
    "no-unverified-exhibition-image",
    "og-brand-mark-ok",
    "keyboard-skip-link",
)

REQUIRED_TOP_FIELDS = (
    "schemaVersion",
    "overall",
    "gitHead",
    "approvedSha",
    "ciRunId",
    "ciWorkflow",
    "artifactReceiptSha256",
    "artifactFileCount",
    "publishedImageCount",
    "publishedImagePaths",
    "journeysVerified",
    "producedBy",
    "producedAt",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_e2e_evidence(
    data: dict[str, Any],
    *,
    expected_sha: str | None = None,
    expected_receipt_sha256: str | None = None,
    expected_published_image_count: int | None = None,
    require_ci_binding: bool = True,
) -> list[str]:
    """Return list of validation errors (empty => OK). JSON shape alone is never enough."""
    errors: list[str] = []
    for field in REQUIRED_TOP_FIELDS:
        if field not in data:
            errors.append(f"missing field: {field}")

    if data.get("schemaVersion") != "4.2":
        errors.append(f"schemaVersion must be '4.2', got {data.get('schemaVersion')!r}")

    if data.get("overall") not in {"PASS", "FAIL", "NOT_RUN"}:
        errors.append(f"invalid overall: {data.get('overall')!r}")

    if data.get("producedBy") != "tools/run_preview_e2e.py":
        errors.append("producedBy must be tools/run_preview_e2e.py (CI-generated only)")

    if require_ci_binding:
        if not data.get("ciRunId") or str(data.get("ciRunId")) in {"", "local", "unknown", "0"}:
            errors.append("ciRunId must be a real CI run id (not local/unknown)")
        if not data.get("ciWorkflow"):
            errors.append("ciWorkflow missing")

    git_head = data.get("gitHead")
    approved = data.get("approvedSha")
    if not git_head or not approved:
        errors.append("gitHead and approvedSha required")
    elif git_head != approved:
        errors.append("gitHead must equal approvedSha")
    if expected_sha and approved != expected_sha:
        errors.append(f"approvedSha {approved!r} != expected {expected_sha!r}")

    if not data.get("artifactReceiptSha256") or len(str(data.get("artifactReceiptSha256"))) != 64:
        errors.append("artifactReceiptSha256 must be 64-char hex")
    if expected_receipt_sha256 and data.get("artifactReceiptSha256") != expected_receipt_sha256:
        errors.append("artifactReceiptSha256 does not match rebuilt receipt hash")

    if expected_published_image_count is not None and data.get("publishedImageCount") != expected_published_image_count:
        errors.append("publishedImageCount mismatch vs rebuilt artifact")

    journeys = data.get("journeysVerified")
    if not isinstance(journeys, dict) or not journeys:
        errors.append("journeysVerified must be a non-empty object")
        return errors

    for name in REQUIRED_JOURNEYS:
        if name not in journeys:
            errors.append(f"missing required journey: {name}")
            continue
        entry = journeys[name]
        if not isinstance(entry, dict):
            errors.append(f"journey {name} must be object with status/detail")
            continue
        status = entry.get("status")
        if status not in {"PASS", "FAIL", "SKIP"}:
            errors.append(f"journey {name}: invalid status {status!r}")
        if not entry.get("detail"):
            errors.append(f"journey {name}: detail required")
        if status == "SKIP" and data.get("overall") == "PASS":
            errors.append(f"journey {name}: SKIP not allowed when overall PASS")

    # overall PASS requires every required journey PASS
    if data.get("overall") == "PASS":
        for name in REQUIRED_JOURNEYS:
            entry = journeys.get(name) or {}
            if entry.get("status") != "PASS":
                errors.append(f"overall PASS but journey {name} is {entry.get('status')!r}")

    # Reject empty/fake journey bags that only claim PASS
    if all(isinstance(v, dict) and v.get("status") == "PASS" and v.get("detail") in {"ok", "pass", "true", True} for v in journeys.values()):
        # too shallow — detail must be evidence-like (>= 12 chars) for PASS
        for name, entry in journeys.items():
            if entry.get("status") == "PASS" and len(str(entry.get("detail") or "")) < 12:
                errors.append(f"journey {name}: PASS detail too shallow / not verifiable")

    return errors


def load_and_validate(path: Path, **kwargs) -> tuple[dict[str, Any] | None, list[str]]:
    if not path.is_file():
        return None, [f"missing evidence file: {path}"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return None, [f"invalid JSON: {exc}"]
    if not isinstance(data, dict):
        return None, ["evidence root must be object"]
    return data, validate_e2e_evidence(data, **kwargs)
