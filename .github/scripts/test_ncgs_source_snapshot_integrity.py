import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "docs" / "ncgs" / "source" / "revisions" / "Rev0.3.2-candidate-02" / "source-manifest.json"
EXPECTED_DOCUMENTS_COMMIT = "3250d017b83ae67d3f2e97bdfa0fb4641f070054"
EXPECTED_CONTRACT_BLOB = "2eab2b84e087d60aba96e736aa000d7ae119d95d"
EXPECTED_CONTRACT_PATH = "docs/ncgs/source/revisions/Rev0.3.2-candidate-02/NCGS_Contract_Governance_Standard_Rev0.3.2.md"
EXPECTED_TEST_PATH = "docs/ncgs/source/revisions/Rev0.3.2-candidate-02/test_ncgs_schemas.py"


def git_blob_sha(data):
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


class NCGSSourceSnapshotIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_manifest_pins_exact_documents_revision(self):
        self.assertEqual(self.manifest["source_repository"], "2nw8m4zf5y-jpg/Documents")
        self.assertEqual(self.manifest["source_ref"], "contracts/120-functions-and-ai-copilot-20261213")
        self.assertEqual(self.manifest["source_commit"], EXPECTED_DOCUMENTS_COMMIT)
        self.assertEqual(self.manifest["source_contract_blob_sha"], EXPECTED_CONTRACT_BLOB)
        self.assertEqual(self.manifest["revision"], "0.3.2")
        self.assertEqual(self.manifest["snapshot_iteration"], 2)
        self.assertEqual(
            self.manifest["snapshot_kind"],
            "IMMUTABLE_RESEARCH_SOURCE_SNAPSHOT_NOT_NORMATIVE",
        )

    def test_every_manifested_file_matches_its_git_blob_sha(self):
        entries = self.manifest["files"]
        paths = [entry["path"] for entry in entries]
        self.assertEqual(len(paths), len(set(paths)), "duplicate paths in source manifest")
        for entry in entries:
            with self.subTest(path=entry["path"]):
                path = ROOT / entry["path"]
                self.assertTrue(path.is_file(), f"missing manifested source file: {entry['path']}")
                self.assertEqual(git_blob_sha(path.read_bytes()), entry["sha"])

    def test_contract_and_documents_test_are_in_the_manifest(self):
        by_path = {entry["path"]: entry["sha"] for entry in self.manifest["files"]}
        self.assertEqual(by_path.get(EXPECTED_CONTRACT_PATH), EXPECTED_CONTRACT_BLOB)
        self.assertIn(EXPECTED_TEST_PATH, by_path)
        self.assertEqual(
            git_blob_sha((ROOT / EXPECTED_CONTRACT_PATH).read_bytes()),
            self.manifest["source_contract_blob_sha"],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
