import json, tempfile, unittest
from pathlib import Path
from fixture_authority import build_fixture_authority_manifest, validate_fixture_authority_manifest, sha256, canonical_json

class FixtureAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ncves-fixture-authority-")
        self.root = Path(self.temp.name)
        (self.root / "canonical.json").write_text(json.dumps({
            "test_id":"CASE-001","source_revision":"SRC-1","payload":{"x":1},
            "expected_observation":{"value":1},"payload_sha256":sha256(canonical_json({"x":1}))
        }), encoding="utf-8")
        self.context = {"repository":"owner/repo","ref":"refs/heads/branch","ref_name":"branch",
            "commit_sha":"a"*40,"run_id":"12345","run_attempt":"1"}
        self.register = {"tests":[{"test_id":"CASE-001","fixture":"canonical.json","source_revision":"SRC-1"}]}
        self.manifest = {"revision":"2.35","successor_register_blob_sha":"b"*40,
            "bindings":[{"test_id":"CASE-001","fixture_path_override":"canonical.json"}]}
    def tearDown(self):
        self.temp.cleanup()
    def test_manifest_binds_register_selection_and_fixture_bytes(self):
        authority=build_fixture_authority_manifest(self.register,self.manifest,self.root,"b"*40,"c"*40,self.context,1)
        self.assertEqual(authority["fixtures"][0]["fixture_path"],"canonical.json")
        by_id=validate_fixture_authority_manifest(authority,self.register,self.manifest,"b"*40,"c"*40,self.context,1)
        self.assertIn("CASE-001",by_id)
    def test_alternate_same_case_fixture_is_not_authorized(self):
        authority=build_fixture_authority_manifest(self.register,self.manifest,self.root,"b"*40,"c"*40,self.context,1)
        authority["fixtures"][0]["fixture_path"]="alternate.json"
        with self.assertRaisesRegex(ValueError,"selection differs"):
            validate_fixture_authority_manifest(authority,self.register,self.manifest,"b"*40,"c"*40,self.context,1)
    def test_wrong_commit_or_run_context_is_rejected(self):
        authority=build_fixture_authority_manifest(self.register,self.manifest,self.root,"b"*40,"c"*40,self.context,1)
        stale=dict(self.context,commit_sha="d"*40)
        with self.assertRaisesRegex(ValueError,"context differs"):
            validate_fixture_authority_manifest(authority,self.register,self.manifest,"b"*40,"c"*40,stale,1)

if __name__ == "__main__":
    unittest.main()
