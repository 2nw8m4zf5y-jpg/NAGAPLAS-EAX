from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ORCHESTRATOR"))
from protocol_validation import render_handoff_marker
from validate_eax import validate_repository


def metadata_for(document_id: str, content: bytes, role: str = "ENGINEER") -> dict:
    return {
        "document_id": document_id,
        "task_id": "TASK-PROTOCOL-TEST",
        "author_role": role,
        "author_identity": f"claimed-{role.lower()}",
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
        "evidence_state": "AVAILABLE",
        "risk_class_claimed": "STANDARD",
        "required_next_actor": "AUDITOR",
        "required_next_action": "Review the source",
        "unresolved_items": [],
        "schema_version": "1.0.0",
    }


def evidence_for(ev_id: str = "EV-PROTOCOL-001") -> dict:
    return {
        "ev_id": ev_id,
        "evidence_type": "TEST_REPORT",
        "related_task_ids": ["TASK-PROTOCOL-TEST"],
        "related_document_ids": [],
        "artifact_location": "https://example.invalid/evidence",
        "artifact_sha256": "b" * 64,
        "source_commit_sha": "a" * 40,
        "source_blob_shas": [],
        "method": "Run the configured protocol tests",
        "environment": "Python 3.12",
        "reproduction_steps": ["Run the test suite"],
        "expected_result": "All protocol invariants pass",
        "observed_result": "All protocol invariants pass",
        "independence": "NOT_INDEPENDENT",
        "status": "AVAILABLE",
        "limitations": ["Fixture evidence only"],
        "schema_version": "1.0.0",
    }


def issue_for(issue_id: str = "EAX-ISSUE-PROTOCOL-001") -> dict:
    return {
        "issue_id": issue_id,
        "task_id": "TASK-PROTOCOL-TEST",
        "title": "Protocol test issue",
        "status": "OPEN",
        "opened_at": "2026-12-10T00:00:00Z",
        "opened_by": "claimed-owner",
        "source_document_ids": [],
        "evidence_ids": [],
        "unresolved_items": [],
        "schema_version": "1.0.0",
    }


def transition(event_id: str, sequence: int, from_status: str, to_status: str,
               docs=None, reverification_docs=None) -> dict:
    return {
        "event_id": event_id,
        "issue_id": "EAX-ISSUE-PROTOCOL-001",
        "sequence": sequence,
        "from_status": from_status,
        "to_status": to_status,
        "occurred_at": f"2026-12-10T00:0{sequence}:00Z",
        "actor_role": "AUDITOR" if to_status in {"REVERIFICATION", "VERIFIED_CLOSED"} else "ENGINEER",
        "actor_identity": "claimed-auditor" if to_status in {"REVERIFICATION", "VERIFIED_CLOSED"} else "claimed-engineer",
        "reason": f"Recorded {to_status} transition",
        "source_document_ids": docs or [],
        "evidence_ids": [],
        "reverification_document_ids": reverification_docs or [],
    }


def handoff_event(event_id: str, event_type: str, sequence: int,
                  actor_role: str = "ENGINEER", decision_reason=None) -> dict:
    return {
        "event_id": event_id,
        "handoff_id": "EAX-HANDOFF-PROTOCOL-001",
        "sequence": sequence,
        "event_type": event_type,
        "task_id": "TASK-PROTOCOL-TEST",
        "issue_id": "EAX-ISSUE-PROTOCOL-001",
        "source_role": "ENGINEER",
        "target_role": "AUDITOR",
        "actor_role": actor_role,
        "actor_identity": f"claimed-{actor_role.lower()}",
        "occurred_at": f"2026-12-10T00:0{sequence}:00Z",
        "source_document_ids": ["EAX-DOC-PROTOCOL-SOURCE"],
        "evidence_ids": ["EV-PROTOCOL-001"],
        "required_response_type": "INDEPENDENT_REVIEW",
        "task_state": "VALIDATED_FOR_HANDOFF",
        "blocked_by": [],
        "unresolved_items": ["ROLE_AUTHENTICATION"],
        "next_action": "Review the exact source document and evidence",
        "responds_to_event_id": "EAX-HANDOFF-EVENT-CREATE-001" if sequence == 2 else None,
        "decision_reason": decision_reason,
    }


