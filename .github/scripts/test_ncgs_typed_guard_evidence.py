import hashlib
import os
import json
import unittest

from jsonschema import Draft202012Validator

from ncgs_typed_guard_evidence_oracle import (
    resolve_authenticated_guard_context as _resolve_authenticated_guard_context,
    verify_typed_guard_evidence as _verify_typed_guard_evidence,
    _verify_typed_guard_evidence_with_context as _verify_typed_guard_evidence_with_context,
)


def verify_typed_guard_evidence(event, expected_identity, required_kinds_by_event,
                                evidence_resolver, event_reference_fields=None,
                                conditional_guards=None, guard_context=None):
    return _verify_typed_guard_evidence_with_context(
        event, expected_identity, required_kinds_by_event, evidence_resolver,
        event_reference_fields, {} if conditional_guards is None else conditional_guards,
        guard_context,
    )

IDENTITY = {
    "contract_id": "NAGAPLAS-CGF-001",
    "contract_revision": "0.3.2",
    "spec_hash": "a" * 64,
}
POLICY = {
    "start_review": {"REVIEW_ASSIGNMENT": 1, "REVIEW_SCOPE": 1, "REVIEW_SLA": 1},
}


def record(kind, record_id, **overrides):
    value = {
        "record_id": record_id,
        "record_type": kind,
        **IDENTITY,
        "payload": {"fixture": True},
    }
    value.update(overrides)
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def event_with(records):
    refs = []
    resolver = {}
    for kind, ref, raw in records:
        refs.append({"kind": kind, "ref": ref, "sha256": hashlib.sha256(raw).hexdigest()})
        resolver[ref] = raw
    return {
        "event_type": "start_review",
        **IDENTITY,
        "guard_evidence_refs": refs,
    }, resolver


class TypedGuardEvidenceOracleTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            ("REVIEW_ASSIGNMENT", "assignment-1", record("REVIEW_ASSIGNMENT", "assignment-1")),
            ("REVIEW_SCOPE", "scope-1", record("REVIEW_SCOPE", "scope-1")),
            ("REVIEW_SLA", "sla-1", record("REVIEW_SLA", "sla-1")),
        ]

    def test_valid_typed_guard_references_resolve_and_bind_exact_bytes(self):
        event, resolver = event_with(self.records)
        self.assertEqual(verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver), ())

    def test_boolean_assertions_without_typed_references_do_not_satisfy_guards(self):
        event = {"event_type": "start_review", **IDENTITY,
                 "reviewers_assigned": True, "scope_recorded": True, "sla_recorded": True}
        errors = verify_typed_guard_evidence(event, IDENTITY, POLICY, {})
        self.assertIn("GUARD_EVIDENCE_REFS_REQUIRED", errors)
        self.assertIn("REQUIRED_GUARD_EVIDENCE_MISSING:REVIEW_ASSIGNMENT", errors)
        self.assertIn("REQUIRED_GUARD_EVIDENCE_MISSING:REVIEW_SCOPE", errors)
        self.assertIn("REQUIRED_GUARD_EVIDENCE_MISSING:REVIEW_SLA", errors)

    def test_unresolved_reference_is_rejected(self):
        event, resolver = event_with(self.records)
        resolver.pop("scope-1")
        self.assertTrue(any("REFERENCE_UNRESOLVED" in e for e in
                            verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver)))

    def test_raw_bytes_digest_mismatch_is_rejected(self):
        event, resolver = event_with(self.records)
        event["guard_evidence_refs"][0]["sha256"] = "0" * 64
        self.assertTrue(any("RAW_BYTES_SHA256_MISMATCH" in e for e in
                            verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver)))

    def test_record_type_must_match_declared_kind(self):
        wrong = record("REVIEW_SCOPE", "assignment-1")
        event, resolver = event_with([
            ("REVIEW_ASSIGNMENT", "assignment-1", wrong),
            *self.records[1:],
        ])
        self.assertTrue(any("RECORD_TYPE_MISMATCH" in e for e in
                            verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver)))

    def test_record_identity_must_match_exact_contract_revision_and_spec(self):
        wrong = record("REVIEW_SCOPE", "scope-1", contract_revision="0.3.1")
        event, resolver = event_with([
            self.records[0],
            ("REVIEW_SCOPE", "scope-1", wrong),
            self.records[2],
        ])
        self.assertTrue(any("RECORD_CONTRACT_REVISION_MISMATCH" in e for e in
                            verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver)))

    def test_duplicate_reference_id_is_rejected(self):
        event, resolver = event_with(self.records)
        event["guard_evidence_refs"].append(dict(event["guard_evidence_refs"][0]))
        self.assertTrue(any("DUPLICATE_REFERENCE_ID" in e for e in
                            verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver)))

    def test_duplicate_json_properties_in_evidence_are_rejected(self):
        raw = b'{"record_id":"assignment-1","record_id":"shadow","record_type":"REVIEW_ASSIGNMENT","contract_id":"NAGAPLAS-CGF-001","contract_revision":"0.3.2","spec_hash":"' + b"a" * 64 + b'"}'
        event, resolver = event_with([
            ("REVIEW_ASSIGNMENT", "assignment-1", raw),
            *self.records[1:],
        ])
        self.assertTrue(any("EVIDENCE_JSON_INVALID" in e for e in
                            verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver)))

    def test_non_finite_evidence_json_is_rejected(self):
        raw = record("REVIEW_ASSIGNMENT", "assignment-1")[:-1] + b',"value":NaN}'
        event, resolver = event_with([
            ("REVIEW_ASSIGNMENT", "assignment-1", raw),
            *self.records[1:],
        ])
        self.assertTrue(any("EVIDENCE_JSON_INVALID" in e for e in
                            verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver)))

    def test_unknown_event_policy_fails_closed(self):
        event, resolver = event_with(self.records)
        event["event_type"] = "activate"
        self.assertIn("GUARD_EVIDENCE_POLICY_MISSING",
                      verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver))

    def test_unexpected_guard_kind_is_rejected(self):
        event, resolver = event_with(self.records)
        event["guard_evidence_refs"][0]["kind"] = "UNKNOWN_GUARD"
        self.assertTrue(any("KIND_NOT_ALLOWED_FOR_EVENT" in e for e in
                            verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver)))

    def test_missing_expected_contract_identity_fails_closed(self):
        event, resolver = event_with(self.records)
        self.assertIn("EXPECTED_IDENTITY_SPEC_HASH_REQUIRED",
                      verify_typed_guard_evidence(event, {"contract_id": IDENTITY["contract_id"],
                                                          "contract_revision": IDENTITY["contract_revision"]},
                                                  POLICY, resolver))

    def test_owner_decision_event_field_must_bind_to_resolved_typed_reference(self):
        owner = record("OWNER_DECISION", "decision-1")
        event, resolver = event_with([("OWNER_DECISION", "decision-1", owner)])
        event["event_type"] = "approve"
        event["owner_decision_ref"] = "decision-1"
        policy = {"approve": {"OWNER_DECISION": 1}}
        fields = {"approve": {"owner_decision_ref": "OWNER_DECISION"}}
        self.assertEqual(verify_typed_guard_evidence(event, IDENTITY, policy, resolver, fields), ())
        event["owner_decision_ref"] = "different-decision"
        self.assertIn("EVENT_REFERENCE_FIELD_NOT_BOUND:owner_decision_ref",
                      verify_typed_guard_evidence(event, IDENTITY, policy, resolver, fields))

    def test_event_reference_field_cannot_be_omitted_when_policy_binds_it(self):
        owner = record("OWNER_DECISION", "decision-1")
        event, resolver = event_with([("OWNER_DECISION", "decision-1", owner)])
        event["event_type"] = "approve"
        policy = {"approve": {"OWNER_DECISION": 1}}
        fields = {"approve": {"owner_decision_ref": "OWNER_DECISION"}}
        self.assertIn("EVENT_REFERENCE_FIELD_MISSING:owner_decision_ref",
                      verify_typed_guard_evidence(event, IDENTITY, policy, resolver, fields))

    def test_candidate_policy_defines_guard_kinds_for_all_lifecycle_events(self):
        from pathlib import Path
        policy_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        self.assertEqual(policy["status"], "PROPOSED_CANDIDATE_NOT_NORMATIVE")
        required = policy["required_kinds_by_event"]
        for event_type in (
            "INITIALIZE", "submit_for_review", "start_review", "approve", "reject",
            "return_for_revision", "escalate_timeout", "reopen_for_revision",
            "activate", "withdraw", "deprecate", "supersede", "reinstate",
            "TRANSITION_REJECTED",
        ):
            self.assertTrue(required[event_type], event_type)
        self.assertEqual(policy["event_reference_fields"]["approve"]["owner_decision_ref"],
                         "OWNER_DECISION")
        self.assertIn("HUMAN_ATTESTATION", policy["conditional_guards"]["approve"][0]["require"])

    def test_policy_file_drives_typed_start_review_evidence_resolution(self):
        from pathlib import Path
        policy_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        event, resolver = event_with(self.records)
        self.assertEqual(
            verify_typed_guard_evidence(
                event, IDENTITY, policy["required_kinds_by_event"], resolver,
                policy["event_reference_fields"], policy["conditional_guards"],
                {"author_type": "HUMAN"},
            ),
            (),
        )

    def test_missing_conditional_guard_policy_fails_closed(self):
        event, resolver = event_with(self.records)
        errors = _verify_typed_guard_evidence_with_context(event, IDENTITY, POLICY, resolver, None, None, None)
        self.assertIn("CONDITIONAL_GUARD_POLICY_REQUIRED", errors)

    def test_conditional_guards_require_human_attestation_for_ai_authored_contract(self):
        from pathlib import Path
        policy_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        records = [
            ("OWNER_DECISION", "decision-approve", record("OWNER_DECISION", "decision-approve")),
            ("REVIEW_COMPLETION", "review-complete", record("REVIEW_COMPLETION", "review-complete")),
            ("CONFLICT_SNAPSHOT", "conflicts-clear", record("CONFLICT_SNAPSHOT", "conflicts-clear")),
        ]
        event, resolver = event_with(records)
        event.update(event_type="approve", owner_decision_ref="decision-approve")
        errors = verify_typed_guard_evidence(
            event, IDENTITY, policy["required_kinds_by_event"], resolver,
            policy["event_reference_fields"], policy["conditional_guards"],
            {"author_type": "AI"},
        )
        self.assertIn("REQUIRED_GUARD_EVIDENCE_MISSING:HUMAN_ATTESTATION", errors)
        attestation = record("HUMAN_ATTESTATION", "attestation-1")
        event["guard_evidence_refs"].append({
            "kind": "HUMAN_ATTESTATION", "ref": "attestation-1",
            "sha256": hashlib.sha256(attestation).hexdigest(),
        })
        resolver["attestation-1"] = attestation
        self.assertEqual(
            verify_typed_guard_evidence(
                event, IDENTITY, policy["required_kinds_by_event"], resolver,
                policy["event_reference_fields"], policy["conditional_guards"],
                {"author_type": "AI"},
            ),
            (),
        )

    def test_conditional_approve_requires_human_attestation_for_mixed_authored_contract(self):
        from pathlib import Path
        policy_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        records = [
            ("OWNER_DECISION", "decision-approve-mixed", record("OWNER_DECISION", "decision-approve-mixed")),
            ("REVIEW_COMPLETION", "review-complete-mixed", record("REVIEW_COMPLETION", "review-complete-mixed")),
            ("CONFLICT_SNAPSHOT", "conflicts-clear-mixed", record("CONFLICT_SNAPSHOT", "conflicts-clear-mixed")),
        ]
        event, resolver = event_with(records)
        event.update(event_type="approve", owner_decision_ref="decision-approve-mixed")
        errors = verify_typed_guard_evidence(
            event, IDENTITY, policy["required_kinds_by_event"], resolver,
            policy["event_reference_fields"], policy["conditional_guards"],
            {"author_type": "MIXED"},
        )
        self.assertIn("REQUIRED_GUARD_EVIDENCE_MISSING:HUMAN_ATTESTATION", errors)

    def test_conditional_withdraw_requires_impact_for_active_contract(self):
        from pathlib import Path
        policy_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        decision = record("OWNER_DECISION", "decision-withdraw")
        event, resolver = event_with([("OWNER_DECISION", "decision-withdraw", decision)])
        event.update(event_type="withdraw", from_state="ACTIVE",
                     owner_decision_ref="decision-withdraw")
        errors = verify_typed_guard_evidence(
            event, IDENTITY, policy["required_kinds_by_event"], resolver,
            policy["event_reference_fields"], policy["conditional_guards"], {},
        )
        self.assertIn("REQUIRED_GUARD_EVIDENCE_MISSING:WITHDRAWAL_IMPACT", errors)
        impact = record("WITHDRAWAL_IMPACT", "impact-1")
        event["guard_evidence_refs"].append({
            "kind": "WITHDRAWAL_IMPACT", "ref": "impact-1",
            "sha256": hashlib.sha256(impact).hexdigest(),
        })
        resolver["impact-1"] = impact
        self.assertEqual(
            verify_typed_guard_evidence(
                event, IDENTITY, policy["required_kinds_by_event"], resolver,
                policy["event_reference_fields"], policy["conditional_guards"], {},
            ),
            (),
        )

    def test_human_author_does_not_trigger_conditional_attestation(self):
        from pathlib import Path
        policy_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        records = [
            ("OWNER_DECISION", "decision-approve-human", record("OWNER_DECISION", "decision-approve-human")),
            ("REVIEW_COMPLETION", "review-complete-human", record("REVIEW_COMPLETION", "review-complete-human")),
            ("CONFLICT_SNAPSHOT", "conflicts-clear-human", record("CONFLICT_SNAPSHOT", "conflicts-clear-human")),
        ]
        event, resolver = event_with(records)
        event.update(event_type="approve", actor_type="AI",
                     owner_decision_ref="decision-approve-human")
        self.assertEqual(
            verify_typed_guard_evidence(
                event, IDENTITY, policy["required_kinds_by_event"], resolver,
                policy["event_reference_fields"], policy["conditional_guards"],
                {"author_type": "HUMAN"},
            ),
            (),
        )

    def test_withdrawal_outside_guarded_states_does_not_require_impact(self):
        from pathlib import Path
        policy_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        decision = record("OWNER_DECISION", "decision-withdraw-rejected")
        event, resolver = event_with([("OWNER_DECISION", "decision-withdraw-rejected", decision)])
        event.update(event_type="withdraw", from_state="REJECTED",
                     owner_decision_ref="decision-withdraw-rejected")
        self.assertEqual(
            verify_typed_guard_evidence(
                event, IDENTITY, policy["required_kinds_by_event"], resolver,
                policy["event_reference_fields"], policy["conditional_guards"], {},
            ),
            (),
        )

    def test_conditional_guard_fails_closed_when_author_type_context_is_missing(self):
        from pathlib import Path
        policy_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        records = [
            ("OWNER_DECISION", "decision-approve", record("OWNER_DECISION", "decision-approve")),
            ("REVIEW_COMPLETION", "review-complete", record("REVIEW_COMPLETION", "review-complete")),
            ("CONFLICT_SNAPSHOT", "conflicts-clear", record("CONFLICT_SNAPSHOT", "conflicts-clear")),
        ]
        event, resolver = event_with(records)
        event.update(event_type="approve", owner_decision_ref="decision-approve")
        self.assertIn(
            "CONDITIONAL_GUARD_CONTEXT_MISSING:author_type",
            verify_typed_guard_evidence(
                event, IDENTITY, policy["required_kinds_by_event"], resolver,
                policy["event_reference_fields"], policy["conditional_guards"], {},
            ),
        )

    def test_unknown_author_type_context_fails_closed(self):
        from pathlib import Path
        policy_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        records = [
            ("OWNER_DECISION", "decision-approve", record("OWNER_DECISION", "decision-approve")),
            ("REVIEW_COMPLETION", "review-complete", record("REVIEW_COMPLETION", "review-complete")),
            ("CONFLICT_SNAPSHOT", "conflicts-clear", record("CONFLICT_SNAPSHOT", "conflicts-clear")),
        ]
        event, resolver = event_with(records)
        event.update(event_type="approve", owner_decision_ref="decision-approve")
        self.assertIn(
            "CONDITIONAL_GUARD_CONTEXT_VALUE_INVALID:author_type",
            verify_typed_guard_evidence(
                event, IDENTITY, policy["required_kinds_by_event"], resolver,
                policy["event_reference_fields"], policy["conditional_guards"],
                {"author_type": "ROBOT"},
            ),
        )

    def test_invalid_conditional_guard_policy_fails_closed(self):
        event, resolver = event_with(self.records)
        event["event_type"] = "approve"
        invalid = {"approve": [{"when": {"author_type": "AI"},
                                "require": ["HUMAN_ATTESTATION"]}]}
        self.assertIn(
            "CONDITIONAL_GUARD[0]:CONDITION_INVALID",
            verify_typed_guard_evidence(
                event, IDENTITY, {"approve": {}}, resolver, {},
                invalid, {"author_type": "AI"},
            ),
        )

    def test_candidate_reference_schema_rejects_unknown_fields_and_bad_hashes(self):
        from pathlib import Path
        schema_path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "typed-lifecycle-guard-evidence-ref.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        self.assertTrue(validator.is_valid({"kind":"REVIEW_SCOPE","ref":"scope-1","sha256":"a"*64}))
        self.assertFalse(validator.is_valid({"kind":"REVIEW_SCOPE","ref":"scope-1","sha256":"bad","extra":True}))


