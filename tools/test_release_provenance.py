"""Synthetic negative checks; no workflow dispatch, external traffic or deploy."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from verify_release_provenance import verify_run, verify_imported, JOURNEYS


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.repo='880rzz/VIPACH';self.sha='a'*40
        self.workflow={'id':7,'path':'.github/workflows/pages-public-artifact.yml'}
        self.run={'id':123,'workflow_id':7,'repository':{'full_name':self.repo},
                  'head_repository':{'full_name':self.repo},'event':'push',
                  'head_branch':'main','head_sha':self.sha,'status':'completed',
                  'conclusion':'success','run_attempt':2}
        self.art={'id':321,'name':f'release-proof-{self.sha}-2','expired':False,
                  'size_in_bytes':123,'workflow_run':{'id':123,'head_sha':self.sha}}
        self.receipt=json.dumps({'gitHead':self.sha,'ok':True,'selectivePublish':True,
                                 'artifactContentSha256':'b'*64,'fileCount':175,'publishedImageCount':25,
                                 'missingRequiredAssetCount':0,'unverifiedRequiredAssetCount':0}).encode()
        self.evidence={'proofSchemaVersion':1,'overall':'PASS','approvedSha':self.sha,
                       'workflowRunId':'123','workflowRunAttempt':'2',
                       'journeysVerified':sorted(JOURNEYS),'publishedImageCount':25,
                       'artifactReceiptSha256':hashlib.sha256(self.receipt).hexdigest()}

    def run_verify(self,run=None,workflow=None,artifacts=None):
        return verify_run(run or self.run,workflow or self.workflow,
                          [self.art] if artifacts is None else artifacts,self.repo,self.sha,'123')

    def test_exact_run(self):
        self.assertEqual(self.run_verify(),{'name':self.art['name'],'attempt':'2','artifact_id':'321'})

    def test_wrong_run_metadata(self):
        for changes in (
            {'id':124},{'workflow_id':8},{'head_sha':'c'*40},{'head_branch':'feature'},
            {'event':'pull_request'},{'event':'workflow_dispatch'},{'status':'in_progress'},
            {'conclusion':'failure'},{'run_attempt':0},{'run_attempt':1},
            {'repository':{'full_name':'another/repo'}},{'head_repository':{'full_name':'fork/VIPACH'}},
        ):
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                self.run_verify(run=dict(self.run,**changes))
        with self.assertRaises(ValueError):self.run_verify(workflow=dict(self.workflow,path='.github/workflows/other.yml'))

    def test_artifact_mismatch(self):
        for artifacts in ([],[self.art,self.art],[dict(self.art,expired=True)],[dict(self.art,size_in_bytes=0)],
                          [dict(self.art,name='wrong')],[dict(self.art,workflow_run={'id':124,'head_sha':self.sha})],
                          [dict(self.art,workflow_run={'id':123,'head_sha':'c'*40})]):
            with self.subTest(artifacts=artifacts),self.assertRaises(ValueError):self.run_verify(artifacts=artifacts)

    def verify_files(self,evidence=None,imported_receipt=None,rebuilt_receipt=None):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);d=root/'proof';d.mkdir()
            (d/'e2e-cutover-evidence.json').write_text(json.dumps(self.evidence if evidence is None else evidence))
            (d/'publish-receipt.json').write_bytes(self.receipt if imported_receipt is None else imported_receipt)
            rebuilt=root/'receipt.json';rebuilt.write_bytes(self.receipt if rebuilt_receipt is None else rebuilt_receipt)
            verify_imported(d,rebuilt,self.sha,'123','2')

    def test_exact_imported_proof(self):
        self.verify_files()

    def test_reject_proof_mismatch(self):
        for changes in ({'workflowRunId':'124'},{'workflowRunAttempt':'1'},{'approvedSha':'c'*40},
                        {'journeysVerified':['home-render-hu-en-de']},{'overall':'FAIL'},
                        {'artifactReceiptSha256':'c'*64},{'publishedImageCount':26}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):self.verify_files(evidence=dict(self.evidence,**changes))
        with self.assertRaises(ValueError):self.verify_files(imported_receipt=self.receipt+b' ')
        with self.assertRaises(ValueError):self.verify_files(rebuilt_receipt=self.receipt+b' ')


if __name__=='__main__':unittest.main()
