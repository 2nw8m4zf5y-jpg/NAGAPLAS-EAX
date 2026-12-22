from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import copy
import json
import math
import random
import shutil
import struct
import subprocess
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
    validate_contract_index,
    validate_contract_record,
    validate_no_retroactive_approval,
    validate_conflict_record,
    validate_change_record,
    validate_deviation_record,
    build_traceability_chain,
    validate_traceability_chain,
    validate_baseline_manifest,
    validate_ncgs_package,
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
    def test_ai_artifact_cannot_self_approve_or_bypass_change_gate(self):
        provenance = {
            "actor_id": "assistant", "author_type": "AI", "provider": "OpenAI",
            "model": "GPT-6", "model_version": "GPT-6", "prompt_hash": "a" * 64,
            "tool_calls": [], "source_identities": ["commit:abc"],
            "generated_artifact_hash": "b" * 64,
        }
        binding = {
            "contract_id": "C-1", "revision": "1.0", "spec_hash": "c" * 64,
            "reviewed_diff_hash": "d" * 64, "review_scope": "NCGS change CH-013 only",
        }
        self_attestation = {
            "reviewer_id": "assistant", "reviewer_type": "AI",
            "reviewer_identity_ref": "idp://assistant", "authentication_ref": "auth://assistant",
            "contract_id": "C-1", "revision": "1.0", "spec_hash": "c" * 64,
            "artifact_hash": "b" * 64, "reviewed_diff_hash": "d" * 64,
            "review_scope": "NCGS change CH-013 only", "checklist_results": {"scope": "PASS"},
            "findings": [], "decision": "ACCEPT", "timestamp": "2026-12-18T00:00:00Z",
        }
        errors = validate_ai_artifact(provenance, self_attestation, binding, human_identity_verifier=lambda item: True)
        self.assertIn("AI_CANNOT_SELF_ATTEST", errors)
        self.assertIn("SELF_REVIEW_NOT_INDEPENDENT", errors)
        change = {
            "change_id": "CH-013", "requester": "assistant",
            "affected_contract_ids": [], "affected_requirement_ids": [],
            "reason": "AI-generated proposal", "source_evidence_refs": [],
            "before_semantics": "old", "after_semantics": "new",
            "compatibility_impact": "none", "migration_impact": "none",
            "parent_child_impact": "none", "interface_impact": "none",
            "implementation_impact": "review", "test_impact": "review",
            "proof_impact": "review", "dataset_impact": "none", "release_impact": "none",
            "required_reviewers": ["human"], "approval_decision": "APPROVED",
            "approval_revision": "1.0", "decision_owner": "assistant",
            "decision_owner_role": "ENGINEERING", "decision_ref": "DEC-CH-013",
            "verification_rollout_requirements": "independent review",
            "transitive_impact_set": [], "impact_dispositions": [], "status": "PROPOSED",
        }
        change_errors = validate_change_record(change, [], [], None)
        self.assertIn("APPROVED_CHANGE_REQUIRES_OWNER_DECISION", change_errors)
        self.assertIn("CHANGE_OWNER_AUTHORITY_VERIFIER_UNAVAILABLE", change_errors)

    def test_ai_artifact_provenance_and_human_review_binding_are_exact(self):
        provenance = {
            "actor_id": "assistant", "author_type": "AI", "provider": "OpenAI",
            "model": "GPT-6", "model_version": "GPT-6", "prompt_hash": "a" * 64,
            "tool_calls": [], "source_identities": ["commit:abc"],
            "generated_artifact_hash": "b" * 64,
        }
        binding = {
            "contract_id": "C-1", "revision": "1.0", "spec_hash": "c" * 64,
            "reviewed_diff_hash": "d" * 64, "review_scope": "NCGS change CH-021 only",
        }
        attestation = {
            "reviewer_id": "human:reviewer-1", "reviewer_type": "HUMAN",
            "reviewer_identity_ref": "idp://reviewer-1", "authentication_ref": "auth://session-1",
            "contract_id": "C-1", "revision": "1.0", "spec_hash": "c" * 64,
            "artifact_hash": "b" * 64, "reviewed_diff_hash": "d" * 64,
            "review_scope": "NCGS change CH-021 only", "checklist_results": {"provenance": "PASS", "scope": "PASS"},
            "findings": [], "decision": "ACCEPT", "timestamp": "2026-12-18T00:00:00Z",
        }
        verifier = lambda item: item["reviewer_identity_ref"] == "idp://reviewer-1" and item["authentication_ref"] == "auth://session-1"
        self.assertEqual(validate_ai_artifact(provenance, attestation, binding, human_identity_verifier=verifier), [])
        for field, value, expected_error in (
            ("contract_id", "C-2", "HUMAN_ATTESTATION_BINDING_MISMATCH:contract_id"),
            ("reviewed_diff_hash", "e" * 64, "HUMAN_ATTESTATION_BINDING_MISMATCH:reviewed_diff_hash"),
            ("review_scope", "other scope", "HUMAN_ATTESTATION_BINDING_MISMATCH:review_scope"),
            ("artifact_hash", "f" * 64, "HUMAN_ATTESTATION_ARTIFACT_HASH_MISMATCH"),
        ):
            mutated = {**attestation, field: value}
            self.assertIn(expected_error, validate_ai_artifact(provenance, mutated, binding, human_identity_verifier=verifier))
        self_review = {**attestation, "reviewer_id": "assistant"}
        self.assertIn("SELF_REVIEW_NOT_INDEPENDENT", validate_ai_artifact(provenance, self_review, binding, human_identity_verifier=verifier))
        unauthenticated = {**attestation, "authentication_ref": "auth://unverified"}
        self.assertIn("HUMAN_IDENTITY_UNVERIFIED", validate_ai_artifact(provenance, unauthenticated, binding, human_identity_verifier=verifier))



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


