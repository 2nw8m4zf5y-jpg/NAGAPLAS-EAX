from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import copy
import unittest

from jsonschema import Draft202012Validator, FormatChecker

from ncves.engine.ncgs_conformance import (
    NCGSValidationError,
    apply_evidence_revocations,
    build_baseline_manifest,
    check_contract_transition,
    compute_event_hash,
    compute_meta_hash,
    compute_spec_hash,
    jcs_bytes,
    project_lifecycle_state,
    validate_ai_artifact,
    validate_contract_graph,
    validate_delegation,
    validate_evidence_bundle,
    validate_event_chain,
)

ROOT = Path(__file__).resolve().parents[1]


class NCGSHashingTests(unittest.TestCase):
    def test_spec_hash_normalizes_only_line_endings(self):
        self.assertEqual(compute_spec_hash("a\r\nb\r"), compute_spec_hash(b"a\nb\n"))
        self.assertNotEqual(compute_spec_hash("a\nb"), compute_spec_hash("a\nb "))

    def test_spec_hash_rejects_utf8_bom(self):
        with self.assertRaisesRegex(NCGSValidationError, "BOM"):
            compute_spec_hash(b"\xef\xbb\xbftext")

    def test_meta_hash_omits_only_meta_hash(self):
        value = {"contract_id": "NCGS", "revision": "0.3.2", "meta_hash": "0" * 64}
        expected = compute_meta_hash(value)
        value["meta_hash"] = "f" * 64
        self.assertEqual(expected, compute_meta_hash(value))
        value["revision"] = "0.3.3"
        self.assertNotEqual(expected, compute_meta_hash(value))

    def test_event_hash_omits_only_event_hash(self):
        event = {"event_id": "EVT-001", "sequence": 1, "event_hash": "0" * 64}
        expected = compute_event_hash(event)
        event["event_hash"] = "f" * 64
        self.assertEqual(expected, compute_event_hash(event))
        event["sequence"] = 2
        self.assertNotEqual(expected, compute_event_hash(event))

    def test_jcs_uses_compact_canonical_json(self):
        self.assertEqual(jcs_bytes({"b": 2, "a": 1}), b'{"a":1,"b":2}')


