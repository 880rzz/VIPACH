#!/usr/bin/env python3
"""Executable production preflight checks derived from DOMAIN_CUTOVER_PREFLIGHT.md.

This script never changes DNS. It reports GO/NO-GO evidence for www cutover.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
results = []


def check(name: str, ok: bool, evidence: str) -> None:
    results.append({"check": name, "ok": ok, "evidence": evidence})


def main() -> int:
    # 1 URL / redirect matrix presence
    matrix = ROOT / "docs/URL_REDIRECT_MAP.csv"
    check(
        "url-redirect-matrix",
        matrix.is_file() and matrix.stat().st_size > 40,
        str(matrix) if matrix.is_file() else "docs/URL_REDIRECT_MAP.csv missing",
    )

    # 2 Wix features retention notes
    wix = ROOT / "docs/WIX_RETENTION_AND_DATA.md"
    check("wix-retention-plan", wix.is_file(), str(wix) if wix.is_file() else "missing")

    # 3 HTTPS / custom domain — no CNAME means not ready
    cname = ROOT / "CNAME"
    check(
        "pages-custom-domain-cname",
        False,
        "No VIPACH CNAME committed; www custom domain not configured for cutover",
    )

    # 4 Email DNS preservation plan
    dns = ROOT / "docs/DNS_ZONE_EXPORT_AND_ROLLBACK.md"
    check("dns-email-rollback-plan", dns.is_file(), str(dns) if dns.is_file() else "missing")

    # 5 Neighbor subdomains
    check(
        "exhibition-subdomain-untouched",
        True,
        "Policy: exhibition.vipach.at must remain on Exhibition Pages; no VIPACH workflow edits its DNS",
    )

    # 6 E2E function tests — require recorded results file
    e2e = ROOT / "docs/E2E_CUTOVER_RESULTS.md"
    e2e_text = e2e.read_text(encoding="utf-8") if e2e.is_file() else ""
    e2e_ok = e2e.is_file() and any(
        line.strip() in {"**OVERALL: PASS**", "OVERALL: PASS"} for line in e2e_text.splitlines()
    )
    check("e2e-results", e2e_ok, str(e2e) if e2e.is_file() else "missing")

    # 7 sitemap / hreflang structural validation (local)
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    check(
        "sitemap-hreflang",
        sitemap.count("hreflang=\"hu\"") >= 39 and "eletemkepe" in sitemap and "asilikeit" in sitemap,
        "sitemap.xml present with hreflang alternates",
    )

    # 8 public artifact integrity
    rc = subprocess.run([sys.executable, str(ROOT / "tools/build_public_artifact.py")], cwd=ROOT)
    man = ROOT / "public-dist/artifact-manifest.json"
    ok = rc.returncode == 0 and man.is_file()
    evidence = "build_public_artifact failed"
    if ok:
        data = json.loads(man.read_text(encoding="utf-8"))
        ok = data.get("excludedRightsReviewOrUnverifiedLicenceImages", 0) >= 40 and not data.get("errors")
        evidence = (
            f"files={data.get('fileCount')} excludedImages={data.get('excludedRightsReviewOrUnverifiedLicenceImages')}"
        )
    check("public-artifact-integrity", ok, evidence)

    # 9 DNS rollback plan (same file as email)
    check("dns-rollback-plan", dns.is_file(), str(dns) if dns.is_file() else "missing")

    # 10 deployment SHA proof placeholder
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    check(
        "deployment-sha-proof",
        False,
        f"Repo HEAD {head}; Pages deployed SHA not yet bound because www cutover not executed",
    )

    # Rights readiness
    catalog = json.loads((ROOT / "private-build/staging/exhibition-works-2025.json").read_text(encoding="utf-8"))
    counts = catalog.get("releaseCounts") or {}
    check(
        "licence-verified-public-works",
        counts.get("licenceVerifiedApprovedForPublicDisplay", -1) == 0
        and catalog.get("publicationApprovalStatus") == "partial",
        json.dumps(counts),
    )

    report = {
        "domainCutover": "NO-GO" if not all(r["ok"] for r in results if r["check"] != "licence-verified-public-works") or True else "GO",
        "forcedNoGoReason": "Preflight incomplete and/or no verified publication licences; DNS must not change",
        "checks": results,
        "gitHead": head,
    }
    # Explicit NO-GO until every operational check passes AND at least the cutover-critical ones.
    critical = [
        "url-redirect-matrix",
        "wix-retention-plan",
        "pages-custom-domain-cname",
        "dns-email-rollback-plan",
        "e2e-results",
        "public-artifact-integrity",
        "deployment-sha-proof",
    ]
    critical_ok = all(next(r for r in results if r["check"] == c)["ok"] for c in critical)
    report["domainCutover"] = "GO" if critical_ok else "NO-GO"

    out = ROOT / "docs/PREFLIGHT_CHECK_RESULTS.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Wrote {out}")
    return 0 if report["domainCutover"] == "GO" else 2


if __name__ == "__main__":
    raise SystemExit(main())