class NCGSConflictChangeDeviationTests(unittest.TestCase):
    def test_material_conflict_blocks_scope_and_requires_owner_resolution(self):
        conflict = {
            "conflict_id": "CF-1", "conflict_type": "REQUIREMENT_CONTRADICTION",
            "severity": "BLOCKING", "affected_requirement_refs": ["REQ-1", "REQ-2"],
            "affected_contract_ids": ["C-1"], "affected_scope": "subsystem-A",
            "material_impact": True, "scope_blocked": False, "status": "OPEN",
            "decision_owner": "owner", "detected_at": "2026-12-18T00:00:00Z",
            "required_evidence_refs": [],
        }
        errors = validate_conflict_record(conflict)
        self.assertIn("MATERIAL_CONFLICT_SCOPE_NOT_BLOCKED", errors)
        self.assertIn("BLOCKING_CONFLICT_SCOPE_NOT_BLOCKED", errors)
        conflict.update(scope_blocked=True, blocking_scope="subsystem-A")
        self.assertEqual(validate_conflict_record(conflict), [])
        conflict.update(
            status="RESOLVED", resolution="choose contract A",
            resolution_rationale="owner decision", resolution_decision_ref="DEC-1",
            resolved_by_role="ENGINEERING", resolved_at="2026-12-18T01:00:00Z",
            affected_revisions=["1.0"], traceability_update_refs=["TRACE-1"],
        )
        errors = validate_conflict_record(conflict, lambda item: True)
        self.assertIn("OWNER_CONTROLLED_CONFLICT_REQUIRES_OWNER_RESOLUTION", errors)

    def test_change_record_requires_transitive_impact_and_disposition(self):
        dependencies = [{
            "source_ref": "C-1", "target_ref": "REQ-1",
        }, {
            "source_ref": "REQ-1", "target_ref": "TEST-1",
        }]
        change = {
            "change_id": "CH-1", "requester": "owner", "affected_contract_ids": ["C-1"],
            "affected_requirement_ids": [], "reason": "clarify invariant",
            "source_evidence_refs": ["SRC-1"], "before_semantics": "old",
            "after_semantics": "new", "compatibility_impact": "none",
            "migration_impact": "none", "parent_child_impact": "none",
            "interface_impact": "none", "implementation_impact": "review",
            "test_impact": "update", "proof_impact": "review", "dataset_impact": "none",
            "release_impact": "next", "required_reviewers": ["auditor"],
            "approval_decision": "APPROVED", "approval_revision": "1.1",
            "decision_owner": "owner", "decision_owner_role": "OWNER", "decision_ref": "DEC-1",
            "verification_rollout_requirements": "rerun tests",
            "transitive_impact_set": ["C-1"],
            "impact_dispositions": [{"target_ref": "C-1", "status": "UPDATED"}],
            "status": "COMPLETED",
        }
        errors = validate_change_record(change, [], dependencies, lambda item: True)
        self.assertTrue(any("CHANGE_TRANSITIVE_IMPACT_MISSING" in x for x in errors))
        change["transitive_impact_set"] = ["C-1", "REQ-1", "TEST-1"]
        change["impact_dispositions"].extend([
            {"target_ref": "REQ-1", "status": "UPDATED"},
            {"target_ref": "TEST-1", "status": "AT_RISK"},
        ])
        errors = validate_change_record(change, [], dependencies, lambda item: True)
        self.assertIn("CHANGE_COMPLETED_WITH_AT_RISK_OR_BLOCKED_IMPACT", errors)
        change["impact_dispositions"][-1]["status"] = "UPDATED"
        self.assertEqual(validate_change_record(change, [], dependencies, lambda item: True), [])

    def test_deviation_rejects_nonwaivable_scope_and_expired_active_state(self):
        deviation = {
            "deviation_id": "DEV-1", "requirement_refs": ["REQ-1"], "scope": "one module",
            "reason": "temporary constraint", "supporting_evidence_refs": ["E-1"],
            "risk_impact": "low", "compensating_controls": ["manual review"],
            "owner": "owner", "approver": "owner",
            "start_date": "2026-12-01T00:00:00Z", "expires_at": "2026-12-10T00:00:00Z",
            "review_date": "2026-12-09T00:00:00Z", "affected_implementation_refs": ["I-1"],
            "affected_test_refs": ["T-1"], "affected_release_refs": ["R-1"],
            "closure_condition": "fix merged", "status": "ACTIVE",
            "waived_constraints": ["IP_INFRINGEMENT"], "owner_decision_ref": "DEC-1",
        }
        errors = validate_deviation_record(
            deviation, lambda item: True, datetime(2026, 12, 18, tzinfo=timezone.utc)
        )
        self.assertIn("NON_WAIVABLE_CONSTRAINT:IP_INFRINGEMENT", errors)
        self.assertIn("EXPIRED_DEVIATION_STILL_ACTIVE", errors)
        deviation["waived_constraints"] = []
        deviation["status"] = "PROPOSED"
        self.assertEqual(
            validate_deviation_record(
                deviation, None, datetime(2026, 12, 5, tzinfo=timezone.utc)
            ), []
        )

    def test_emergency_deviation_requires_narrow_risk_and_retrospective_review(self):
        deviation = {
            "deviation_id": "DEV-2", "requirement_refs": ["REQ-1"], "scope": "one release",
            "reason": "contain immediate risk", "supporting_evidence_refs": ["E-2"],
            "risk_impact": "security", "compensating_controls": ["isolation"],
            "owner": "owner", "approver": "owner",
            "start_date": "2026-12-18T00:00:00Z", "expires_at": "2026-12-19T00:00:00Z",
            "review_date": "2026-12-18T12:00:00Z", "affected_implementation_refs": ["I-1"],
            "affected_test_refs": ["T-1"], "affected_release_refs": ["R-1"],
            "closure_condition": "risk contained", "status": "PROPOSED",
            "emergency": True, "immediate_risk_type": "UNSPECIFIED",
        }
        errors = validate_deviation_record(deviation, None, datetime(2026, 12, 18, tzinfo=timezone.utc))
        self.assertIn("EMERGENCY_DEVIATION_RISK_TYPE_INVALID", errors)
        self.assertIn("EMERGENCY_DEVIATION_REQUIRES_RETROSPECTIVE_REVIEW", errors)