class NCGSLifecycleTests(unittest.TestCase):
    def test_submit_for_review_requires_all_guards(self):
        allowed, target, errors = check_contract_transition(
            "DRAFT", "submit_for_review", "ENGINEERING", True,
            {
                "required_sections_complete": True,
                "unresolved_fields_explicitly_marked": True,
                "spec_hash_computed": True,
            },
        )
        self.assertTrue(allowed, errors)
        self.assertEqual(target, "PROPOSED")

    def test_direct_draft_to_active_is_forbidden(self):
        allowed, target, errors = check_contract_transition(
            "DRAFT", "activate", "OWNER", True, {}
        )
        self.assertFalse(allowed)
        self.assertEqual(target, "DRAFT")
        self.assertIn("FORBIDDEN_LIFECYCLE_TRANSITION", errors)

    def test_owner_only_approval(self):
        guards = {
            "authorized_owner_decision": True,
            "zero_open_blocking_conflicts": True,
            "required_reviews_complete": True,
            "exact_spec_hash_matches": True,
            "ai_attestation_satisfied_if_applicable": True,
        }
        engineer, _, errors = check_contract_transition(
            "IN_REVIEW", "approve", "ENGINEERING", True, guards
        )
        owner, target, owner_errors = check_contract_transition(
            "IN_REVIEW", "approve", "OWNER", True, guards
        )
        self.assertFalse(engineer)
        self.assertIn("OWNER_DECISION_REQUIRES_OWNER_ACTOR", errors)
        self.assertTrue(owner, owner_errors)
        self.assertEqual(target, "APPROVED")

    def test_reopen_requires_a_new_revision_and_retains_rejection_history(self):
        guards = {
            "authorized_decision": True,
            "new_revision": True,
            "rejection_history_retained": True,
        }
        allowed, target, errors = check_contract_transition(
            "REJECTED", "reopen_for_revision", "OWNER", True, guards,
            current_revision="1.0", target_revision="1.1",
        )
        self.assertTrue(allowed, errors)
        self.assertEqual(target, "DRAFT")
        denied, _, errors = check_contract_transition(
            "REJECTED", "reopen_for_revision", "OWNER", True, guards,
            current_revision="1.0", target_revision="1.0",
        )
        self.assertFalse(denied)
        self.assertIn("REOPEN_REQUIRES_NEW_REVISION", errors)

    def test_timeout_escalation_is_not_a_state_transition_or_sla_extension(self):
        guards = {
            "contract_specific_sla_exceeded": True,
            "no_owner_decision": True,
            "escalation_target_recorded": True,
            "next_owner_action_recorded": True,
            "no_sla_extension": True,
            "sla_extended": False,
        }
        allowed, target, errors = check_contract_transition(
            "IN_REVIEW", "escalate_timeout", "SYSTEM", True, guards
        )
        self.assertTrue(allowed, errors)
        self.assertEqual(target, "IN_REVIEW")
        guards["sla_extended"] = True
        denied, _, errors = check_contract_transition(
            "IN_REVIEW", "escalate_timeout", "SYSTEM", True, guards
        )
        self.assertFalse(denied)
        self.assertIn("TIMEOUT_ESCALATION_MUST_NOT_EXTEND_SLA", errors)

    def test_missing_authority_never_projects_active(self):
        event = {
            "event_id": "EVT-001", "contract_id": "C-1", "revision": "1.0",
            "spec_hash": "a" * 64, "sequence": 1, "event_type": "submit_for_review",
            "actor": "ENGINEERING", "actor_id": "agent", "timestamp": "2026-12-18T00:00:00Z",
            "authority_ref": "DELEGATION-1", "decision_refs": [], "evidence_refs": [],
            "from_state": "DRAFT", "to_state": "PROPOSED",
            "guards": {"required_sections_complete": True,
                       "unresolved_fields_explicitly_marked": True,
                       "spec_hash_computed": True},
            "previous_event_hash": None,
        }
        event["event_hash"] = compute_event_hash(event)
        state, errors = project_lifecycle_state([event], None, "DRAFT", "1.0")
        self.assertEqual(state, "UNKNOWN")
        self.assertTrue(any("AUTHORITY_VERIFIER_UNAVAILABLE" in x for x in errors))

    def test_event_chain_requires_exact_hash_and_authority(self):
        event = {
            "event_id": "EVT-001", "contract_id": "C-1", "revision": "1.0",
            "spec_hash": "a" * 64, "sequence": 1, "event_type": "submit_for_review",
            "actor": "ENGINEERING", "actor_id": "agent", "timestamp": "2026-12-18T00:00:00Z",
            "authority_ref": "DELEGATION-1", "decision_refs": [], "evidence_refs": [],
            "from_state": "DRAFT", "to_state": "PROPOSED",
            "guards": {"required_sections_complete": True,
                       "unresolved_fields_explicitly_marked": True,
                       "spec_hash_computed": True},
            "previous_event_hash": None,
        }
        event["event_hash"] = compute_event_hash(event)
        errors = validate_event_chain([event], "C-1", lambda item: True, "DRAFT", "1.0")
        self.assertEqual(errors, [])
        corrupted = copy.deepcopy(event)
        corrupted["to_state"] = "ACTIVE"
        errors = validate_event_chain([corrupted], "C-1", lambda item: True, "DRAFT", "1.0")
        self.assertTrue(any("EVENT_HASH_MISMATCH" in x for x in errors))


class NCGSGraphTests(unittest.TestCase):
    def setUp(self):
        self.contracts = [
            {"contract_id": "C-A", "parent_contract_ids": [], "child_contract_ids": []},
            {"contract_id": "C-B", "parent_contract_ids": [], "child_contract_ids": []},
        ]

    def dependency(self, kind, source="C-A", target="C-B", dep_id="D-1"):
        return {
            "dependency_id": dep_id, "source_ref": source, "target_ref": target,
            "dependency_class": kind, "owner": "owner", "version": "1",
            "rationale": "test", "exit_condition": "verified",
            "normative": False, "resolution_status": "RESOLVED",
        }

    def test_hard_prerequisite_cycle_blocks(self):
        errors = validate_contract_graph(
            self.contracts, [],
            [self.dependency("HARD_PREREQUISITE", "C-A", "C-B", "D-1"),
             self.dependency("HARD_PREREQUISITE", "C-B", "C-A", "D-2")],
        )
        self.assertTrue(any(x.startswith("HARD_PREREQUISITE_CYCLE") for x in errors))

    def test_non_hard_dependency_cycle_is_not_automatically_a_defect(self):
        errors = validate_contract_graph(
            self.contracts, [],
            [self.dependency("API_OR_DATA_CONTRACT", "C-A", "C-B", "D-1"),
             self.dependency("API_OR_DATA_CONTRACT", "C-B", "C-A", "D-2")],
        )
        self.assertEqual(errors, [])

    def test_relation_types_are_separate_from_dependency_classes(self):
        relation = {
            "relation_id": "R-1", "relation_type": "INFORMS",
            "source_ref": "C-A", "target_ref": "C-B",
            "non_normative": True, "authority_claimed": False,
        }
        errors = validate_contract_graph(self.contracts, [relation], [])
        self.assertTrue(any("RELATION_GUARD_MISSING" in x for x in errors))
        relation.update(owner="owner", rationale="context only", exit_condition="informational", source_revision="1.0", target_revision="1.0")
        errors = validate_contract_graph(self.contracts, [relation], [])
        self.assertEqual(errors, [])

    def test_unknown_dependency_class_is_rejected(self):
        errors = validate_contract_graph(
            self.contracts, [],
            [self.dependency("DEPENDS_ON")],
        )
        self.assertTrue(any("UNKNOWN_DEPENDENCY_CLASS" in x for x in errors))

    def test_parent_child_links_must_be_reciprocal(self):
        contracts = [
            {"contract_id": "P", "parent_contract_ids": [], "child_contract_ids": ["C"]},
            {"contract_id": "C", "parent_contract_ids": [], "child_contract_ids": []},
        ]
        errors = validate_contract_graph(contracts, [], [])
        self.assertTrue(any("NON_RECIPROCAL_PARENT_CHILD" in x for x in errors))


