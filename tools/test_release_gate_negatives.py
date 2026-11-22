#!/usr/bin/env python3
"""Negative tests for release-gate fail-closed behaviour."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd, cwd=None) -> int:
    return subprocess.run(cmd, cwd=cwd or ROOT).returncode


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

    # 2) Forbidden image publish attempt: temporarily approve nothing for logo and expect fail if HTML needs it
    # Simulate by removing site-asset-rights approved entries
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

    # 3) Incomplete redirect matrix: ensure preflight fails when gaps present (current file has gaps)
    rc = run([sys.executable, "tools/check_cutover_preflight.py"])
    report = json.loads((ROOT / "docs/PREFLIGHT_CHECK_RESULTS.json").read_text(encoding="utf-8"))
    url_check = next(c for c in report["checks"] if c["check"] == "url-redirect-matrix")
    if url_check["ok"]:
        failures.append("preflight incorrectly PASSed URL matrix while gaps remain")
    if report["domainCutover"] != "NO-GO":
        failures.append("preflight should be NO-GO with current incomplete evidence")

    # 4) Markdown-only E2E PASS must not pass (machine evidence required)
    e2e = ROOT / "docs/E2E_CUTOVER_RESULTS.md"
    e2e_backup = e2e.read_text(encoding="utf-8") if e2e.is_file() else None
    evidence = ROOT / "private-build/staging/e2e-cutover-evidence.json"
    evidence_backup = evidence.read_bytes() if evidence.is_file() else None
    try:
        e2e.write_text("# E2E\n\n**OVERALL: PASS**\n\nunsigned\n", encoding="utf-8")
        if evidence.is_file():
            evidence.unlink()
        run([sys.executable, "tools/check_cutover_preflight.py"])
        report = json.loads((ROOT / "docs/PREFLIGHT_CHECK_RESULTS.json").read_text(encoding="utf-8"))
        e2e_check = next(c for c in report["checks"] if c["check"] == "e2e-results")
        if e2e_check["ok"]:
            failures.append("markdown-only E2E PASS incorrectly passed without machine evidence JSON")
    finally:
        if e2e_backup is None:
            if e2e.is_file():
                e2e.unlink()
        else:
            e2e.write_text(e2e_backup, encoding="utf-8")
        if evidence_backup is not None:
            evidence.write_bytes(evidence_backup)
        elif evidence.is_file():
            evidence.unlink()

    # 5) Missing DNS export must fail dns check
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

    # Restore clean artifact after negatives
    run([sys.executable, "tools/build_public_artifact.py"])

    if failures:
        print("NEGATIVE TESTS FAILED:")
        print("\n".join(failures))
        return 1
    print("NEGATIVE TESTS PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
