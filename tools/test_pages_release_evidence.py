"""Synthetic tests only; no deployment or external services."""
import hashlib
import json
import unittest

from check_pages_release_evidence import verify


class ReleaseEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.sha = "a" * 40
        self.receipt = {
            "selectivePublish": True, "ok": True, "publishedImageCount": 14,
            "gitHead": self.sha, "artifactContentSha256": "c" * 64,
            "missingRequiredAssetCount": 0, "unverifiedRequiredAssetCount": 0,
        }
        self.receipt_bytes = json.dumps(self.receipt).encode()
        self.evidence = {
            "approvedSha": self.sha, "overall": "PASS", "journeysVerified": ["public navigation"],
            "publishedImageCount": 14, "artifactReceiptSha256": hashlib.sha256(self.receipt_bytes).hexdigest(),
        }

    def test_valid(self):
        verify(self.evidence, self.receipt_bytes, self.sha)

    def test_invalid_evidence(self):
        for changes in (
            {"approvedSha": "b" * 40}, {"gitHead": "b" * 40}, {"overall": "FAIL"},
            {"journeysVerified": []}, {"publishedImageCount": 15}, {"artifactReceiptSha256": "b" * 64},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                verify(dict(self.evidence, **changes), self.receipt_bytes, self.sha)
        del self.evidence["artifactReceiptSha256"]
        with self.assertRaises(ValueError):
            verify(self.evidence, self.receipt_bytes, self.sha)

    def test_changed_receipt(self):
        with self.assertRaises(ValueError):
            verify(self.evidence, self.receipt_bytes + b" ", self.sha)

    def test_failed_receipt_even_if_hash_matches(self):
        for changes in (
            {"unverifiedRequiredAssetCount": 1}, {"artifactContentSha256": None}, {"gitHead": "b" * 40},
        ):
            failed = json.dumps(dict(self.receipt, **changes)).encode()
            self.evidence["artifactReceiptSha256"] = hashlib.sha256(failed).hexdigest()
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                verify(self.evidence, failed, self.sha)


if __name__ == "__main__":
    unittest.main()