class NCGSTraceabilityAndIdentityTests(unittest.TestCase):
    def test_traceability_chain_reaches_owner_acceptance_without_invented_links(self):
        requirements = [{
            "requirement_id": "REQ-1", "source_ref": "SRC-1", "source_revision": "0.3.2",
            "owning_contract_id": "C-1", "owner_decision_ref": "DEC-1",
            "requirement_status": "APPROVED", "verification_method": "TEST",
        }]
        implementations = [{"implementation_id": "IMP-1", "requirement_ids": ["REQ-1"]}]
        tests = [{"test_id": "TEST-1", "requirement_ids": ["REQ-1"]}]
        evidence = [{"evidence_id": "E-1", "requirement_id": "REQ-1"}]
        deliveries = [{"delivery_id": "DEL-1", "requirement_ids": ["REQ-1"]}]
        acceptances = [{
            "acceptance_id": "ACC-1", "requirement_ids": ["REQ-1"],
            "actor": "OWNER", "decision_ref": "OWNER-DEC-1",
        }]
        chains, errors = validate_traceability_chain(
            requirements, implementations, tests, evidence, deliveries, acceptances,
            lambda item: True,
        )
        self.assertEqual(errors, [])
        self.assertEqual(chains[0]["status"], "COMPLETE")
        self.assertEqual(chains[0]["owner_acceptance_refs"], ["ACC-1"])

    def test_traceability_does_not_invent_missing_evidence_or_acceptance(self):
        requirements = [{
            "requirement_id": "REQ-1", "source_ref": "SRC-1",
            "owning_contract_id": "C-1", "requirement_status": "PROPOSED",
            "verification_method": "TEST",
        }]
        tests = [{"test_id": "TEST-1", "requirement_ids": ["REQ-1"]}]
        chains, errors = validate_traceability_chain(
            requirements, [], tests, [], [], [], None
        )
        self.assertIn("TRACEABILITY_LINK_MISSING:REQ-1:EVIDENCE", errors)
        self.assertEqual(chains[0]["status"], "INCOMPLETE")

    def test_contract_index_rejects_duplicate_revision_and_multiple_current(self):
        records = [
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
            {"contract_id": "C-1", "revision": "2.0", "is_current_revision": True},
        ]
        errors = validate_contract_index(records)
        self.assertIn("DUPLICATE_CONTRACT_REVISION:C-1:1.0", errors)
        self.assertIn("MULTIPLE_CURRENT_REVISIONS:C-1", errors)

    def test_contract_record_binds_spec_and_metadata_hashes(self):
        spec = b"# Contract\\n"
        record = {
            "record_type": "CONTRACT", "contract_id": "C-1", "title": "Contract",
            "subject_family": "governance", "refinement_level": "L0", "revision": "1.0",
            "initial_lifecycle_state": "DRAFT", "lifecycle_state": "DRAFT",
            "spec_hash": compute_spec_hash(spec), "meta_hash": "0" * 64,
            "owner": "owner", "approver": None, "canonical_repository": "repo",
            "canonical_path": "contracts/C-1.md", "parent_contract_ids": [],
            "child_contract_ids": [], "implementation_authorization_state": "NOT_AUTHORIZED",
            "verification_state": "NOT_EXECUTED", "integration_state": "NOT_STARTED",
            "delivery_state": "NOT_STARTED", "owner_acceptance_state": "NOT_REQUESTED",
            "open_conflicts": [], "deviations": [], "blockers": [], "transition_head": None,
        }
        record["meta_hash"] = compute_meta_hash(record)
        self.assertEqual(validate_contract_record(record, spec, [], None), [])
        record["spec_hash"] = "f" * 64
        self.assertIn("SPEC_HASH_MISMATCH", validate_contract_record(record, spec, [], None))

    def test_retroactive_current_revision_event_is_rejected(self):
        events = [{
            "event_id": "EVT-1", "revision": "2.0",
            "timestamp": "2026-12-01T00:00:00Z", "event_type": "approve",
        }]
        errors = validate_no_retroactive_approval(
            events, "2.0", "2026-12-10T00:00:00Z"
        )
        self.assertIn("RETROACTIVE_EVENT_BEFORE_REVISION:EVT-1", errors)

    def test_baseline_manifest_is_deterministic_and_validated(self):
        index = {"contracts": [{
            "contract_id": "C-1", "revision": "1.0", "lifecycle_state": "DRAFT",
            "spec_hash": "a" * 64, "meta_hash": "b" * 64, "transition_head": None,
        }]}
        first = build_baseline_manifest("BASE-1", index, [], "VALID", "2026-12-18T00:00:00Z")
        second = build_baseline_manifest("BASE-1", index, [], "VALID", "2026-12-19T00:00:00Z")
        self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])
        self.assertEqual(validate_baseline_manifest(first, index), [])
        corrupted = dict(first)
        corrupted["manifest_sha256"] = "f" * 64
        self.assertIn("BASELINE_MANIFEST_MISMATCH:manifest_sha256", validate_baseline_manifest(corrupted, index))



