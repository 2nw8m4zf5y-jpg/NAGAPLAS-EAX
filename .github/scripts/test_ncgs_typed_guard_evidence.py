import hashlib
import json
import unittest

from jsonschema import Draft202012Validator

from ncgs_typed_guard_evidence_oracle import verify_typed_guard_evidence as _verify_typed_guard_evidence


def verify_typed_guard_evidence(event, expected_identity, required_kinds_by_event,
                                evidence_resolver, event_reference_fields=None,
                                conditional_guards=None, guard_context=None):
    return _verify_typed_guard_evidence(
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
        errors = _verify_typed_guard_evidence(event, IDENTITY, POLICY, resolver)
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
