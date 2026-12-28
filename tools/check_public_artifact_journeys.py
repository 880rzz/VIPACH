"""Generate machine proof only after real browser journeys of the exact artifact.

External navigation is intercepted; no mails, registrations or third-party
traffic are sent. External destinations are verified against the source map;
their live external availability is separate from this artifact proof.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import threading
from urllib.parse import urlparse
import urllib.request
from urllib.error import HTTPError

from playwright.sync_api import sync_playwright, expect, Error as PlaywrightError
from legacy_redirects import route_map, EXHIBITION_HOME
from verify_release_provenance import JOURNEYS
from check_pages_release_evidence import verify

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public-dist'
RECEIPT = OUT / 'publish-receipt.json'
PROOF = ROOT / 'private-build/staging/release-proof'
sha = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
run_id = os.environ.get('GITHUB_RUN_ID','')
attempt = os.environ.get('GITHUB_RUN_ATTEMPT','')
assert sha == os.environ.get('GITHUB_SHA') and run_id.isdigit() and attempt.isdigit(), 'exact CI identity required'

# The existing regression has already run; recompute file-by-file closure on
# the *actual* served artifact, not merely the source tree.
private = json.loads((ROOT/'private-build/staging/public-artifact-manifest.private.json').read_text())
manifest = {entry['path']: entry for entry in private['files']}
receipt_bytes = RECEIPT.read_bytes()
receipt = json.loads(receipt_bytes)
assert receipt['gitHead']==sha and receipt['ok'] is True
assert {p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file()} == set(manifest)|{'publish-receipt.json'}
for path,entry in manifest.items():
    p=OUT/path
    assert not p.is_symlink() and hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256'],path
assert not any(path.startswith(('private-build/','images/wix-mirror/','images/exhibition-covers/')) for path in manifest)
works = json.loads((ROOT/'private-build/staging/exhibition-works-2025.json').read_text())
denied = {w['image']['sha256'] for ex in works['exhibitions'] for w in ex['works'] if not (
    w.get('publicationStatus')=='approved-for-public-display' and w.get('publicReleaseApproved') is True and
    w.get('licenseVerificationStatus')=='verified')}
assert not denied & {e['sha256'] for e in manifest.values()},'withheld artwork content in public artifact'

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(OUT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
local_netloc=urlparse(base).netloc
verified=set()
try:
    # Private-path absence: check actual HTTP response without requesting any external URL.
    for path in ('private-build/staging/exhibition-works-2025.json','private-build/staging/site-asset-rights.json',
                 'private-build/staging/public-artifact-manifest.private.json','private-build/staging/release-proof/e2e-cutover-evidence.json'):
        try:
            urllib.request.urlopen(base+'/'+path,timeout=5).close()
            raise AssertionError('private route exposed')
        except HTTPError as exc:
            assert exc.code==404
    verified.add('private-build-and-withheld-assets-absent')

    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for width,height in ((1440,900),(390,844)):
            ctx=browser.new_context(viewport={'width':width,'height':height})
            # No real registration or third-party network. Allow only local artifact.
            external=[]
            def intercept(route):
                u=route.request.url
                if urlparse(u).netloc==local_netloc or u.startswith(('data:','blob:')):
                    route.continue_()
                else:
                    external.append(u)
                    if route.request.is_navigation_request():
                        route.fulfill(status=200,content_type='text/html',body='<html><title>Intercepted external destination</title><body>Navigation boundary checked, remote content not fetched.</body></html>')
                    else:route.abort()
            ctx.route('**/*',intercept)
            page=ctx.new_page()
            runtime_errors=[]
            page.on('pageerror',lambda error: runtime_errors.append(str(error)))
            for l,prefix,home in [('hu','','/hu/'),('en','en/','/en/'),('de','de/','/de/')]:
                response=page.goto(base+home,wait_until='domcontentloaded')
                assert response and response.status==200,(width,l)
                expect(page.locator('main')).to_be_visible()
                expect(page.locator('h1')).to_have_count(1)
                expect(page.locator('h1')).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2'), (width,l,'horizontal overflow')
                assert page.locator('link[rel=canonical]').get_attribute('href')=='https://vipach.at'+home
                alts={x.get_attribute('hreflang'):x.get_attribute('href') for x in page.locator('link[rel=alternate][hreflang]').all()}
                assert alts=={'hu':'https://vipach.at/hu/','en':'https://vipach.at/en/','de-AT':'https://vipach.at/de/','x-default':'https://vipach.at/en/'}
                if width==390:
                    toggle=page.locator('.menu-toggle')
                    expect(toggle).to_be_visible()
                    expect(toggle).to_have_attribute('aria-expanded','false')
                    toggle.click()
                    expect(toggle).to_have_attribute('aria-expanded','true')
                    expect(page.locator('.nav-links')).to_have_class(__import__('re').compile(r'\bopen\b'))
                    toggle.click()
                    expect(toggle).to_have_attribute('aria-expanded','false')
                # The current event flow is local contact inquiry, not old BMI sign-up.
                # Follow the normal internal CTA; never open mail client or WhatsApp.
                response=page.goto(base+'/'+prefix+'events.html',wait_until='domcontentloaded')
                assert response.status==200
                cta=page.locator('a.vip-event-signup')
                expect(cta).to_have_count(1)
                resign=cta.get_attribute('href')
                from urllib.parse import urljoin
                expect_url=base+'/'+prefix+'kapcsolat.html?topic=event#inquiry'
                assert urljoin(page.url,resign)==expect_url
                cta.click()
                page.wait_for_url(expect_url)
                expect(page.locator('#inquiry')).to_be_visible()
                expect(page.locator('a[href="mailto:vipach@ukkv.at"]').first).to_be_attached()
                expect(page.locator('a[href^="https://chat.whatsapp.com/"]').first).to_be_attached()
                # BMI heritage site is a link, not a compulsory registration endpoint.
                expect(page.locator('a[href^="https://www.magyariskola.at"]').first).to_be_attached()
                for path in ('impresszum.html','adatvedelem.html','ai-trust.html'):
                    resp=page.goto(base+'/'+prefix+path,wait_until='domcontentloaded')
                    assert resp.status==200,(l,path)
                    expect(page.locator('main')).to_be_visible()
                    expect(page.locator('h1')).to_be_visible()
                # Localized historical exhibition index and detail redirects have
                # real destination URLs. Intercept the external request; no remote
                # site actions or fabricated claims about its content.
                for path in (prefix+'fotokiallitasok.html',prefix+'eletemkepe/index.html',prefix+'asilikeit/index.html'):
                    target=route_map()[path]
                    assert target.startswith(EXHIBITION_HOME[l])
                    count=len(external)
                    try: page.goto(base+'/'+path,wait_until='domcontentloaded')
                    except PlaywrightError:
                        # A zero-second meta-refresh may interrupt the first goto.
                        # The exact destination must still be observed below.
                        pass
                    page.wait_for_url(target,timeout=10000)
                    assert target in external[count:],(width,l,path,target)
            assert not runtime_errors, (width,runtime_errors)
            ctx.close()
        browser.close()
    verified.update(JOURNEYS-{'private-build-and-withheld-assets-absent'})
    evidence={
        'proofSchemaVersion':1,'overall':'PASS','approvedSha':sha,
        'workflowRunId':run_id,'workflowRunAttempt':attempt,
        'journeysVerified':sorted(verified),
        'artifactReceiptSha256':hashlib.sha256(receipt_bytes).hexdigest(),
        'publishedImageCount':receipt['publishedImageCount'],
        'scope':'Exact locally served public artifact; external destinations intercepted, no actual contact or outside traffic.',
    }
    assert verified==JOURNEYS
    verify(evidence,receipt_bytes,sha)
    PROOF.mkdir(parents=True,exist_ok=True)
    (PROOF/'e2e-cutover-evidence.json').write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+'\n')
    shutil.copyfile(RECEIPT,PROOF/'publish-receipt.json')
    print('Actual browser/rights journeys PASS for',sha)
finally:
    server.shutdown()
    server.server_close()