if __name__ == "__main__":
    unittest.main(verbosity=2)


class AuthenticatedGuardContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pathlib import Path
        root = Path(__file__).resolve().parents[2]
        cls.metadata_schema = json.loads(
            (root / "docs" / "ncgs" / "source" / "schemas" / "contract-record.schema.json").read_text(encoding="utf-8")
        )
        cls.event_schema = json.loads(
            (root / "docs" / "ncgs" / "candidate" / "contract-transition-event-guard-evidence-candidate.schema.json").read_text(encoding="utf-8")
        )
        cls.policy = json.loads(
            (root / "docs" / "ncgs" / "candidate" / "lifecycle-guard-evidence-policy-candidate.json").read_text(encoding="utf-8")
        )

    def make_records(self, author_type="AI", event_type="approve",
                     from_state="IN_REVIEW", to_state="APPROVED",
                     event_id="event-approve", metadata_state=None):
        import rfc8785
        metadata = {
            "schema_version": "1.0.0",
            "contract_id": IDENTITY["contract_id"],
            "title": "NCGS fixture",
            "revision": IDENTITY["contract_revision"],
            "spec_hash": IDENTITY["spec_hash"],
            "meta_hash": "0" * 64,
            "subject_family": "GOVERNANCE",
            "refinement_level": "L0_GOVERNANCE",
            "lifecycle_state": metadata_state or to_state,
            "canonical_location": "contracts/NCGS/NCGS.md",
            "owner": "owner",
            "author_type": author_type,
            "actor_id": "metadata-writer",
            "current_transition_event_id": event_id,
            "lifecycle_event_refs": ["event-init", event_id],
            "implementation_state": "NOT_STARTED",
            "verification_state": "NOT_EXECUTED",
            "integration_state": "NOT_ASSESSED",
            "delivery_state": "NOT_DELIVERED",
            "acceptance_state": "PENDING",
        }
        if author_type in {"AI", "MIXED"}:
            metadata["ai_provenance"] = {
                "provider": "fixture",
                "model_version": "1",
                "prompt_hash": "1" * 64,
                "tool_calls": [],
            }
            if metadata["lifecycle_state"] in {"APPROVED", "ACTIVE"}:
                metadata["human_review_attestation_ref"] = "attestation-1"
        metadata["meta_hash"] = hashlib.sha256(
            rfc8785.dumps({k: v for k, v in metadata.items() if k != "meta_hash"})
        ).hexdigest()
        event = {
            "event_id": event_id,
            "contract_id": IDENTITY["contract_id"],
            "contract_revision": IDENTITY["contract_revision"],
            "spec_hash": IDENTITY["spec_hash"],
            "sequence": 2,
            "from_state": from_state,
            "event_type": event_type,
            "to_state": to_state,
            "actor_id": "owner-1",
            "actor_type": "HUMAN",
            "occurred_at": "2026-12-14T20:00:00Z",
            "previous_event_hash": "b" * 64,
            "event_hash": "0" * 64,
        }
        if event_type in {"approve", "reject", "reopen_for_revision", "withdraw", "reinstate"}:
            event["owner_decision_ref"] = "decision-1"
        event["event_hash"] = hashlib.sha256(
            rfc8785.dumps({k: v for k, v in event.items() if k != "event_hash"})
        ).hexdigest()
        return (
            metadata, event,
            json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode(),
            json.dumps(event, sort_keys=True, separators=(",", ":")).encode(),
        )

    def resolve(self, metadata_raw, event_raw, meta_hash, event_hash, identity=None):
        return _resolve_authenticated_guard_context(
            metadata_raw, event_raw, IDENTITY if identity is None else identity,
            meta_hash, event_hash, self.metadata_schema, self.event_schema,
        )

    def test_exact_pinned_metadata_and_event_derive_context(self):
        metadata, event, metadata_raw, event_raw = self.make_records()
        errors, resolved_event, context = self.resolve(
            metadata_raw, event_raw, metadata["meta_hash"], event["event_hash"]
        )
        self.assertEqual(errors, ())
        self.assertEqual(resolved_event["event_id"], "event-approve")
        self.assertEqual(context, {"author_type": "AI", "from_state": "IN_REVIEW"})

    def test_missing_trusted_metadata_pin_fails_closed(self):
        metadata, event, metadata_raw, event_raw = self.make_records()
        errors, resolved_event, context = self.resolve(
            metadata_raw, event_raw, None, event["event_hash"]
        )
        self.assertIn("TRUSTED_META_HASH_REQUIRED", errors)
        self.assertIsNone(resolved_event)
        self.assertIsNone(context)

    def test_missing_trusted_event_pin_fails_closed(self):
        metadata, event, metadata_raw, event_raw = self.make_records()
        errors, _, _ = self.resolve(metadata_raw, event_raw, metadata["meta_hash"], None)
        self.assertIn("TRUSTED_EVENT_HASH_REQUIRED", errors)

    def test_forged_author_type_fails_against_independent_metadata_pin(self):
        metadata, event, _, event_raw = self.make_records(author_type="AI")
        forged = dict(metadata, author_type="HUMAN")
        import rfc8785
        forged["meta_hash"] = hashlib.sha256(
            rfc8785.dumps({k: v for k, v in forged.items() if k != "meta_hash"})
        ).hexdigest()
        forged_raw = json.dumps(forged, sort_keys=True, separators=(",", ":")).encode()
        errors, _, _ = self.resolve(
            forged_raw, event_raw, metadata["meta_hash"], event["event_hash"]
        )
        self.assertIn("METADATA_TRUSTED_PIN_MISMATCH", errors)

    def test_forged_event_from_state_fails_against_independent_event_pin(self):
        metadata, event, metadata_raw, _ = self.make_records()
        forged = dict(event, from_state="DRAFT")
        import rfc8785
        forged["event_hash"] = hashlib.sha256(
            rfc8785.dumps({k: v for k, v in forged.items() if k != "event_hash"})
        ).hexdigest()
        forged_raw = json.dumps(forged, sort_keys=True, separators=(",", ":")).encode()
        errors, _, _ = self.resolve(
            metadata_raw, forged_raw, metadata["meta_hash"], event["event_hash"]
        )
        self.assertIn("EVENT_TRUSTED_PIN_MISMATCH", errors)

    def test_event_must_be_the_metadata_current_transition(self):
        metadata, event, _, event_raw = self.make_records()
        metadata["current_transition_event_id"] = "different-event"
        import rfc8785
        metadata["meta_hash"] = hashlib.sha256(
            rfc8785.dumps({k: v for k, v in metadata.items() if k != "meta_hash"})
        ).hexdigest()
        raw = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode()
        errors, _, _ = self.resolve(raw, event_raw, metadata["meta_hash"], event["event_hash"])
        self.assertIn("METADATA_CURRENT_EVENT_ID_MISMATCH", errors)

    def test_event_must_be_referenced_by_metadata_projection(self):
        metadata, event, _, event_raw = self.make_records()
        metadata["lifecycle_event_refs"] = ["event-init"]
        import rfc8785
        metadata["meta_hash"] = hashlib.sha256(
            rfc8785.dumps({k: v for k, v in metadata.items() if k != "meta_hash"})
        ).hexdigest()
        raw = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode()
        errors, _, _ = self.resolve(raw, event_raw, metadata["meta_hash"], event["event_hash"])
        self.assertIn("METADATA_EVENT_REFERENCE_NOT_UNIQUE", errors)

    def test_metadata_state_must_match_event_projection(self):
        metadata, event, _, event_raw = self.make_records(metadata_state="IN_REVIEW")
        raw = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode()
        errors, _, _ = self.resolve(raw, event_raw, metadata["meta_hash"], event["event_hash"])
        self.assertIn("METADATA_EVENT_STATE_PROJECTION_MISMATCH", errors)

    def test_contract_identity_must_match_on_both_records(self):
        metadata, event, metadata_raw, event_raw = self.make_records()
        wrong_identity = dict(IDENTITY, contract_revision="0.3.1")
        errors, _, _ = self.resolve(
            metadata_raw, event_raw, metadata["meta_hash"], event["event_hash"], wrong_identity
        )
        self.assertIn("METADATA_REVISION_MISMATCH", errors)
        self.assertIn("EVENT_CONTRACT_REVISION_MISMATCH", errors)

    def test_public_verifier_uses_authenticated_context_and_requires_attestation(self):
        metadata, event, metadata_raw, event_raw = self.make_records()
        evidence = [
            ("OWNER_DECISION", "decision-1", record("OWNER_DECISION", "decision-1")),
            ("REVIEW_COMPLETION", "review-1", record("REVIEW_COMPLETION", "review-1")),
            ("CONFLICT_SNAPSHOT", "conflicts-1", record("CONFLICT_SNAPSHOT", "conflicts-1")),
        ]
        refs = []
        resolver = {}
        for kind, ref, raw in evidence:
            refs.append({"kind": kind, "ref": ref, "sha256": hashlib.sha256(raw).hexdigest()})
            resolver[ref] = raw
        event["guard_evidence_refs"] = refs
        import rfc8785
        event["event_hash"] = hashlib.sha256(
            rfc8785.dumps({k: v for k, v in event.items() if k != "event_hash"})
        ).hexdigest()
        event_raw = json.dumps(event, sort_keys=True, separators=(",", ":")).encode()
        errors = _verify_typed_guard_evidence(
            metadata_raw, event_raw, IDENTITY, metadata["meta_hash"], event["event_hash"],
            self.metadata_schema, self.event_schema,
            self.policy["required_kinds_by_event"], resolver,
            self.policy["event_reference_fields"], self.policy["conditional_guards"],
        )
        self.assertIn("REQUIRED_GUARD_EVIDENCE_MISSING:HUMAN_ATTESTATION", errors)
        attestation = record("HUMAN_ATTESTATION", "attestation-1")
        resolver["attestation-1"] = attestation
        event["guard_evidence_refs"].append({
            "kind": "HUMAN_ATTESTATION", "ref": "attestation-1",
            "sha256": hashlib.sha256(attestation).hexdigest(),
        })
        event["event_hash"] = hashlib.sha256(
            rfc8785.dumps({k: v for k, v in event.items() if k != "event_hash"})
        ).hexdigest()
        event_raw = json.dumps(event, sort_keys=True, separators=(",", ":")).encode()
        errors = _verify_typed_guard_evidence(
            metadata_raw, event_raw, IDENTITY, metadata["meta_hash"], event["event_hash"],
            self.metadata_schema, self.event_schema,
            self.policy["required_kinds_by_event"], resolver,
            self.policy["event_reference_fields"], self.policy["conditional_guards"],
        )
        self.assertEqual(errors, ())

    def test_automation_author_type_is_valid_context_but_does_not_trigger_ai_attestation(self):
        records = [
            ("OWNER_DECISION", "decision-1", record("OWNER_DECISION", "decision-1")),
        ]
        event, resolver = event_with(records)
        event.update(event_type="approve", owner_decision_ref="decision-1")
        errors = _verify_typed_guard_evidence_with_context(
            event, IDENTITY, {"approve": {}}, resolver, {},
            {"approve": [{"when": {"author_type": ["AI", "MIXED"]},
                          "require": ["HUMAN_ATTESTATION"]}]},
            {"author_type": "AUTOMATION"},
        )
        self.assertNotIn("CONDITIONAL_GUARD_CONTEXT_VALUE_INVALID:author_type", errors)

    def test_duplicate_json_property_in_metadata_is_rejected(self):
        metadata, event, _, event_raw = self.make_records()
        duplicate = b'{"contract_id":"first","contract_id":"shadow"}'
        errors, _, _ = self.resolve(duplicate, event_raw, metadata["meta_hash"], event["event_hash"])
        self.assertTrue(any(error.startswith("METADATA_RECORD_INVALID:") for error in errors))

    def test_duplicate_json_property_in_event_is_rejected(self):
        metadata, event, metadata_raw, _ = self.make_records()
        duplicate = b'{"event_id":"first","event_id":"shadow"}'
        errors, _, _ = self.resolve(metadata_raw, duplicate, metadata["meta_hash"], event["event_hash"])
        self.assertTrue(any(error.startswith("EVENT_RECORD_INVALID:") for error in errors))




    @unittest.skipUnless(os.getenv("NCGS_LIVE_GITHUB_RESOLVER") == "1" and
                         (os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")),
                         "live guard-context pin integration requires read-only workflow token")
    def test_live_exact_pin_resolver_feeds_authenticated_guard_context_and_typed_policy(self):
        from ncgs_github_exact_pin_resolver import GitHubExactPinResolver
        repo = "https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX"
        commit = "cbcfe9a1ea94942fda8f8e05c5c9301403479b14"
        pins = {
            "metadata_schema": (
                "docs/ncgs/source/schemas/contract-record.schema.json",
                "f8fdae16428374bb006444b9537bc4e94320e443",
            ),
            "event_schema": (
                "docs/ncgs/candidate/contract-transition-event-guard-evidence-candidate.schema.json",
                "4233578cc3257098b3790db749eb00b00066db08",
            ),
            "guard_policy": (
                "docs/ncgs/candidate/lifecycle-guard-evidence-policy-candidate.json",
                "064837bf2892fd5d425fa73816c90948675938cd",
            ),
        }
        fetch = GitHubExactPinResolver()
        resolved = {}
        for name, (path, expected_blob_sha) in pins.items():
            raw = fetch(repo, commit, path)
            self.assertIsInstance(raw, bytes, name)
            actual_blob_sha = hashlib.sha1(
                b"blob " + str(len(raw)).encode("ascii") + b"\\x00" + raw
            ).hexdigest()
            self.assertEqual(actual_blob_sha, expected_blob_sha, name)
            resolved[name] = json.loads(raw.decode("utf-8"))

        metadata, event, _, _ = self.make_records(author_type="AI", event_type="approve")
        evidence_records = [
            ("OWNER_DECISION", "decision-1", record("OWNER_DECISION", "decision-1")),
            ("REVIEW_COMPLETION", "review-complete-1", record("REVIEW_COMPLETION", "review-complete-1")),
            ("CONFLICT_SNAPSHOT", "conflict-snapshot-1", record("CONFLICT_SNAPSHOT", "conflict-snapshot-1")),
            ("HUMAN_ATTESTATION", "attestation-1", record("HUMAN_ATTESTATION", "attestation-1")),
        ]
        evidence_resolver = {}
        event["guard_evidence_refs"] = []
        for kind, ref, raw in evidence_records:
            evidence_resolver[ref] = raw
            event["guard_evidence_refs"].append({
                "kind": kind, "ref": ref, "sha256": hashlib.sha256(raw).hexdigest()
            })
        import rfc8785
        event["event_hash"] = hashlib.sha256(
            rfc8785.dumps({key: value for key, value in event.items() if key != "event_hash"})
        ).hexdigest()
        metadata_raw = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode("utf-8")
        event_raw = json.dumps(event, sort_keys=True, separators=(",", ":")).encode("utf-8")
        errors, resolved_event, guard_context = _resolve_authenticated_guard_context(
            metadata_raw, event_raw, IDENTITY, metadata["meta_hash"], event["event_hash"],
            resolved["metadata_schema"], resolved["event_schema"],
        )
        self.assertEqual(errors, ())
        self.assertEqual(guard_context, {"author_type": "AI", "from_state": "IN_REVIEW"})
        self.assertEqual(
            _verify_typed_guard_evidence_with_context(
                resolved_event, IDENTITY, resolved["guard_policy"]["required_kinds_by_event"],
                evidence_resolver, resolved["guard_policy"]["event_reference_fields"],
                resolved["guard_policy"]["conditional_guards"], guard_context,
            ),
            (),
        )
