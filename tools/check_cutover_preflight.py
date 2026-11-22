#!/usr/bin/env python3
"""Strict cutover preflight (V4.2). Never changes DNS. Regenerates from current HEAD.

Emits two separate gates:
- pagesDeployReady: selective public artifact + machine E2E binding quality (still needs human env approval)
- domainCutover: full DNS/redirect/CNAME/HTTPS/mail/E2E evidence set (defaults NO-GO)
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs/PREFLIGHT_CHECK_RESULTS.json"

sys.path.insert(0, str(ROOT / "tools"))
from e2e_evidence_schema import load_and_validate, sha256_file  # noqa: E402


def head() -> str:
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def check(name: str, ok: bool, evidence: str, rows: list) -> None:
    rows.append({"check": name, "ok": bool(ok), "evidence": evidence})


def main() -> int:
    rows = []
    sha = head()

    # URL matrix: gaps AND planned-308 (unproven) fail redirect readiness
    matrix = ROOT / "docs/URL_REDIRECT_MAP.csv"
    gaps = []
    planned = []
    if not matrix.is_file():
        check("url-redirect-matrix", False, "missing URL_REDIRECT_MAP.csv", rows)
    else:
        with matrix.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                status = (row.get("status") or "").lower().strip()
                old = row.get("old_url") or str(row)
                if "gap" in status or status in {"", "todo", "unknown"}:
                    gaps.append(old)
                if status.startswith("planned") or status in {"planned-308", "planned-301"}:
                    planned.append(old)
        ok = matrix.stat().st_size > 40 and not gaps and not planned
        check(
            "url-redirect-matrix",
            ok,
            (
                "complete with proven redirects"
                if ok
                else f"unresolved gaps={len(gaps)} planned_unproven={len(planned)} e.g. gaps={gaps[:2]} planned={planned[:2]}"
            ),
            rows,
        )

    # DNS: require real export artifact, not just a plan doc
    export = ROOT / "private-build/staging/dns-zone-export.txt"
    export_ok = (
        export.is_file()
        and export.stat().st_size > 200
        and "IN" in export.read_text(encoding="utf-8", errors="ignore")
    )
    check(
        "dns-zone-export",
        export_ok,
        str(export) if export_ok else "missing/invalid private-build/staging/dns-zone-export.txt (plan docs are not enough)",
        rows,
    )

    rollback = ROOT / "docs/DNS_ROLLBACK_PLAN.md"
    check("dns-rollback-plan", rollback.is_file() and rollback.stat().st_size > 200, str(rollback), rows)

    # CNAME / HTTPS / deployed SHA require runtime evidence files tied to HEAD
    cname_ev = ROOT / "private-build/staging/pages-cname-evidence.json"
    https_ev = ROOT / "private-build/staging/pages-https-evidence.json"
    deploy_ev = ROOT / "private-build/staging/pages-deployed-sha.json"
    for label, path, key in (
        ("pages-custom-domain-cname", cname_ev, "cname"),
        ("pages-https", https_ev, "httpsOk"),
        ("deployment-sha-proof", deploy_ev, "deployedSha"),
    ):
        ok = False
        evidence = f"missing {path.relative_to(ROOT)}"
        if path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                ok = bool(data.get(key)) and data.get("gitHead") == sha
                evidence = json.dumps(data, ensure_ascii=False)[:300]
            except Exception as exc:  # noqa: BLE001
                evidence = f"invalid evidence JSON: {exc}"
        check(label, ok, evidence, rows)

    # Mail records preservation note must exist in DNS export or dedicated evidence
    mail_ev = ROOT / "private-build/staging/dns-mail-records-evidence.json"
    mail_ok = False
    mail_evidence = f"missing {mail_ev.relative_to(ROOT)}"
    if mail_ev.is_file():
        try:
            data = json.loads(mail_ev.read_text(encoding="utf-8"))
            mail_ok = all(data.get(k) for k in ("mx", "spf", "gitHead")) and data.get("gitHead") == sha
            mail_evidence = json.dumps(data, ensure_ascii=False)[:300]
        except Exception as exc:  # noqa: BLE001
            mail_evidence = f"invalid: {exc}"
    check("dns-mail-records-preserved", mail_ok, mail_evidence, rows)

    # Public artifact + rights
    rc = subprocess.run([sys.executable, str(ROOT / "tools/check_public_regression.py")], cwd=ROOT)
    receipt = ROOT / "public-dist/publish-receipt.json"
    private = ROOT / "private-build/staging/public-artifact-manifest.private.json"
    art_ok = rc.returncode == 0 and receipt.is_file() and private.is_file()
    evidence = "regression failed"
    receipt_sha = None
    if art_ok:
        rec = json.loads(receipt.read_text(encoding="utf-8"))
        priv = json.loads(private.read_text(encoding="utf-8"))
        published_images = [f["path"] for f in priv["files"] if f["path"].startswith("images/")]
        receipt_sha = sha256_file(receipt)
        leaked = any(f["path"].startswith("private-build/") for f in priv["files"])
        art_ok = (
            rec.get("missingRequiredAssetCount") == 0
            and rec.get("unverifiedRequiredAssetCount") == 0
            and not leaked
            and not (ROOT / "public-dist/private-build").exists()
        )
        evidence = f"files={rec.get('fileCount')} publishedImages={published_images} receiptSha256={receipt_sha}"
    check("public-artifact-and-image-rights", art_ok, evidence, rows)

    # E2E: strict schema; JSON shape alone insufficient
    e2e_path = ROOT / "private-build/staging/e2e-cutover-evidence.json"
    data, errors = load_and_validate(
        e2e_path,
        expected_sha=sha if e2e_path.is_file() else None,
        expected_receipt_sha256=receipt_sha,
        require_ci_binding=True,
    )
    e2e_ok = bool(data) and data.get("overall") == "PASS" and not errors
    if e2e_ok:
        e2e_evidence = (
            f"PASS bound ciRunId={data.get('ciRunId')} receipt={data.get('artifactReceiptSha256', '')[:16]}…"
        )
    elif data:
        failed = [
            k
            for k, v in (data.get("journeysVerified") or {}).items()
            if isinstance(v, dict) and v.get("status") != "PASS"
        ]
        e2e_evidence = (
            f"overall={data.get('overall')} failedJourneys={failed[:8]} schemaErrors={errors[:6]}"
        )
    else:
        e2e_evidence = f"errors={errors[:6]}"
    check("e2e-results", e2e_ok, e2e_evidence, rows)

    # Exhibition subdomain policy
    check(
        "exhibition-subdomain-untouched",
        True,
        "Policy: exhibition.vipach.at remains Exhibition repo Pages; VIPACH www cutover must not alter it",
        rows,
    )

    pages_doc = ROOT / "docs/PAGES_PUBLISHING_SOURCE.md"
    pages_doc_ok = pages_doc.is_file()
    manual_blocker = False
    if pages_doc_ok:
        text = pages_doc.read_text(encoding="utf-8")
        manual_blocker = "403" in text or "manual" in text.lower()
    check("pages-publishing-source-doc", pages_doc_ok, str(pages_doc), rows)
    check(
        "pages-publishing-source-api-confirmed",
        False if manual_blocker or not pages_doc_ok else False,
        "MANUAL BLOCKER: GET /repos/880rzz/VIPACH/pages returned 403 — human must confirm Settings→Pages source=GitHub Actions and required reviewers",
        rows,
    )

    pages_critical = [
        "public-artifact-and-image-rights",
        "pages-publishing-source-doc",
    ]
    domain_critical = [
        "url-redirect-matrix",
        "dns-zone-export",
        "dns-rollback-plan",
        "pages-custom-domain-cname",
        "pages-https",
        "deployment-sha-proof",
        "dns-mail-records-preserved",
        "e2e-results",
        "public-artifact-and-image-rights",
        "pages-publishing-source-api-confirmed",
    ]
    pages_ready = all(next(r for r in rows if r["check"] == c)["ok"] for c in pages_critical)
    # pages deploy still needs human env approval + CI-bound E2E from workflow; preflight alone is not deploy auth
    domain_ok = all(next(r for r in rows if r["check"] == c)["ok"] for c in domain_critical)

    report = {
        "gitHead": sha,
        "pagesDeployReady": "CONDITIONAL" if pages_ready else "NO-GO",
        "domainCutover": "GO" if domain_ok else "NO-GO",
        "checks": rows,
        "note": (
            "pagesDeployReady≠automatic deploy authorization; workflow RELEASE-GATE-ACK + env protection required. "
            "domainCutover never implies DNS mutation by these tools. Plan/planned-308 docs alone never produce GO."
        ),
    }
    RESULTS.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["domainCutover"] == "GO" else 2


if __name__ == "__main__":
    raise SystemExit(main())
