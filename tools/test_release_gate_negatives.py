#!/usr/bin/env python3
"""Negative tests for V4.2 release-gate fail-closed behaviour."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from e2e_evidence_schema import validate_e2e_evidence  # noqa: E402


def run(cmd, cwd=None, env=None) -> int:
    return subprocess.run(cmd, cwd=cwd or ROOT, env=env).returncode


def main() -> int:
    failures = []

    # 1) Missing catalogue must fail build
    cat = ROOT / "private-build/staging/exhibition-works-2025.json"
    backup = cat.read_bytes()
    try:
        cat.unlink()
        rc = run([sys.executable, "tools/build_public_artifact.py"])
        if rc == 0:
            failures.append("missing catalogue did not fail build")
    finally:
        cat.write_bytes(backup)

    # 2) Zero approved site assets must fail
    site = ROOT / "private-build/staging/site-asset-rights.json"
    site_backup = site.read_text(encoding="utf-8")
    try:
        data = json.loads(site_backup)
        for a in data["assets"]:
            a["publicationStatus"] = "license-verification-required"
            a["licenseVerificationStatus"] = "license-verification-required"
            a["permissionEvidence"] = None
            a["permittedUses"] = []
        site.write_text(json.dumps(data), encoding="utf-8")
        rc = run([sys.executable, "tools/build_public_artifact.py"])
        if rc == 0:
            failures.append("zero approved site assets did not fail build")
    finally:
        site.write_text(site_backup, encoding="utf-8")

    # 3) Preflight must remain NO-GO with gaps/planned redirects
    rc = run([sys.executable, "tools/check_cutover_preflight.py"])
    report = json.loads((ROOT / "docs/PREFLIGHT_CHECK_RESULTS.json").read_text(encoding="utf-8"))
    url_check = next(c for c in report["checks"] if c["check"] == "url-redirect-matrix")
    if url_check["ok"]:
        failures.append("preflight incorrectly PASSed URL matrix while gaps/planned remain")
    if report.get("domainCutover") != "NO-GO":
        failures.append("preflight domainCutover should be NO-GO")

    # 4) Markdown-only E2E PASS insufficient
    e2e_md = ROOT / "docs/E2E_CUTOVER_RESULTS.md"
    e2e_md_backup = e2e_md.read_text(encoding="utf-8") if e2e_md.is_file() else None
    evidence = ROOT / "private-build/staging/e2e-cutover-evidence.json"
    evidence_backup = evidence.read_bytes() if evidence.is_file() else None
    try:
        e2e_md.write_text("# E2E\n\n**OVERALL: PASS**\n\nunsigned\n", encoding="utf-8")
        if evidence.is_file():
            evidence.unlink()
        run([sys.executable, "tools/check_cutover_preflight.py"])
        report = json.loads((ROOT / "docs/PREFLIGHT_CHECK_RESULTS.json").read_text(encoding="utf-8"))
        e2e_check = next(c for c in report["checks"] if c["check"] == "e2e-results")
        if e2e_check["ok"]:
            failures.append("markdown-only E2E incorrectly passed")
    finally:
        if e2e_md_backup is None:
            if e2e_md.is_file():
                e2e_md.unlink()
        else:
            e2e_md.write_text(e2e_md_backup, encoding="utf-8")
        if evidence_backup is not None:
            evidence.write_bytes(evidence_backup)
        elif evidence.is_file():
            evidence.unlink()

    # 5) Fake JSON E2E (shape only) must fail schema validation
    fake = {
        "schemaVersion": "4.2",
        "overall": "PASS",
        "gitHead": "deadbeef",
        "approvedSha": "deadbeef",
        "ciRunId": "local",
        "ciWorkflow": "x",
        "artifactReceiptSha256": "0" * 64,
        "artifactFileCount": 1,
        "publishedImageCount": 0,
        "publishedImagePaths": [],
        "journeysVerified": {"home-hu": {"status": "PASS", "detail": "ok"}},
        "producedBy": "tools/run_preview_e2e.py",
        "producedAt": "2026-11-22T00:00:00Z",
    }
    errs = validate_e2e_evidence(fake, require_ci_binding=True)
    if not errs:
        failures.append("shallow fake E2E JSON incorrectly validated")

    # 6) Wrong SHA binding must fail
    fake2 = dict(fake)
    fake2["ciRunId"] = "123456789"
    fake2["journeysVerified"] = {
        k: {"status": "PASS", "detail": f"verified path presence for {k} in public-dist"}
        for k in __import__("e2e_evidence_schema", fromlist=["REQUIRED_JOURNEYS"]).REQUIRED_JOURNEYS
    }
    errs = validate_e2e_evidence(fake2, expected_sha="c" * 40, require_ci_binding=True)
    if not any("approvedSha" in e or "expected" in e for e in errs):
        failures.append("wrong SHA binding not rejected")

    # 7) Missing DNS export must fail
    dns = ROOT / "private-build/staging/dns-zone-export.txt"
    existed = dns.is_file()
    dns_backup = dns.read_bytes() if existed else None
    try:
        if existed:
            dns.unlink()
        run([sys.executable, "tools/check_cutover_preflight.py"])
        report = json.loads((ROOT / "docs/PREFLIGHT_CHECK_RESULTS.json").read_text(encoding="utf-8"))
        dns_check = next(c for c in report["checks"] if c["check"] == "dns-zone-export")
        if dns_check["ok"]:
            failures.append("missing DNS export incorrectly passed")
    finally:
        if dns_backup is not None:
            dns.write_bytes(dns_backup)

    # 8) Receipt hash mismatch must fail schema validation
    fake3 = dict(fake2)
    fake3["approvedSha"] = "c" * 40
    fake3["gitHead"] = "c" * 40
    errs = validate_e2e_evidence(
        fake3, expected_sha="c" * 40, expected_receipt_sha256="a" * 64, require_ci_binding=True
    )
    if not any("artifactReceiptSha256" in e or "receipt" in e for e in errs):
        failures.append("receipt hash mismatch not rejected")

    # 9) Dual-gate: pagesDeployReady must not imply domainCutover GO
    run([sys.executable, "tools/check_cutover_preflight.py"])
    report = json.loads((ROOT / "docs/PREFLIGHT_CHECK_RESULTS.json").read_text(encoding="utf-8"))
    if report.get("domainCutover") == "GO":
        failures.append("domainCutover unexpectedly GO without evidence complete")
    if "pagesDeployReady" not in report:
        failures.append("pagesDeployReady gate missing from preflight report")

    # 10) Redirect planned-308 must not PASS url matrix
    url_check = next(c for c in report["checks"] if c["check"] == "url-redirect-matrix")
    if url_check["ok"]:
        failures.append("url matrix PASS while planned/gap rows remain")

    # Restore clean artifact
    run([sys.executable, "tools/build_public_artifact.py"])

    if failures:
        print("NEGATIVE TESTS FAILED:")
        print("\n".join(failures))
        return 1
    print("NEGATIVE TESTS PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
