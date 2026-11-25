#!/usr/bin/env python3
"""Verify reviewed Pages release evidence against the rebuilt artifact receipt."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def verify(evidence: dict, receipt_bytes: bytes, approved_sha: str) -> None:
    if not re.fullmatch(r"[a-f0-9]{40}", approved_sha):
        raise ValueError("invalid approved commit SHA")
    if not isinstance(evidence, dict) or evidence.get("overall") != "PASS":
        raise ValueError("machine E2E evidence is not PASS")
    evidence_shas = [evidence[key] for key in ("gitHead", "approvedSha") if key in evidence]
    if not evidence_shas or any(value != approved_sha for value in evidence_shas):
        raise ValueError("E2E evidence commit does not match the approved commit")
    if not evidence.get("journeysVerified"):
        raise ValueError("no verified E2E journeys")
    receipt_hash = hashlib.sha256(receipt_bytes).hexdigest()
    if evidence.get("artifactReceiptSha256") != receipt_hash:
        raise ValueError("E2E evidence receipt SHA-256 does not match the rebuilt artifact")
    receipt = json.loads(receipt_bytes)
    if not isinstance(receipt, dict) or receipt.get("ok") is not True or receipt.get("selectivePublish") is not True:
        raise ValueError("not a successful selective artifact receipt")
    if receipt.get("gitHead") != approved_sha:
        raise ValueError("rebuilt selective artifact commit does not match the approved commit")
    artifact_hash = receipt.get("artifactContentSha256")
    if not isinstance(artifact_hash, str) or not re.fullmatch(r"[a-f0-9]{64}", artifact_hash):
        raise ValueError("missing or invalid content digest in the selective artifact receipt")
    for field in ("missingRequiredAssetCount", "unverifiedRequiredAssetCount"):
        if type(receipt.get(field)) is not int or receipt[field] != 0:
            raise ValueError("public artifact rights/closure failed")
    published_count = receipt.get("publishedImageCount")
    if type(published_count) is not int or published_count < 0:
        raise ValueError("invalid published image count")
    if "publishedImageCount" in evidence and (
        type(evidence["publishedImageCount"]) is not int or evidence["publishedImageCount"] != published_count
    ):
        raise ValueError("E2E evidence published image count mismatch")


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: check_pages_release_evidence.py APPROVED_SHA EVIDENCE_PATH", file=sys.stderr)
        return 2
    approved_sha, raw_path = sys.argv[1:]
    try:
        evidence_path = (ROOT / raw_path).resolve()
        staging = (ROOT / "private-build/staging").resolve()
        if not evidence_path.is_relative_to(staging) or evidence_path.suffix != ".json":
            raise ValueError("E2E evidence must be a JSON file under private staging")
        if not evidence_path.is_file():
            raise ValueError("machine E2E evidence file is missing")
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        receipt = (ROOT / "public-dist/publish-receipt.json").read_bytes()
        verify(evidence, receipt, approved_sha)
    except (OSError, ValueError) as exc:
        print(f"Refusing deploy: {exc}", file=sys.stderr)
        return 1
    print(f"Machine E2E SHA and receipt binding PASS for {approved_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
