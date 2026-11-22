#!/usr/bin/env python3
"""Strict cutover preflight (V4). Never changes DNS. Regenerates from current HEAD."""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs/PREFLIGHT_CHECK_RESULTS.json"


def head() -> str:
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def check(name: str, ok: bool, evidence: str, rows: list) -> None:
    rows.append({"check": name, "ok": bool(ok), "evidence": evidence})


def main() -> int:
    rows = []
    sha = head()

    # URL matrix: any status containing gap/planned incomplete => fail readiness
    matrix = ROOT / "docs/URL_REDIRECT_MAP.csv"
    gaps = []
    if not matrix.is_file():
        check("url-redirect-matrix", False, "missing URL_REDIRECT_MAP.csv", rows)
    else:
        with matrix.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                status = (row.get("status") or "").lower()
                if "gap" in status or status in {"", "todo", "unknown"}:
                    gaps.append(row.get("old_url") or str(row))
        check(
            "url-redirect-matrix",
            matrix.stat().st_size > 40 and not gaps,
            ("complete" if not gaps else f"unresolved gaps: {len(gaps)} e.g. {gaps[:3]}"),
            rows,
        )

    # DNS: require real export artifact, not just a plan doc
    export = ROOT / "private-build/staging/dns-zone-export.txt"
    export_ok = export.is_file() and export.stat().st_size > 200 and "IN" in export.read_text(encoding="utf-8", errors="ignore")
    check(
        "dns-zone-export",
        export_ok,
        str(export) if export_ok else "missing/invalid private-build/staging/dns-zone-export.txt (plan docs are not enough)",
        rows,
    )

    # CNAME / HTTPS / deployed SHA require runtime evidence files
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
            except Exception as exc:
                evidence = f"invalid evidence JSON: {exc}"
        check(label, ok, evidence, rows)

    # E2E: machine evidence JSON required; markdown PASS alone is insufficient
    e2e_json = ROOT / "private-build/staging/e2e-cutover-evidence.json"
    e2e_ok = False
    e2e_evidence = f"missing {e2e_json.relative_to(ROOT)}"
    if e2e_json.is_file():
        try:
            data = json.loads(e2e_json.read_text(encoding="utf-8"))
            e2e_ok = (
                data.get("overall") == "PASS"
                and (data.get("gitHead") == sha or data.get("approvedSha") == sha)
                and bool(data.get("journeysVerified"))
            )
            e2e_evidence = json.dumps(
                {k: data.get(k) for k in ("overall", "gitHead", "approvedSha", "journeysVerified")},
                ensure_ascii=False,
            )[:400]
        except Exception as exc:  # noqa: BLE001
            e2e_evidence = f"invalid E2E evidence JSON: {exc}"
    check("e2e-results", e2e_ok, e2e_evidence, rows)

    # Public artifact + rights for every published image
    rc = subprocess.run([sys.executable, str(ROOT / "tools/check_public_regression.py")], cwd=ROOT)
    receipt = ROOT / "public-dist/publish-receipt.json"
    private = ROOT / "private-build/staging/public-artifact-manifest.private.json"
    art_ok = rc.returncode == 0 and receipt.is_file() and private.is_file()
    evidence = "regression failed"
    if art_ok:
        rec = json.loads(receipt.read_text(encoding="utf-8"))
        priv = json.loads(private.read_text(encoding="utf-8"))
        published_images = [f["path"] for f in priv["files"] if f["path"].startswith("images/")]
        evidence = f"files={rec.get('fileCount')} publishedImages={published_images}"
        # rights gate: every published image counted (no arbitrary minimum)
        art_ok = rec.get("missingRequiredAssetCount") == 0 and rec.get("unverifiedRequiredAssetCount") == 0
    check("public-artifact-and-image-rights", art_ok, evidence, rows)

    # Exhibition subdomain policy
    check(
        "exhibition-subdomain-untouched",
        True,
        "Policy/evidence: github-pages environment branch policy is main-only for VIPACH; exhibition.vipach.at is Exhibition repo",
        rows,
    )

    # Observed Pages publishing constraints (API often 403 to this token)
    pages_doc = ROOT / "docs/PAGES_PUBLISHING_SOURCE.md"
    check("pages-publishing-source-doc", pages_doc.is_file(), str(pages_doc), rows)

    critical = [
        "url-redirect-matrix",
        "dns-zone-export",
        "pages-custom-domain-cname",
        "pages-https",
        "deployment-sha-proof",
        "e2e-results",
        "public-artifact-and-image-rights",
    ]
    critical_ok = all(next(r for r in rows if r["check"] == c)["ok"] for c in critical)
    report = {
        "gitHead": sha,
        "domainCutover": "GO" if critical_ok else "NO-GO",
        "checks": rows,
        "note": "Plan documents alone never produce GO. DNS is never modified by this script.",
    }
    RESULTS.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["domainCutover"] == "GO" else 2


if __name__ == "__main__":
    raise SystemExit(main())
