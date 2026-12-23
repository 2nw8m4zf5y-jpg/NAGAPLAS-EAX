from __future__ import annotations
import json
import tempfile
import unittest
from pathlib import Path
from build_250_case_forensic_matrix import build_matrix, git_blob_sha, sha256, unique_index

class ForensicMatrixTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.fixtures = self.root / "fixtures"
        self.fixtures.mkdir()
        (self.root / "evidence").mkdir()
        self.commit = "a" * 40
        fixture_path = self.fixtures / "case.json"
        fixture_path.write_text('{"frozen":true}', encoding="utf-8")
        self.register = {"revision":"0.3.2","tests":[{
            "test_id":"CASE-001","requirement_id":"REQ-001","independent_oracle_required":True,
            "oracle_author":"Independent Auditor for independent verification; Engineering Assistant is specification author only.",
            "source_bindings":[],"expected_output":"expected","pass_oracle":"pass","fail_oracle":"fail",
            "blocked_condition":"blocked","assumptions":[]
        }]}
        self.manifest = {"revision":"4.32","bindings":[{
            "test_id":"CASE-001","adapter":{"module":"adapters.example","callable":"observe"},
            "oracle":None,"execution_class":"SUT_EXECUTED","execution_scope":None
        }]}
        self.register_path=self.root/"register.json"
        self.manifest_path=self.root/"manifest.json"
        self.register_path.write_text(json.dumps(self.register),encoding="utf-8")
        self.manifest_path.write_text(json.dumps(self.manifest),encoding="utf-8")
        self.fixture_sha=sha256(fixture_path.read_bytes())
        self.authority={"register_blob_sha":git_blob_sha(self.register_path.read_bytes()),
            "adapter_manifest_blob_sha":git_blob_sha(self.manifest_path.read_bytes()),
            "execution_context":{"commit_sha":self.commit},"fixture_count":1,
            "fixtures":[{"test_id":"CASE-001","fixture_path":"case.json",
                "fixture_file_sha256":self.fixture_sha,"execution_scope":None}]}
        self.authority_path=self.root/"authority.json"
        self.authority_path.write_text(json.dumps(self.authority),encoding="utf-8")
        self.authority_sha=sha256(self.authority_path.read_bytes())
        self.evidence={"test_id":"CASE-001","execution_class":"SUT_EXECUTED","execution_scope":None,
            "functional_execution":"EXECUTED","observation_type":"SUT_EXECUTION","case_decision":"PASS",
            "oracle_status":"NOT_REGISTERED","oracle_result":None,"run_id":"run-1",
            "fixture_path_used":"case.json","fixture_file_sha256":self.fixture_sha,
            "register_blob_sha":self.authority["register_blob_sha"],
            "adapter_manifest_blob_sha":self.authority["adapter_manifest_blob_sha"],
            "fixture_authority_manifest_sha256":self.authority_sha,
            "execution_context":{"commit_sha":self.commit},
            "observation":{"semantic_verdict":"NOT_ISSUED","scope":"STRUCTURAL_ONLY"}}
        self.evidence_path=self.root/"evidence"/"case.json"
        self.evidence_path.write_text(json.dumps(self.evidence),encoding="utf-8")
        self.report={"register_blob_sha":self.authority["register_blob_sha"],
            "adapter_manifest_blob_sha":self.authority["adapter_manifest_blob_sha"],
            "fixture_authority_manifest_sha256":self.authority_sha,"register_revision":"0.3.2","test_count":1,
            "execution_context":{"repository":"2nw8m4zf5y-jpg/NAGAPLAS-EAX","ref":"refs/heads/test",
                "commit_sha":self.commit,"host_run_id":"123","run_attempt":"1"},
            "results":[{"test_id":"CASE-001","functional_execution":"EXECUTED",
                "execution_class":"SUT_EXECUTED","execution_scope":None,
                "evidence_path":"evidence/case.json","evidence_sha256":sha256(self.evidence_path.read_bytes()),
                "fixture_path_used":"case.json","fixture_file_sha256":self.fixture_sha,
                "oracle_status":"NOT_REGISTERED","execution_id":"exec-1","run_id":"run-1",
                "observation_type":"SUT_EXECUTION","case_decision":"PASS","oracle_decision":None,"reason":None}]}
        self.report_path=self.root/"report.json"
        self.report_path.write_text(json.dumps(self.report),encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def build(self):
        return build_matrix(self.root,self.fixtures,self.register_path,self.manifest_path,
            self.report_path,self.authority_path,self.commit,expected_count=1)

    def test_sut_pass_never_becomes_semantic_verdict(self):
        rows, summary=self.build()
        actual = json.loads(rows[0]["actual_result_summary"])
        self.assertEqual(actual["case_decision"], "PASS")
        self.assertEqual(actual["observation"]["semantic_verdict"], "NOT_ISSUED")
        self.assertEqual(rows[0]["semantic_verdict"],"NOT_ISSUED")
        self.assertEqual(rows[0]["comparison_result"],"NOT_INDEPENDENTLY_COMPARED")
        self.assertEqual(rows[0]["execution_scope"],"UNDECLARED")
        self.assertEqual(summary["case_count"],1)

    def test_evidence_digest_mismatch_fails_closed(self):
        self.report["results"][0]["evidence_sha256"]="0"*64
        self.report_path.write_text(json.dumps(self.report),encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"evidence SHA-256 mismatch"):
            self.build()

    def test_duplicate_register_ids_fail(self):
        with self.assertRaisesRegex(ValueError, "duplicate test IDs"):
            unique_index([{"test_id": "CASE-001"}, {"test_id": "CASE-001"}], "register")

if __name__ == "__main__":
    unittest.main()