class ProtocolFixture(unittest.TestCase):
    def make_repo(self, root: Path) -> Path:
        (root / "SCHEMAS").mkdir(parents=True)
        for name in (
            "document-metadata.schema.json",
            "evidence-record.schema.json",
            "decision-record.schema.json",
            "issue-record.schema.json",
            "issue-transition.schema.json",
            "handoff-event.schema.json",
        ):
            (root / "SCHEMAS" / name).write_bytes((ROOT / "SCHEMAS" / name).read_bytes())
        for name in ("evidence", "decisions", "issues"):
            (root / "REGISTRIES" / name).mkdir(parents=True)
        exchange = root / "EXCHANGE/ISSUES"
        exchange.mkdir(parents=True)
        self.write_registry(root, "issues", "EAX-ISSUE-PROTOCOL-001", issue_for())
        return exchange

    def write_pair(self, directory: Path, doc_id: str, content: bytes, metadata: dict):
        (directory / f"{doc_id}.md").write_bytes(content)
        (directory / f"{doc_id}.meta.json").write_text(json.dumps(metadata), encoding="utf-8")

    def write_registry(self, root: Path, kind: str, record_id: str, record: dict):
        (root / "REGISTRIES" / kind / f"{record_id}.json").write_text(
            json.dumps(record), encoding="utf-8"
        )

    def add_source_doc(self, directory: Path, doc_id: str):
        content = f"# {doc_id}\n".encode()
        metadata = metadata_for(doc_id, content)
        self.write_pair(directory, doc_id, content, metadata)

    def add_evidence(self, root: Path):
        self.write_registry(root, "evidence", "EV-PROTOCOL-001", evidence_for())

    def add_transition(self, directory: Path, event: dict, doc_suffix: str):
        doc_id = f"EAX-DOC-TRANS-{doc_suffix}"
        content = f"# ISSUE transition {event['event_id']}\n".encode()
        role = event["actor_role"]
        metadata = metadata_for(doc_id, content, role)
        metadata["document_type"] = "ISSUE_TRANSITION"
        metadata["issue_transition"] = event
        self.write_pair(directory, doc_id, content, metadata)

    def add_handoff(self, directory: Path, event: dict, doc_suffix: str, parent_doc=None):
        doc_id = f"EAX-DOC-HANDOFF-{doc_suffix}"
        event["source_document_sha256"] = {}
        for source_id in event.get("source_document_ids", []):
            source_path = directory / f"{source_id}.md"
            if source_path.is_file():
                event["source_document_sha256"][source_id] = hashlib.sha256(source_path.read_bytes()).hexdigest()
        content = f"# Handoff event {event['event_id']}\n".encode()
        role = event["actor_role"]
        metadata = metadata_for(doc_id, content, role)
        metadata["document_type"] = "HANDOFF_EVENT"
        metadata["handoff_event"] = event
        metadata["required_next_actor"] = event["target_role"] if event["event_type"] == "CREATED" else "ENGINEER"
        metadata["required_next_action"] = event["next_action"]
        if parent_doc:
            metadata["parent_document_ids"] = [parent_doc]
            metadata["reply_to"] = parent_doc
        self.write_pair(directory, doc_id, content, metadata)
        return doc_id


