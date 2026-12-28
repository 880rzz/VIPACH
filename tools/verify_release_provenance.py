"""Bind a successful same-repository/main-push proof artifact to an approved SHA."""
from __future__ import annotations
import json
import os
import re
import sys
import urllib.request
from pathlib import Path
from check_pages_release_evidence import verify as verify_receipt

JOURNEYS = {
    'home-render-hu-en-de', 'exhibition-index-and-detail-destinations',
    'contact-and-current-joining-destinations', 'legal-pages',
    'canonical-hreflang-parity', 'mobile-navigation',
    'private-build-and-withheld-assets-absent',
}
HEX40 = re.compile(r'[a-f0-9]{40}')


def verify_run(run, workflow, artifacts, repo, approved_sha, run_id):
    if not HEX40.fullmatch(approved_sha) or str(run_id) != str(run.get('id')):
        raise ValueError('invalid SHA or mismatched run ID')
    if workflow.get('path') != '.github/workflows/pages-public-artifact.yml':
        raise ValueError('wrong workflow path')
    if run.get('workflow_id') != workflow.get('id'):
        raise ValueError('wrong workflow ID')
    if (run.get('repository',{}).get('full_name') != repo or
        run.get('head_repository',{}).get('full_name') != repo):
        raise ValueError('wrong repository or fork')
    if (run.get('event') != 'push' or run.get('head_branch') != 'main' or
        run.get('head_sha') != approved_sha or run.get('status') != 'completed' or
        run.get('conclusion') != 'success'):
        raise ValueError('proof must be a successful exact-main-SHA push run')
    attempt = run.get('run_attempt')
    if type(attempt) is not int or attempt<1:
        raise ValueError('invalid run attempt')
    name = f'release-proof-{approved_sha}-{attempt}'
    found = [a for a in artifacts if a.get('name') == name]
    if len(found)!=1 or found[0].get('expired') is not False or found[0].get('size_in_bytes',0)<=0:
        raise ValueError('missing, duplicate, empty or expired proof artifact')
    art=found[0]
    if type(art.get('id')) is not int:
        raise ValueError('invalid artifact ID')
    info=art.get('workflow_run')
    if info and (str(info.get('id'))!=str(run_id) or info.get('head_sha')!=approved_sha):
        raise ValueError('artifact provenance mismatch')
    return {'name': name, 'attempt': str(attempt), 'artifact_id': str(art['id'])}


def verify_imported(proof_dir: Path, rebuilt_receipt: Path, approved_sha, run_id, attempt):
    expected={'e2e-cutover-evidence.json','publish-receipt.json'}
    if {p.name for p in proof_dir.iterdir()}!=expected or any(p.is_symlink() or not p.is_file() for p in proof_dir.iterdir()):
        raise ValueError('unexpected proof artifact contents')
    evidence=json.loads((proof_dir/'e2e-cutover-evidence.json').read_text(encoding='utf-8'))
    if (evidence.get('proofSchemaVersion')!=1 or
        str(evidence.get('workflowRunId'))!=str(run_id) or
        str(evidence.get('workflowRunAttempt'))!=str(attempt)):
        raise ValueError('proof origin/attempt mismatch')
    if set(evidence.get('journeysVerified',[]))!=JOURNEYS:
        raise ValueError('full required browser/rights journeys not proven')
    imported_receipt=(proof_dir/'publish-receipt.json').read_bytes()
    receipt=rebuilt_receipt.read_bytes()
    if imported_receipt!=receipt:raise ValueError('rebuilt receipt bytes differ from tested artifact')
    # Existing unmodified V4.1 validator remains authoritative for exact receipt/SHA/rights.
    verify_receipt(evidence,receipt,approved_sha)


def api(path):
    repo=os.environ['GITHUB_REPOSITORY']
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo):
        raise ValueError('invalid repository')
    req=urllib.request.Request(
        f'https://api.github.com/repos/{repo}/{path}',
        headers={'Authorization': 'Bearer '+os.environ['GITHUB_TOKEN'],
                 'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'},
    )
    with urllib.request.urlopen(req,timeout=20) as res:return json.load(res)


def main():
    if len(sys.argv)<2:raise ValueError('missing mode')
    mode=sys.argv[1]
    if mode=='run':
        sha,run_id=sys.argv[2:4]
        if not HEX40.fullmatch(sha) or not re.fullmatch(r'[1-9][0-9]*',run_id):
            raise ValueError('invalid dispatch inputs')
        repo=os.environ['GITHUB_REPOSITORY']
        run=api('actions/runs/'+run_id)
        workflow=api('actions/workflows/pages-public-artifact.yml')
        artifacts=api(f'actions/runs/{run_id}/artifacts?per_page=100')
        if artifacts.get('total_count',0)!=len(artifacts.get('artifacts',[])):
            raise ValueError('incomplete artifact list; refusing ambiguous proof')
        result=verify_run(run,workflow,artifacts['artifacts'],repo,sha,run_id)
        with open(os.environ['GITHUB_OUTPUT'],'a',encoding='utf-8') as out:
            for k,v in result.items():out.write(f'{k}={v}\n')
        print('Proof run metadata PASS:',run_id,result['artifact_id'])
    elif mode=='imported':
        sha,run_id,attempt=sys.argv[2:5]
        verify_imported(Path('private-build/staging/release-proof'),Path('public-dist/publish-receipt.json'),sha,run_id,attempt)
        print('Imported proof and exact rebuilt receipt PASS')
    else:raise ValueError('invalid mode')


if __name__=='__main__':
    try:main()
    except Exception as exc:
        # Do not expose auth token; urllib errors have no headers in their str().
        print('Refusing deployment:',exc,file=sys.stderr)
        sys.exit(1)