class NCGSEvidenceAndAuthorityTests(unittest.TestCase):
    def test_automated_test_evidence_requires_retained_logs(self):
        evidence = {
            "evidence_id": "E-1", "contract_id": "C-1", "contract_revision": "1.0",
            "spec_hash": "a" * 64, "requirement_id": "REQ-1",
            "evidence_type": "AUTOMATED_TEST", "method": "pytest", "result": "PASS",
            "actor": "ENGINEERING", "created_at": "2026-12-18T00:00:00Z",
            "source_identity": "commit:abc", "artifacts": [],
        }
        errors = validate_evidence_bundle(
            evidence,
            {"contract_id": "C-1", "contract_revision": "1.0",
             "spec_hash": "a" * 64, "requirement_id": "REQ-1"},
        )
        self.assertTrue(any("AUTOMATED_TEST_LOG_FIELD_MISSING" in x for x in errors))

    def test_evidence_revocation_preserves_history_and_changes_projection(self):
        evidence = [{"evidence_id": "E-1", "result": "PASS"}]
        revocations = [{
            "revocation_id": "REV-1", "target_id": "E-1", "reason": "invalidated",
            "issuer": "owner", "effective_from": "2026-12-17T00:00:00Z",
            "retroactive": False, "authority_ref": "DEC-1", "evidence_refs": [],
            "affected_records": ["REQ-1"],
        }]
        projection = apply_evidence_revocations(
            evidence, revocations, datetime(2026, 12, 18, tzinfo=timezone.utc)
        )
        self.assertEqual(evidence[0]["result"], "PASS")
        self.assertEqual(projection["evidence_projection"][0]["current_status"], "REVOKED")
        self.assertEqual(projection["errors"], [])

    def test_delegation_requires_cryptographic_verifier(self):
        delegation = {
            "delegation_id": "DEL-1", "principal_id": "owner", "delegate_id": "agent",
            "scope": ["ncves"], "allowed_capabilities": ["write-branch"],
            "constraints": ["no-main"], "valid_from": "2026-01-01T00:00:00Z",
            "valid_until": "2027-01-01T00:00:00Z", "issuer_id": "owner",
            "approval_record_ref": "DEC-1", "key_id": "KEY-1", "signature": "sig",
        }
        errors = validate_delegation(
            delegation, "ncves", "write-branch", None,
            datetime(2026, 12, 18, tzinfo=timezone.utc),
        )
        self.assertIn("DELEGATION_SIGNATURE_VERIFIER_UNAVAILABLE", errors)
        self.assertEqual(
            validate_delegation(
                delegation, "ncves", "write-branch", lambda item: True,
                datetime(2026, 12, 18, tzinfo=timezone.utc),
            ), []
        )

    def test_ai_artifact_requires_human_review_attestation(self):
        provenance = {
            "actor_id": "assistant", "author_type": "AI", "provider": "OpenAI",
            "model": "GPT-6", "model_version": "GPT-6", "prompt_hash": "a" * 64,
            "tool_calls": [], "source_identities": ["commit:abc"],
            "generated_artifact_hash": "b" * 64,
        }
        errors = validate_ai_artifact(
            provenance, None,
            {"contract_id": "C-1", "revision": "1.0", "spec_hash": "c" * 64},
        )
        self.assertIn("HUMAN_REVIEW_ATTESTATION_MISSING", errors)


class NCGSSchemaTests(unittest.TestCase):
    def test_schema_is_valid_and_rejects_legacy_untyped_dependency(self):
        schema = __import__("json").loads(
            (ROOT / "schemas" / "ncgs-contract-governance.schema.json").read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(schema)
        dependency = {
            "record_type": "DEPENDENCY", "dependency_id": "D-1",
            "source_ref": "C-A", "target_ref": "C-B",
            "dependency_class": "DEPENDS_ON", "owner": "owner", "version": "1",
            "rationale": "test", "exit_condition": "done",
            "normative": False, "resolution_status": "RESOLVED",
        }
        errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(dependency))
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
