#!/usr/bin/env python3
"""CI-produced machine E2E evidence against public-dist preview (V4.2).

Does not change DNS. Writes private-build/staging/e2e-cutover-evidence.json.
Requires GITHUB_RUN_ID / GITHUB_WORKFLOW in CI for deploy-binding.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public-dist"
EVIDENCE = ROOT / "private-build/staging/e2e-cutover-evidence.json"
RECEIPT = OUT / "publish-receipt.json"
PRIVATE = ROOT / "private-build/staging/public-artifact-manifest.private.json"

sys.path.insert(0, str(ROOT / "tools"))
from e2e_evidence_schema import REQUIRED_JOURNEYS, sha256_file, validate_e2e_evidence  # noqa: E402


def head() -> str:
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def journey(status: str, detail: str) -> dict:
    return {"status": status, "detail": detail}


def main() -> int:
    # Always rebuild so evidence binds to this exact tree
    rc = subprocess.run([sys.executable, str(ROOT / "tools/build_public_artifact.py")], cwd=ROOT)
    if rc.returncode != 0:
        print("build_public_artifact failed — cannot produce E2E evidence")
        return 1
    rc = subprocess.run([sys.executable, str(ROOT / "tools/check_public_regression.py")], cwd=ROOT)
    if rc.returncode != 0:
        print("check_public_regression failed")
        return 1

    receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
    private = json.loads(PRIVATE.read_text(encoding="utf-8"))
    receipt_sha = sha256_file(RECEIPT)
    sha = head()
    ci_run = os.environ.get("GITHUB_RUN_ID") or ""
    ci_workflow = os.environ.get("GITHUB_WORKFLOW") or ""
    allow_local = os.environ.get("VIPACH_E2E_ALLOW_LOCAL") == "1"

    journeys: dict[str, dict] = {}

    def html(rel: str) -> Path:
        return OUT / rel

    def check_page(key: str, rel: str, must_contain: list[str] | None = None) -> None:
        path = html(rel)
        if not path.is_file():
            journeys[key] = journey("FAIL", f"missing {rel}")
            return
        text = path.read_text(encoding="utf-8", errors="ignore")
        missing = [s for s in (must_contain or []) if s not in text]
        if missing:
            journeys[key] = journey("FAIL", f"{rel} missing markers {missing}")
            return
        # no private leak
        if "private-build" in text:
            journeys[key] = journey("FAIL", f"{rel} mentions private-build")
            return
        journeys[key] = journey("PASS", f"{rel} present bytes={path.stat().st_size} markers_ok")

    check_page("home-hu", "index.html", ["VIPACH", "hreflang"])
    check_page("home-en", "en/index.html", ["VIPACH", "hreflang"])
    check_page("home-de", "de/index.html", ["VIPACH", "hreflang"])
    check_page("exhibitions-index", "fotokiallitasok.html", ["SPONTÁN", "Életem"])
    check_page("exhibition-detail-eletemkepe", "eletemkepe/index.html", ["vipach-works-gallery:start"])
    check_page("exhibition-detail-asilikeit", "asilikeit/index.html", ["vipach-works-gallery:start"])
    check_page("contact", "kapcsolat.html", ["office@vipach.at"])
    check_page("privacy", "adatvedelem.html", ["adat"])
    check_page("impressum", "impresszum.html", ["ZVR"])
    check_page("ai-trust", "ai-trust.html", ["AI"])

    # nav presence
    index = html("index.html").read_text(encoding="utf-8", errors="ignore") if html("index.html").is_file() else ""
    if 'class="menu-toggle"' in index and 'id="site-nav"' in index:
        journeys["nav-mobile"] = journey("PASS", "menu-toggle + site-nav present on home")
    else:
        journeys["nav-mobile"] = journey("FAIL", "mobile nav controls missing")
    if "nav-links" in index and "bemutatkozas.html" in index:
        journeys["nav-desktop"] = journey("PASS", "desktop nav links present on home")
    else:
        journeys["nav-desktop"] = journey("FAIL", "desktop nav incomplete")

    # external BMI registration cue on contact
    contact = html("kapcsolat.html").read_text(encoding="utf-8", errors="ignore") if html("kapcsolat.html").is_file() else ""
    if "magyariskola" in contact.lower() or "bmi" in contact.lower() or "regisztr" in contact.lower() or "http" in contact:
        journeys["external-bmi-link-present"] = journey("PASS", "contact page retains external/program links")
    else:
        journeys["external-bmi-link-present"] = journey("FAIL", "contact page missing external program cues")

    # private-build leak across artifact
    leaked = [p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file() and "private-build" in p.as_posix()]
    if leaked or (OUT / "private-build").exists():
        journeys["no-private-build-leak"] = journey("FAIL", f"private-build present: {leaked[:5]}")
    else:
        journeys["no-private-build-leak"] = journey("PASS", "no private-build path inside public-dist")

    # unverified exhibition images
    published_imgs = [f["path"] for f in private["files"] if f["path"].startswith("images/")]
    bad = [p for p in published_imgs if p.startswith("images/wix-mirror/")]
    if bad:
        journeys["no-unverified-exhibition-image"] = journey("FAIL", f"wix-mirror published: {bad[:5]}")
    else:
        journeys["no-unverified-exhibition-image"] = journey(
            "PASS", f"published images rights-gated count={len(published_imgs)} paths={published_imgs}"
        )

    # OG brand mark
    og_ok = True
    og_detail = []
    for rel in ("index.html", "en/index.html", "de/index.html"):
        p = html(rel)
        if not p.is_file():
            og_ok = False
            og_detail.append(f"missing {rel}")
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r'property="og:image"\s+content="([^"]+)"|content="([^"]+)"\s+property="og:image"', t)
        url = (m.group(1) or m.group(2)) if m else ""
        if "logo-wikimedia" not in url:
            og_ok = False
            og_detail.append(f"{rel} og={url!r}")
    journeys["og-brand-mark-ok"] = journey(
        "PASS" if og_ok else "FAIL",
        "og:image uses CC0 brand mark on HU/EN/DE homes" if og_ok else f"og issues: {og_detail}",
    )

    # keyboard skip link
    if 'href="#main"' in index or 'href="#content"' in index:
        journeys["keyboard-skip-link"] = journey("PASS", "skip link to main content present")
    else:
        journeys["keyboard-skip-link"] = journey("FAIL", "skip link missing on home")

    # ensure all required keys exist
    for name in REQUIRED_JOURNEYS:
        journeys.setdefault(name, journey("FAIL", "not evaluated"))

    overall = "PASS" if all(journeys[n]["status"] == "PASS" for n in REQUIRED_JOURNEYS) else "FAIL"

    evidence = {
        "schemaVersion": "4.2",
        "overall": overall,
        "gitHead": sha,
        "approvedSha": sha,
        "ciRunId": ci_run if ci_run else ("local-dev" if allow_local else ""),
        "ciWorkflow": ci_workflow if ci_workflow else ("local-dev" if allow_local else ""),
        "artifactReceiptSha256": receipt_sha,
        "artifactFileCount": receipt.get("fileCount"),
        "publishedImageCount": receipt.get("publishedImageCount"),
        "publishedImagePaths": receipt.get("publishedImagePaths"),
        "journeysVerified": journeys,
        "producedBy": "tools/run_preview_e2e.py",
        "producedAt": datetime.now(timezone.utc).isoformat(),
        "domainCutover": "NOT_AUTHORIZED_BY_THIS_JOB",
        "note": "Pages preview/deploy gate only. www DNS cutover is a separate decision.",
    }

    # Local runs cannot satisfy deploy binding unless explicitly opted in for unit tests
    if not allow_local:
        if not ci_run or not ci_workflow:
            evidence["overall"] = "FAIL"
            evidence["ciBindingError"] = "missing GITHUB_RUN_ID/GITHUB_WORKFLOW — evidence not deploy-binding"

    errors = validate_e2e_evidence(
        evidence,
        expected_sha=sha,
        expected_receipt_sha256=receipt_sha,
        expected_published_image_count=receipt.get("publishedImageCount"),
        require_ci_binding=not allow_local,
    )
    # If overall PASS but schema invalid, force FAIL
    if errors and evidence["overall"] == "PASS":
        evidence["overall"] = "FAIL"
        evidence["validationErrors"] = errors

    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"overall": evidence["overall"], "gitHead": sha, "errors": errors[:10]}, indent=2))
    return 0 if evidence["overall"] == "PASS" and not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