class NCGSPackageValidationTests(unittest.TestCase):
    def _package(self):
        spec = b"# Contract\n"
        contract = {
            "record_type": "CONTRACT", "contract_id": "C-1", "title": "Contract",
            "subject_family": "governance", "refinement_level": "L0", "revision": "1.0",
            "initial_lifecycle_state": "DRAFT", "lifecycle_state": "DRAFT",
            "spec_hash": compute_spec_hash(spec), "meta_hash": "0" * 64,
            "owner": "owner", "approver": None, "canonical_repository": "repo",
            "canonical_path": "contracts/C-1.md", "parent_contract_ids": [],
            "child_contract_ids": [], "implementation_authorization_state": "NOT_AUTHORIZED",
            "verification_state": "NOT_EXECUTED", "integration_state": "NOT_STARTED",
            "delivery_state": "NOT_STARTED", "owner_acceptance_state": "NOT_REQUESTED",
            "open_conflicts": [], "deviations": [], "blockers": [], "transition_head": None,
        }
        contract["meta_hash"] = compute_meta_hash(contract)
        requirement = {
            "record_type": "REQUIREMENT", "requirement_id": "REQ-1",
            "source_ref": "SRC-1", "source_revision": "0.3.2",
            "owning_contract_id": "C-1", "owner_id": "owner",
            "owner_decision_ref": None, "normative_strength": "UNSPECIFIED",
            "requirement_status": "PROPOSED", "acceptance_condition": "not applicable",
            "verification_method": "NOT_APPLICABLE", "requirement_text_hash": "c" * 64,
        }
        return {"contracts": [contract], "requirements": [requirement],
                "lifecycle_events": [], "relationships": [], "dependencies": [],
                "conflicts": [], "changes": [], "deviations": [], "evidence_bundles": [],
                "revocations": [], "delegations": [], "human_review_attestations": [],
                "ai_artifacts": [], "implementations": [], "tests": [], "deliveries": [],
                "owner_acceptances": [], "baseline_manifest": None}, spec

    def test_valid_draft_package_passes_without_invented_authority(self):
        package, spec = self._package()
        schema = __import__("json").loads(
            (ROOT / "schemas" / "ncgs-contract-governance.schema.json").read_text(encoding="utf-8")
        )
        result = validate_ncgs_package(
            package, schema, {"C-1@1.0": spec}
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["failures"], [])
        self.assertEqual(result["blockers"], [])

    def test_package_with_transition_without_authority_verifier_is_blocked(self):
        package, spec = self._package()
        event = {
            "record_type": "LIFECYCLE_EVENT", "event_id": "EVT-1", "contract_id": "C-1",
            "revision": "1.0", "spec_hash": package["contracts"][0]["spec_hash"],
            "sequence": 1, "event_type": "submit_for_review", "actor": "ENGINEERING",
            "actor_id": "agent", "timestamp": "2026-12-18T00:00:00Z",
            "authority_ref": "DEL-1", "decision_refs": [], "evidence_refs": [],
            "from_state": "DRAFT", "to_state": "PROPOSED",
            "guards": {"required_sections_complete": True,
                       "unresolved_fields_explicitly_marked": True,
                       "spec_hash_computed": True},
            "previous_event_hash": None,
        }
        event["event_hash"] = compute_event_hash(event)
        package["lifecycle_events"] = [event]
        package["contracts"][0]["lifecycle_state"] = "PROPOSED"
        package["contracts"][0]["transition_head"] = event["event_hash"]
        package["contracts"][0]["meta_hash"] = compute_meta_hash(package["contracts"][0])
        schema = __import__("json").loads(
            (ROOT / "schemas" / "ncgs-contract-governance.schema.json").read_text(encoding="utf-8")
        )
        result = validate_ncgs_package(package, schema, {"C-1@1.0": spec})
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("AUTHORITY_VERIFIER_UNAVAILABLE" in x for x in result["blockers"]))




