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


def evidence_for(ev_id: str = "EV-T001") -> dict:
    return {
        "ev_id": ev_id,
        "evidence_type": "CI_RUN",
        "related_task_ids": ["BOOTSTRAP-TEST"],
        "related_document_ids": [],
        "artifact_location": "https://example.invalid/evidence/1",
        "artifact_sha256": "a" * 64,
        "source_commit_sha": "b" * 40,
        "source_blob_shas": ["c" * 40],
        "method": "Execute the configured CI workflow",
        "environment": "GitHub Actions; Ubuntu; Python 3.12",
        "reproduction_steps": ["Open the workflow run", "Inspect the completed job"],
        "expected_result": "All configured checks pass",
        "observed_result": "All configured checks pass",
        "independence": "NOT_INDEPENDENT",
        "status": "AVAILABLE",
        "limitations": ["CI is not an independent architecture audit"],
        "schema_version": "1.0.0",
    }


def decision_for(dec_id: str = "DEC-T001") -> dict:
    return {
        "dec_id": dec_id,
        "decision_text": "Use the proposed registry schema for bootstrap validation",
        "rationale": "It captures the minimum fields in the draft master contract",
        "decision_owner": "OWNER_PENDING",
        "decided_at": "2026-12-10T00:00:00Z",
        "status": "PROPOSED",
        "supersedes": [],
        "related_task_ids": ["BOOTSTRAP-TEST"],
        "dependency_ids": [],
        "source_document_ids": [],
        "schema_version": "1.0.0",
    }


def issue_for(issue_id: str = "EAX-ISSUE-T001") -> dict:
    return {
        "issue_id": issue_id,
        "task_id": "BOOTSTRAP-TEST",
        "title": "Example open issue",
        "status": "OPEN",
        "opened_at": "2026-12-10T00:00:00Z",
        "opened_by": "test-actor",
        "source_document_ids": [],
        "evidence_ids": [],
        "unresolved_items": [],
        "schema_version": "1.0.0",
    }


class ValidatorTests(unittest.TestCase):
    def make_repo(self, root: Path) -> Path:
        (root / "SCHEMAS").mkdir(parents=True)
        for schema_name in (
            "document-metadata.schema.json",
            "evidence-record.schema.json",
            "decision-record.schema.json",
            "issue-record.schema.json",
            "issue-transition.schema.json",
            "handoff-event.schema.json",
        ):
            (root / "SCHEMAS" / schema_name).write_bytes(
                (ROOT / "SCHEMAS" / schema_name).read_bytes()
            )
        for directory in ("evidence", "decisions", "issues"):
            (root / "REGISTRIES" / directory).mkdir(parents=True)
        exchange = root / "EXCHANGE/ENGINEERING"
        exchange.mkdir(parents=True)
        return exchange

    def write_pair(self, directory: Path, doc_id: str, content: bytes, metadata=None):
        (directory / f"{doc_id}.md").write_bytes(content)
        value = metadata if metadata is not None else metadata_for(doc_id, content)
        (directory / f"{doc_id}.meta.json").write_text(json.dumps(value), encoding="utf-8")

    def write_registry(self, root: Path, kind: str, record_id: str, record: dict):
        directory = root / "REGISTRIES" / kind
        (directory / f"{record_id}.json").write_text(
            json.dumps(record), encoding="utf-8"
        )

    def test_empty_exchange_and_registries_pass(self):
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

    def test_valid_evidence_record_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            self.write_registry(root, "evidence", "EV-T001", evidence_for())
            self.assertEqual(validate_repository(root), [])

    def test_evidence_without_artifact_hash_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            record = evidence_for()
            record.pop("artifact_sha256")
            self.write_registry(root, "evidence", "EV-T001", record)
            self.assertTrue(any("artifact_sha256" in e for e in validate_repository(root)))

    def test_missing_evidence_may_have_no_artifact(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            record = evidence_for()
            record["status"] = "MISSING"
            record["artifact_location"] = None
            record["artifact_sha256"] = None
            record["source_commit_sha"] = None
            record["source_blob_shas"] = []
            self.write_registry(root, "evidence", "EV-T001", record)
            self.assertEqual(validate_repository(root), [])

    def test_reproducible_evidence_requires_reproduction_steps(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            record = evidence_for()
            record["status"] = "REPRODUCIBLE"
            record["reproduction_steps"] = []
            self.write_registry(root, "evidence", "EV-T001", record)
            self.assertTrue(any("reproduction_steps" in e for e in validate_repository(root)))

    def test_evidence_document_reference_must_resolve(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            record = evidence_for()
            record["related_document_ids"] = ["EAX-DOC-MISSING"]
            self.write_registry(root, "evidence", "EV-T001", record)
            self.assertTrue(any("unresolved document reference" in e for e in validate_repository(root)))

    def test_valid_decision_record_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            self.write_registry(root, "decisions", "DEC-T001", decision_for())
            self.assertEqual(validate_repository(root), [])

    def test_decision_supersedes_reference_must_resolve(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            record = decision_for()
            record["supersedes"] = ["DEC-MISSING"]
            self.write_registry(root, "decisions", "DEC-T001", record)
            self.assertTrue(any("unresolved decision reference" in e for e in validate_repository(root)))

    def test_valid_issue_record_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            self.write_registry(root, "issues", "EAX-ISSUE-T001", issue_for())
            self.assertEqual(validate_repository(root), [])

    def test_issue_status_outside_contract_lifecycle_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            record = issue_for()
            record["status"] = "CLOSED"
            self.write_registry(root, "issues", "EAX-ISSUE-T001", record)
            self.assertTrue(any("status" in e for e in validate_repository(root)))

    def test_issue_evidence_reference_must_resolve(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            record = issue_for()
            record["evidence_ids"] = ["EV-MISSING"]
            self.write_registry(root, "issues", "EAX-ISSUE-T001", record)
            self.assertTrue(any("unresolved evidence reference" in e for e in validate_repository(root)))


if __name__ == "__main__":
    unittest.main()
