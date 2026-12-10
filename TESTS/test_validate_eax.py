from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ORCHESTRATOR"))
from validate_eax import validate_repository


def metadata_for(document_id: str, content: bytes) -> dict:
    return {
        "document_id": document_id,
        "task_id": "BOOTSTRAP-TEST",
        "author_role": "ENGINEER",
        "author_identity": "test-actor; LLM session unverified",
        "created_at": "2026-12-10T00:00:00Z",
        "document_type": "ENGINEERING_REPORT",
        "parent_document_ids": [],
        "reply_to": None,
        "related_document_ids": [],
        "source_repository": "owner/repository",
        "source_commit_sha": "a" * 40,
        "content_sha256": hashlib.sha256(content).hexdigest(),
        "claim_state": "CLAIMED",
        "review_state": "UNREVIEWED",
        "evidence_state": "MISSING",
        "risk_class_claimed": "STANDARD",
        "required_next_actor": "AUDITOR",
        "required_next_action": "Review the document",
        "unresolved_items": [],
        "schema_version": "1.0.0",
    }


class ValidatorTests(unittest.TestCase):
    def make_repo(self, root: Path) -> Path:
        (root / "SCHEMAS").mkdir(parents=True)
        (root / "SCHEMAS/document-metadata.schema.json").write_bytes(
            (ROOT / "SCHEMAS/document-metadata.schema.json").read_bytes()
        )
        directory = root / "EXCHANGE/ENGINEERING"
        directory.mkdir(parents=True)
        return directory

    def write_pair(self, directory: Path, doc_id: str, content: bytes, metadata=None):
        (directory / f"{doc_id}.md").write_bytes(content)
        value = metadata if metadata is not None else metadata_for(doc_id, content)
        (directory / f"{doc_id}.meta.json").write_text(json.dumps(value), encoding="utf-8")

    def test_empty_exchange_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            self.assertEqual(validate_repository(root), [])

    def test_valid_pair_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self.write_pair(directory, "EAX-DOC-T001", b"# Valid\n")
            self.assertEqual(validate_repository(root), [])

    def test_hash_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self.write_pair(directory, "EAX-DOC-T001", b"# Original\n")
            (directory / "EAX-DOC-T001.md").write_bytes(b"# Changed\n")
            self.assertTrue(any("content_sha256 mismatch" in e for e in validate_repository(root)))

    def test_missing_metadata_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            (directory / "EAX-DOC-T001.md").write_text("# Orphan\n", encoding="utf-8")
            self.assertTrue(any("missing paired metadata" in e for e in validate_repository(root)))

    def test_missing_link_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            content = b"# Child\n"
            value = metadata_for("EAX-DOC-T002", content)
            value["parent_document_ids"] = ["EAX-DOC-MISSING"]
            self.write_pair(directory, "EAX-DOC-T002", content, value)
            self.assertTrue(any("unresolved document reference" in e for e in validate_repository(root)))

    def test_invalid_claim_state_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            content = b"# Invalid\n"
            value = metadata_for("EAX-DOC-T003", content)
            value["claim_state"] = "APPROVED"
            self.write_pair(directory, "EAX-DOC-T003", content, value)
            self.assertTrue(any("claim_state" in e for e in validate_repository(root)))


if __name__ == "__main__":
    unittest.main()