class IssueTransitionTests(ProtocolFixture):
    def _valid_sequence(self, directory: Path, edges):
        docs = []
        for i, (start, end) in enumerate(edges, 1):
            source_docs = []
            reverification_docs = []
            if end == "RESPONSE_PUBLISHED":
                doc = "EAX-DOC-RESPONSE-001"
                source_docs = [doc]
                if doc not in docs:
                    self.add_source_doc(directory, doc)
                    docs.append(doc)
            if end == "REVERIFICATION":
                doc = "EAX-DOC-REVERIFY-001"
                source_docs = [doc]
                if doc not in docs:
                    self.add_source_doc(directory, doc)
                    docs.append(doc)
            if end == "VERIFIED_CLOSED":
                reverification_docs = ["EAX-DOC-REVERIFY-001"]
            event = transition(f"EAX-TRANS-{i:03d}", i, start, end, source_docs, reverification_docs)
            self.add_transition(directory, event, f"{i:03d}")
        return validate_repository(directory.parents[1])

    def test_all_six_contract_edges_are_accepted(self):
        paths = [
            [("OPEN", "RESPONSE_PUBLISHED")],
            [("OPEN", "RESPONSE_PUBLISHED"), ("RESPONSE_PUBLISHED", "REVERIFICATION")],
            [("OPEN", "RESPONSE_PUBLISHED"), ("RESPONSE_PUBLISHED", "REVERIFICATION"), ("REVERIFICATION", "VERIFIED_CLOSED")],
            [("OPEN", "DISPUTED")],
            [("OPEN", "RESPONSE_PUBLISHED"), ("RESPONSE_PUBLISHED", "REVERIFICATION"), ("REVERIFICATION", "DISPUTED")],
            [("OPEN", "DISPUTED"), ("DISPUTED", "ESCALATED")],
        ]
        for index, path in enumerate(paths):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                directory = self.make_repo(root)
                self.assertEqual(self._valid_sequence(directory, path), [])

    def test_every_other_edge_is_rejected(self):
        states = ["OPEN", "RESPONSE_PUBLISHED", "REVERIFICATION", "VERIFIED_CLOSED", "DISPUTED", "ESCALATED"]
        prefixes = {
            "OPEN": [],
            "RESPONSE_PUBLISHED": [("OPEN", "RESPONSE_PUBLISHED")],
            "REVERIFICATION": [("OPEN", "RESPONSE_PUBLISHED"), ("RESPONSE_PUBLISHED", "REVERIFICATION")],
            "VERIFIED_CLOSED": [("OPEN", "RESPONSE_PUBLISHED"), ("RESPONSE_PUBLISHED", "REVERIFICATION"), ("REVERIFICATION", "VERIFIED_CLOSED")],
            "DISPUTED": [("OPEN", "DISPUTED")],
            "ESCALATED": [("OPEN", "DISPUTED"), ("DISPUTED", "ESCALATED")],
        }
        allowed = {
            ("OPEN", "RESPONSE_PUBLISHED"), ("RESPONSE_PUBLISHED", "REVERIFICATION"),
            ("REVERIFICATION", "VERIFIED_CLOSED"), ("OPEN", "DISPUTED"),
            ("REVERIFICATION", "DISPUTED"), ("DISPUTED", "ESCALATED"),
        }
        for start in states:
            for end in states:
                if (start, end) in allowed:
                    continue
                with self.subTest(edge=(start, end)), tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    directory = self.make_repo(root)
                    path = prefixes[start] + [(start, end)]
                    errors = self._valid_sequence(directory, path)
                    self.assertTrue(any("forbidden ISSUE transition" in e or "from_status does not match" in e for e in errors), errors)

    def test_missing_response_document_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self.add_transition(directory, transition("EAX-TRANS-001", 1, "OPEN", "RESPONSE_PUBLISHED"), "001")
            self.assertTrue(any("requires at least one response document" in e for e in validate_repository(root)))

    def test_missing_reverification_document_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._valid_sequence(directory, [("OPEN", "RESPONSE_PUBLISHED"), ("RESPONSE_PUBLISHED", "REVERIFICATION")])
            # Replace the second event with an empty source list while preserving its metadata hash.
            path = directory / "EAX-DOC-TRANS-002.meta.json"
            meta = json.loads(path.read_text())
            meta["issue_transition"]["source_document_ids"] = []
            path.write_text(json.dumps(meta))
            errors = validate_repository(root)
            self.assertTrue(any("REVERIFICATION requires at least one reverification document" in e for e in errors))

    def test_closure_requires_preceding_reverification_reference(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            errors = self._valid_sequence(directory, [
                ("OPEN", "RESPONSE_PUBLISHED"),
                ("RESPONSE_PUBLISHED", "REVERIFICATION"),
                ("REVERIFICATION", "VERIFIED_CLOSED"),
            ])
            self.assertEqual(errors, [])

    def test_duplicate_transition_id_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            event1 = transition("EAX-TRANS-DUP", 1, "OPEN", "DISPUTED")
            event2 = transition("EAX-TRANS-DUP", 2, "DISPUTED", "ESCALATED")
            self.add_transition(directory, event1, "001")
            self.add_transition(directory, event2, "002")
            self.assertTrue(any("duplicate event_id" in e for e in validate_repository(root)))

    def test_unknown_issue_document_and_evidence_references_fail(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            event = transition("EAX-TRANS-001", 1, "OPEN", "RESPONSE_PUBLISHED", ["EAX-DOC-NOT-FOUND"])
            event["issue_id"] = "EAX-ISSUE-NOT-FOUND"
            event["evidence_ids"] = ["EV-NOT-FOUND"]
            self.add_transition(directory, event, "001")
            errors = validate_repository(root)
            self.assertTrue(any("unresolved document reference" in e for e in errors))
            self.assertTrue(any("unknown ISSUE" in e for e in errors))
            self.assertTrue(any("unresolved evidence reference EV-NOT-FOUND" in e for e in errors))

    def test_sequence_gap_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._valid_sequence(directory, [("OPEN", "DISPUTED")])
            path = directory / "EAX-DOC-TRANS-001.meta.json"
            meta = json.loads(path.read_text())
            meta["issue_transition"]["sequence"] = 2
            path.write_text(json.dumps(meta))
            self.assertTrue(any("sequence must be unique and contiguous" in e for e in validate_repository(root)))


class HandoffTests(ProtocolFixture):
    def _base(self, root: Path, directory: Path):
        self.add_source_doc(directory, "EAX-DOC-PROTOCOL-SOURCE")
        self.add_evidence(root)
        created = handoff_event("EAX-HANDOFF-EVENT-CREATE-001", "CREATED", 1)
        self.add_handoff(directory, created, "001")
        return created

    def test_created_handoff_passes_and_marker_binds_exact_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            self.assertEqual(validate_repository(root), [])
            marker = render_handoff_marker(root, "EAX-HANDOFF-PROTOCOL-001")
            meta = json.loads((directory / "EAX-DOC-HANDOFF-001.meta.json").read_text())
            self.assertIn(f"DOCUMENT_SHA256: {meta['content_sha256']}", marker)
            self.assertIn("TARGET_ROLE: AUDITOR", marker)
            self.assertIn("END_EAX_HANDOFF", marker)

    def test_resolved_handoff_does_not_render_pending_marker(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            accepted = handoff_event("EAX-HANDOFF-EVENT-ACCEPT-001", "ACCEPTED", 2, "AUDITOR")
            self.add_handoff(directory, accepted, "002", "EAX-DOC-HANDOFF-001")
            self.assertEqual(validate_repository(root), [])
            with self.assertRaisesRegex(ValueError, "already resolved"):
                render_handoff_marker(root, "EAX-HANDOFF-PROTOCOL-001")

    def test_acceptance_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            accepted = handoff_event("EAX-HANDOFF-EVENT-ACCEPT-001", "ACCEPTED", 2, "AUDITOR")
            self.add_handoff(directory, accepted, "002", "EAX-DOC-HANDOFF-001")
            self.assertEqual(validate_repository(root), [])

    def test_rejection_passes_with_reason(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            rejected = handoff_event("EAX-HANDOFF-EVENT-REJECT-001", "REJECTED", 2, "AUDITOR", "Missing required context")
            self.add_handoff(directory, rejected, "002", "EAX-DOC-HANDOFF-001")
            self.assertEqual(validate_repository(root), [])

    def test_resolution_without_creation_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self.add_source_doc(directory, "EAX-DOC-PROTOCOL-SOURCE")
            self.add_evidence(root)
            accepted = handoff_event("EAX-HANDOFF-EVENT-ACCEPT-001", "ACCEPTED", 2, "AUDITOR")
            self.add_handoff(directory, accepted, "002")
            self.assertTrue(any("exactly one CREATED event" in e for e in validate_repository(root)))

    def test_duplicate_creation_for_same_handoff_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            duplicate = handoff_event("EAX-HANDOFF-EVENT-CREATE-002", "CREATED", 1)
            self.add_handoff(directory, duplicate, "002")
            self.assertTrue(any("exactly one CREATED event" in e for e in validate_repository(root)))

    def test_multiple_resolutions_fail(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            accepted = handoff_event("EAX-HANDOFF-EVENT-ACCEPT-001", "ACCEPTED", 2, "AUDITOR")
            rejected = handoff_event("EAX-HANDOFF-EVENT-REJECT-001", "REJECTED", 2, "AUDITOR", "Rejected")
            self.add_handoff(directory, accepted, "002", "EAX-DOC-HANDOFF-001")
            self.add_handoff(directory, rejected, "003", "EAX-DOC-HANDOFF-001")
            self.assertTrue(any("only one terminal" in e for e in validate_repository(root)))

    def test_missing_evidence_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self.add_source_doc(directory, "EAX-DOC-PROTOCOL-SOURCE")
            created = handoff_event("EAX-HANDOFF-EVENT-CREATE-001", "CREATED", 1)
            created["evidence_ids"] = []
            self.add_handoff(directory, created, "001")
            errors = validate_repository(root)
            self.assertTrue(any("minItems" in e or "evidence_ids" in e for e in errors))

    def test_unavailable_evidence_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self.add_source_doc(directory, "EAX-DOC-PROTOCOL-SOURCE")
            evidence = evidence_for()
            evidence["status"] = "INCOMPLETE"
            self.write_registry(root, "evidence", "EV-PROTOCOL-001", evidence)
            created = handoff_event("EAX-HANDOFF-EVENT-CREATE-001", "CREATED", 1)
            self.add_handoff(directory, created, "001")
            self.assertTrue(any("not AVAILABLE or REPRODUCIBLE" in e for e in validate_repository(root)))

    def test_wrong_actor_role_claim_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            accepted = handoff_event("EAX-HANDOFF-EVENT-ACCEPT-001", "ACCEPTED", 2, "ENGINEER")
            self.add_handoff(directory, accepted, "002", "EAX-DOC-HANDOFF-001")
            self.assertTrue(any("resolution actor_role must match claimed target_role" in e for e in validate_repository(root)))

    def test_changed_bundle_on_resolution_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            accepted = handoff_event("EAX-HANDOFF-EVENT-ACCEPT-001", "ACCEPTED", 2, "AUDITOR")
            accepted["source_document_ids"] = ["EAX-DOC-OTHER"]
            self.add_handoff(directory, accepted, "002", "EAX-DOC-HANDOFF-001")
            self.assertTrue(any("source_document_ids differs" in e for e in validate_repository(root)))

    def test_rejected_handoff_requires_reason(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            rejected = handoff_event("EAX-HANDOFF-EVENT-REJECT-001", "REJECTED", 2, "AUDITOR")
            rejected["decision_reason"] = None
            self.add_handoff(directory, rejected, "002", "EAX-DOC-HANDOFF-001")
            self.assertTrue(any("decision_reason" in e for e in validate_repository(root)))

    def test_duplicate_handoff_event_id_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = self.make_repo(root)
            self._base(root, directory)
            duplicate = handoff_event("EAX-HANDOFF-EVENT-CREATE-001", "CREATED", 1)
            self.add_handoff(directory, duplicate, "002")
            self.assertTrue(any("duplicate event_id" in e for e in validate_repository(root)))


if __name__ == "__main__":
    unittest.main()


class ExchangeEndToEndTests(ProtocolFixture):
    def _build_complete_cycle(self, root: Path):
        directory = self.make_repo(root)
        self.add_evidence(root)
        source_commit = "a" * 40

        issue_opening_id = "EAX-DOC-ISSUE-OPENING-001"
        self.add_source_doc(directory, issue_opening_id)
        opening_meta_path = directory / f"{issue_opening_id}.meta.json"
        opening_meta = json.loads(opening_meta_path.read_text(encoding="utf-8"))
        opening_meta["document_type"] = "ISSUE"
        opening_meta["source_commit_sha"] = source_commit
        opening_meta["required_next_actor"] = "ENGINEER"
        opening_meta["required_next_action"] = "Publish engineering response"
        opening_meta_path.write_text(json.dumps(opening_meta), encoding="utf-8")
        issue_record_path = root / "REGISTRIES" / "issues" / "EAX-ISSUE-PROTOCOL-001.json"
        issue_record = json.loads(issue_record_path.read_text(encoding="utf-8"))
        issue_record["source_document_ids"] = [issue_opening_id]
        issue_record["evidence_ids"] = ["EV-PROTOCOL-001"]
        issue_record_path.write_text(json.dumps(issue_record), encoding="utf-8")

        response_id = "EAX-DOC-ENGINEERING-RESPONSE-001"
        self.add_source_doc(directory, response_id)
        response_event = transition(
            "EAX-TRANS-E2E-001", 1, "OPEN", "RESPONSE_PUBLISHED", [response_id]
        )
        self.add_transition(directory, response_event, "E2E-001")

        created = handoff_event("EAX-HANDOFF-EVENT-E2E-CREATE", "CREATED", 1)
        created["source_document_ids"] = [response_id]
        self.add_handoff(directory, created, "E2E-CREATE")
        created_path = directory / "EAX-DOC-HANDOFF-E2E-CREATE.meta.json"
        created_meta = json.loads(created_path.read_text(encoding="utf-8"))
        created_meta["source_commit_sha"] = source_commit
        created_path.write_text(json.dumps(created_meta), encoding="utf-8")

        accepted = handoff_event(
            "EAX-HANDOFF-EVENT-E2E-ACCEPT", "ACCEPTED", 2, "AUDITOR"
        )
        accepted["responds_to_event_id"] = created["event_id"]
        accepted["source_document_ids"] = [response_id]
        self.add_handoff(directory, accepted, "E2E-ACCEPT", "EAX-DOC-HANDOFF-E2E-CREATE")
        accepted_path = directory / "EAX-DOC-HANDOFF-E2E-ACCEPT.meta.json"
        accepted_meta = json.loads(accepted_path.read_text(encoding="utf-8"))
        accepted_meta["source_commit_sha"] = source_commit
        accepted_path.write_text(json.dumps(accepted_meta), encoding="utf-8")

        audit_id = "EAX-DOC-AUDITOR-RESULT-001"
        self.add_source_doc(directory, audit_id)
        audit_meta_path = directory / f"{audit_id}.meta.json"
        audit_meta = json.loads(audit_meta_path.read_text(encoding="utf-8"))
        audit_meta["author_role"] = "AUDITOR"
        audit_meta["author_identity"] = "claimed-auditor-identity"
        audit_meta["document_type"] = "AUDIT_REPORT"
        audit_meta["reply_to"] = response_id
        audit_meta["parent_document_ids"] = [response_id]
        audit_meta["source_commit_sha"] = source_commit
        audit_meta["required_next_actor"] = "ENGINEER"
        audit_meta["required_next_action"] = "Publish reverification"
        audit_meta["content_sha256"] = hashlib.sha256((directory / f"{audit_id}.md").read_bytes()).hexdigest()
        audit_meta_path.write_text(json.dumps(audit_meta), encoding="utf-8")

        reverification_id = "EAX-DOC-ENGINEERING-REVERIFICATION-001"
        self.add_source_doc(directory, reverification_id)
        reverification_meta_path = directory / f"{reverification_id}.meta.json"
        reverification_meta = json.loads(reverification_meta_path.read_text(encoding="utf-8"))
        reverification_meta["reply_to"] = audit_id
        reverification_meta["parent_document_ids"] = [audit_id]
        reverification_meta["source_commit_sha"] = source_commit
        reverification_meta_path.write_text(json.dumps(reverification_meta), encoding="utf-8")

        reverification = transition(
            "EAX-TRANS-E2E-002", 2, "RESPONSE_PUBLISHED", "REVERIFICATION", [reverification_id]
        )
        reverification["actor_role"] = "ENGINEER"
        reverification["actor_identity"] = "claimed-engineer"
        self.add_transition(directory, reverification, "E2E-002")
        close = transition(
            "EAX-TRANS-E2E-003", 3, "REVERIFICATION", "VERIFIED_CLOSED",
            reverification_docs=[reverification_id]
        )
        self.add_transition(directory, close, "E2E-003")
        return directory, source_commit, response_id

    def test_complete_engineer_auditor_cycle_replays_deterministically(self):
        from protocol_validation import derive_exchange_state
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._build_complete_cycle(root)
            self.assertEqual(validate_repository(root), [])
            first = derive_exchange_state(root)
            second = derive_exchange_state(root)
            self.assertEqual(first, second)
            self.assertEqual(first["issues"]["EAX-ISSUE-PROTOCOL-001"], "VERIFIED_CLOSED")
            self.assertEqual(first["handoffs"]["EAX-HANDOFF-PROTOCOL-001"], "ACCEPTED")
            self.assertEqual(first["identity_state"], "UNVERIFIED")

    def test_changed_handoff_source_document_is_rejected_even_if_metadata_hash_is_updated(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory, _, response_id = self._build_complete_cycle(root)
            response_path = directory / f"{response_id}.md"
            response_path.write_bytes(response_path.read_bytes() + b"\nchanged after handoff\n")
            response_meta_path = directory / f"{response_id}.meta.json"
            response_meta = json.loads(response_meta_path.read_text(encoding="utf-8"))
            response_meta["content_sha256"] = hashlib.sha256(response_path.read_bytes()).hexdigest()
            response_meta_path.write_text(json.dumps(response_meta), encoding="utf-8")
            errors = validate_repository(root)
            self.assertTrue(any("source_document_sha256 mismatch" in item for item in errors), errors)

    def test_stale_source_commit_is_blocked_against_explicit_pinned_baseline(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._build_complete_cycle(root)
            errors = validate_repository(root, expected_source_commit_sha="b" * 40)
            self.assertTrue(any("stale source_commit_sha" in item for item in errors), errors)

    def test_corrupted_event_history_fails_closed_without_derived_state(self):
        from protocol_validation import derive_exchange_state
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory, _, _ = self._build_complete_cycle(root)
            damaged = directory / "EAX-DOC-TRANS-E2E-002.meta.json"
            damaged.write_text("{corrupted", encoding="utf-8")
            self.assertTrue(validate_repository(root))
            with self.assertRaises(ValueError):
                derive_exchange_state(root)