class NCGSRFC8785CorpusTests(unittest.TestCase):
    CORPUS_PATH = Path(__file__).resolve().parent / "rfc8785_vectors" / "official_corpus_v1.json"

    def test_upstream_reference_corpus(self):
        corpus = json.loads(self.CORPUS_PATH.read_text(encoding="utf-8"))
        self.assertEqual(corpus["source_commit_sha"], "32a48195b9b20fe67b1795e39e4509f14d860b45")
        self.assertEqual(corpus["license"], "Apache-2.0")
        self.assertEqual(len(corpus["cases"]), 6)
        for case in corpus["cases"]:
            with self.subTest(case=case["name"]):
                value = json.loads(case["input_json"])
                expected = case["expected_canonical_json"].encode("utf-8")
                self.assertEqual(jcs_bytes(value), expected)

    def test_rfc8785_appendix_b_binary64_vectors(self):
        vectors = (
            ("0000000000000000", "0"),
            ("8000000000000000", "0"),
            ("0000000000000001", "5e-324"),
            ("8000000000000001", "-5e-324"),
            ("7fefffffffffffff", "1.7976931348623157e+308"),
            ("ffefffffffffffff", "-1.7976931348623157e+308"),
            ("4340000000000000", "9007199254740992"),
            ("c340000000000000", "-9007199254740992"),
            ("4430000000000000", "295147905179352830000"),
            ("44b52d02c7e14af5", "9.999999999999997e+22"),
            ("44b52d02c7e14af6", "1e+23"),
            ("44b52d02c7e14af7", "1.0000000000000001e+23"),
            ("444b1ae4d6e2ef4e", "999999999999999700000"),
            ("444b1ae4d6e2ef4f", "999999999999999900000"),
            ("444b1ae4d6e2ef50", "1e+21"),
            ("3eb0c6f7a0b5ed8c", "9.999999999999997e-7"),
            ("3eb0c6f7a0b5ed8d", "0.000001"),
            ("41b3de4355555553", "333333333.3333332"),
            ("41b3de4355555554", "333333333.33333325"),
            ("41b3de4355555555", "333333333.3333333"),
            ("41b3de4355555556", "333333333.3333334"),
            ("41b3de4355555557", "333333333.33333343"),
            ("becbf647612f3696", "-0.0000033333333333333333"),
            ("43143ff3c1cb0959", "1424953923781206.2"),
        )
        for bits, expected in vectors:
            value = struct.unpack(">d", bytes.fromhex(bits))[0]
            with self.subTest(ieee754=bits):
                self.assertEqual(jcs_bytes(value).decode("utf-8"), expected)

    def test_rfc8785_rejects_non_json_numbers_and_unpaired_surrogates(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=repr(value)):
                with self.assertRaises(NCGSValidationError):
                    jcs_bytes(value)
        for value in ("\ud800", "\udfff", {"\ud800": "value"}, {"key": "\udfff"}):
            with self.subTest(value=repr(value)):
                with self.assertRaises(NCGSValidationError):
                    jcs_bytes(value)

    def test_1024_deterministic_binary64_values_match_ecmascript(self):
        self.assertIsNotNone(shutil.which("node"), "Node.js is required for the independent ECMAScript number oracle")
        rng = random.Random(0x8785)
        values = []
        while len(values) < 1024:
            bits = rng.getrandbits(64)
            value = struct.unpack(">d", bits.to_bytes(8, "big"))[0]
            if math.isfinite(value):
                values.append(value)
        payload = json.dumps(values, separators=(",", ":"), allow_nan=False)
        oracle = r'''
const fs = require("node:fs");
const values = JSON.parse(fs.readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify(values.map((value) => JSON.stringify(value))));
'''
        completed = subprocess.run(
            ["node", "-e", oracle],
            input=payload,
            text=True,
            capture_output=True,
            check=True,
            timeout=30,
        )
        expected = json.loads(completed.stdout)
        self.assertEqual(len(expected), 1024)
        for index, (value, canonical) in enumerate(zip(values, expected)):
            with self.subTest(index=index):
                self.assertEqual(jcs_bytes(value).decode("utf-8"), canonical)




if __name__ == "__main__":
    unittest.main()
