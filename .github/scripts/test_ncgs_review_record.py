from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from ncgs_review_record_oracle import validate_review_record, validate_review_transition


ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "docs/ncgs/candidate/review-record-candidate.schema.json").read_text(encoding="utf-8"))


def base_record(**overrides):
    record = {
        "schema_version": "1.0.0",
        "review_id": "NCGS-REV-001",
        "record_ref": "review://NCGS-REV-001/1",
        "record_revision": 1,
        "previous_record_ref": None,
        "contract_id": "NAGAPLAS-CGF-001",
        "contract_revision": "0.3.2",
        "spec_hash": "a" * 64,
        "review_scope": {
            "scope_id": "scope-full",
            "description": "Review of the identified NCGS revision",
            "requirement_ids": ["NCGS-CGF-REQ-001"],
            "artifact_refs": ["artifact://ncgs/rev0.3.2"],
        },
        "review_sla": {
            "sla_ref": "sla://ncgs/review-001",
            "due_at": "2026-12-20T12:00:00Z",
            "escalation_target_ref": "owner://ncgs",
        },
        "review_status": "DRAFT",
        "created_at": "2026-12-16T00:00:00Z",
        "updated_at": "2026-12-16T00:00:00Z",
        "record_author_id": "author-1",
        "author_type": "HUMAN",
        "reviewer_assignments": [],
        "reviewer_attestation_refs": [],
        "findings": [],
        "recommendations": [],
        "owner_decision_refs": [],
        "corrections": [],
        "closure_basis_refs": [],
    }
    record.update(overrides)
    return record


def reviewer_assignment(role="INDEPENDENT"):
    return {
        "assignment_id": "assignment-1",
        "reviewer_id": "reviewer-1",
        "review_role": role,
        "assigned_scope": "FULL_CONTRACT",
        "assigned_at": "2026-12-16T00:05:00Z",
        "reviewer_authority_ref": "authority://reviewer-1",
    }


def finding(status="OPEN"):
    return {
        "finding_id": "F-001",
        "severity": "MAJOR",
        "source_requirement_ids": ["NCGS-CGF-REQ-001"],
        "description": "A bounded review finding",
        "status": status,
        "evidence_refs": ["evidence://E-001"],
    }


def recommendation():
    return {
        "recommendation_id": "REC-001",
        "finding_ids": ["F-001"],
        "description": "Correct the identified issue",
        "proposed_action": "Prepare a bounded correction",
    }


def correction(verified=False):
    return {
        "correction_id": "COR-001",
        "finding_id": "F-001",
        "change_ref": "change://CHG-001",
        "artifact_ref": "artifact://correction/1",
        "implementation_sha": "b" * 40,
        "verification_refs": ["evidence://verify-001"] if verified else [],
    }


def next_revision(previous, status, **changes):
    current = copy.deepcopy(previous)
    current["record_revision"] = previous["record_revision"] + 1
    current["previous_record_ref"] = previous["record_ref"]
    current["record_ref"] = f"review://{previous['review_id']}/{current['record_revision']}"
    current["review_status"] = status
    current["updated_at"] = "2026-12-16T01:00:00Z"
    current.update(changes)
    return current


class GeneralReviewRecordCandidateTests(unittest.TestCase):
    def validate(self, record, **kwargs):
        return validate_review_record(record, SCHEMA, **kwargs)

    def test_candidate_schema_is_valid(self):
        Draft202012Validator.check_schema(SCHEMA)

    def test_minimal_draft_review_record_is_valid(self):
        self.assertEqual(self.validate(base_record()), ())

    def test_unknown_top_level_property_is_rejected(self):
        record = base_record(unreviewed_override=True)
        self.assertTrue(any("REVIEW_RECORD_SCHEMA_INVALID" in e for e in self.validate(record)))

    def test_unknown_nested_reviewer_property_is_rejected(self):
        assignment = reviewer_assignment()
        assignment["admin"] = True
        record = base_record(review_status="ASSIGNED", reviewer_assignments=[assignment])
        self.assertTrue(any("REVIEW_RECORD_SCHEMA_INVALID" in e for e in self.validate(record)))

    def test_blank_record_author_is_rejected(self):
        self.assertTrue(any("REVIEW_RECORD_SCHEMA_INVALID" in e for e in self.validate(base_record(record_author_id="  "))))

    def test_invalid_sla_timestamp_is_rejected(self):
        record = base_record()
        record["review_sla"]["due_at"] = "not-a-date"
        self.assertTrue(any("REVIEW_RECORD_SCHEMA_INVALID" in e for e in self.validate(record)))

    def test_ai_or_mixed_author_requires_ai_provenance(self):
        record = base_record(author_type="AI")
        self.assertTrue(any("REVIEW_RECORD_SCHEMA_INVALID" in e for e in self.validate(record)))

    def test_ai_review_completion_requires_human_attestation_reference(self):
        record = base_record(
            author_type="MIXED",
            ai_provenance={
                "provider": "OpenAI",
                "model_version": "GPT-6",
                "prompt_hash": "c" * 64,
                "tool_calls": [],
                "source_identities": [{"source_ref":"repo://Documents/contracts/canonical/NCGS","revision":"0.3.2","sha256":"a"*64}],
                "generated_artifact_sha256": "d" * 64,
            },
            review_status="REVIEW_COMPLETE",
            reviewer_assignments=[reviewer_assignment()],
        )
        self.assertIn("AI_REVIEW_ARTIFACT_REQUIRES_HUMAN_ATTESTATION_REFERENCE", self.validate(record))

    def test_duplicate_finding_ids_are_rejected(self):
        record = base_record(findings=[finding(), finding()])
        self.assertIn("FINDING_IDS_MUST_BE_NONEMPTY_AND_UNIQUE", self.validate(record))

    def test_recommendation_must_reference_existing_finding(self):
        item = recommendation()
        item["finding_ids"] = ["F-UNKNOWN"]
        record = base_record(recommendations=[item])
        self.assertIn("RECOMMENDATION_REFERENCES_UNKNOWN_FINDING", self.validate(record))

    def test_correction_must_reference_existing_finding(self):
        item = correction()
        item["finding_id"] = "F-UNKNOWN"
        record = base_record(corrections=[item])
        self.assertIn("CORRECTION_REFERENCES_UNKNOWN_FINDING", self.validate(record))

    def test_finding_must_stay_inside_declared_review_scope(self):
        item = finding()
        item["source_requirement_ids"] = ["NCGS-CGF-REQ-OTHER"]
        record = base_record(findings=[item])
        self.assertIn("FINDING_REQUIREMENT_OUTSIDE_REVIEW_SCOPE", self.validate(record))

    def test_independent_reviewer_is_required_only_when_policy_requests_it(self):
        record = base_record(review_status="IN_REVIEW", reviewer_assignments=[reviewer_assignment("AUTHOR_REVIEW")])
        self.assertEqual(self.validate(record), ())
        self.assertIn("INDEPENDENT_REVIEWER_ASSIGNMENT_REQUIRED",
                      self.validate(record, require_independent_reviewer=True))

    def test_explicit_required_review_roles_are_enforced(self):
        record = base_record(review_status="IN_REVIEW", reviewer_assignments=[reviewer_assignment("AUTHOR_REVIEW")])
        self.assertIn("REQUIRED_REVIEW_ROLE_MISSING:VERIFICATION_EVIDENCE",
                      self.validate(record, required_review_roles=("VERIFICATION_EVIDENCE",)))

    def test_closed_record_requires_resolved_findings_and_closure_basis(self):
        record = base_record(
            review_status="CLOSED",
            reviewer_assignments=[reviewer_assignment()],
            findings=[finding("OPEN")],
        )
        errors = self.validate(record)
        self.assertIn("CLOSED_REVIEW_REQUIRES_CLOSURE_BASIS", errors)
        self.assertIn("CLOSED_REVIEW_CANNOT_CONTAIN_UNRESOLVED_FINDINGS", errors)

    def test_closed_record_with_recommendations_requires_owner_decision_reference(self):
        record = base_record(
            review_status="CLOSED",
            reviewer_assignments=[reviewer_assignment()],
            findings=[finding("RESOLVED")],
            recommendations=[recommendation()],
            closure_basis_refs=["evidence://closure"],
        )
        self.assertIn("CLOSED_REVIEW_REQUIRES_OWNER_DECISION_REFERENCES", self.validate(record))

    def test_closed_record_requires_verification_reference_for_each_correction(self):
        record = base_record(
            review_status="CLOSED",
            reviewer_assignments=[reviewer_assignment()],
            findings=[finding("RESOLVED")],
            corrections=[correction(verified=False)],
            closure_basis_refs=["evidence://closure"],
        )
        self.assertIn("CLOSED_REVIEW_REQUIRES_VERIFIED_CORRECTION_REFERENCES", self.validate(record))

    def test_correction_status_requires_owner_decision_and_correction_record(self):
        record = base_record(
            review_status="CORRECTION_IN_PROGRESS",
            reviewer_assignments=[reviewer_assignment()],
            corrections=[correction()],
        )
        self.assertIn("CORRECTION_REQUIRES_OWNER_DECISION_REFERENCE", self.validate(record))

    def test_owner_decision_is_referenced_not_embedded(self):
        record = base_record(owner_decision_refs=["decision://OD-001"])
        self.assertEqual(self.validate(record), ())
        record["owner_decisions"] = [{"decision":"APPROVE"}]
        self.assertTrue(any("REVIEW_RECORD_SCHEMA_INVALID" in e for e in self.validate(record)))

    def test_valid_draft_to_assigned_transition(self):
        previous = base_record()
        current = next_revision(previous, "ASSIGNED", reviewer_assignments=[reviewer_assignment()])
        self.assertEqual(validate_review_transition(previous, current, SCHEMA), ())

    def test_skipped_lifecycle_stage_is_rejected(self):
        previous = base_record()
        current = next_revision(previous, "CLOSED", reviewer_assignments=[reviewer_assignment()], closure_basis_refs=["evidence://closure"])
        self.assertTrue(any(e.startswith("ILLEGAL_REVIEW_STATUS_TRANSITION") for e in validate_review_transition(previous, current, SCHEMA)))

    def test_predecessor_reference_and_revision_must_match(self):
        previous = base_record()
        current = next_revision(previous, "ASSIGNED", reviewer_assignments=[reviewer_assignment()])
        current["previous_record_ref"] = "review://wrong"
        current["record_revision"] = 3
        errors = validate_review_transition(previous, current, SCHEMA)
        self.assertIn("REVIEW_RECORD_REVISION_MUST_INCREMENT_BY_ONE", errors)
        self.assertIn("REVIEW_RECORD_PREDECESSOR_REFERENCE_MISMATCH", errors)

    def test_contract_identity_and_scope_cannot_change_mid_review(self):
        previous = base_record()
        current = next_revision(previous, "ASSIGNED", reviewer_assignments=[reviewer_assignment()])
        current["spec_hash"] = "e" * 64
        errors = validate_review_transition(previous, current, SCHEMA)
        self.assertIn("REVIEW_IDENTITY_OR_SCOPE_CHANGED:spec_hash", errors)

    def test_closed_review_is_terminal(self):
        previous = base_record(
            review_status="CLOSED",
            reviewer_assignments=[reviewer_assignment()],
            findings=[finding("RESOLVED")],
            closure_basis_refs=["evidence://closure"],
        )
        current = next_revision(previous, "IN_REVIEW")
        self.assertTrue(any(e.startswith("ILLEGAL_REVIEW_STATUS_TRANSITION") for e in validate_review_transition(previous, current, SCHEMA)))

    def test_owner_decision_stage_cannot_be_entered_without_review_output(self):
        previous = base_record(review_status="REVIEW_COMPLETE", reviewer_assignments=[reviewer_assignment()])
        current = next_revision(previous, "OWNER_DECISION_PENDING")
        self.assertIn("OWNER_DECISION_STAGE_REQUIRES_FINDING_OR_RECOMMENDATION",
                      validate_review_transition(previous, current, SCHEMA))

    def test_correction_progress_requires_owner_decision_reference(self):
        previous = base_record(
            review_status="OWNER_DECISION_PENDING",
            reviewer_assignments=[reviewer_assignment()],
            findings=[finding()],
            recommendations=[recommendation()],
        )
        current = next_revision(
            previous, "CORRECTION_IN_PROGRESS",
            owner_decision_refs=["decision://OD-001"],
            corrections=[correction()],
        )
        self.assertEqual(validate_review_transition(previous, current, SCHEMA), ())

    def test_complete_review_lifecycle_can_close_after_verification(self):
        draft = base_record()
        assigned = next_revision(draft, "ASSIGNED", reviewer_assignments=[reviewer_assignment()])
        in_review = next_revision(assigned, "IN_REVIEW")
        complete = next_revision(
            in_review, "REVIEW_COMPLETE",
            findings=[finding()],
            recommendations=[recommendation()],
        )
        decision = next_revision(
            complete, "OWNER_DECISION_PENDING",
        )
        correction_progress = next_revision(
            decision, "CORRECTION_IN_PROGRESS",
            owner_decision_refs=["decision://OD-001"],
            corrections=[correction()],
        )
        verification = next_revision(
            correction_progress, "CORRECTION_PENDING_VERIFICATION",
            corrections=[correction()],
        )
        closed = next_revision(
            verification, "CLOSED",
            findings=[finding("RESOLVED")],
            corrections=[correction(verified=True)],
            closure_basis_refs=["evidence://closure"],
        )
        self.assertEqual(validate_review_transition(draft, assigned, SCHEMA), ())
        self.assertEqual(validate_review_transition(assigned, in_review, SCHEMA), ())
        self.assertEqual(validate_review_transition(in_review, complete, SCHEMA), ())
        self.assertEqual(validate_review_transition(complete, decision, SCHEMA), ())
        self.assertEqual(validate_review_transition(decision, correction_progress, SCHEMA), ())
        self.assertEqual(validate_review_transition(correction_progress, verification, SCHEMA), ())
        self.assertEqual(validate_review_transition(verification, closed, SCHEMA), ())


    def test_malformed_reviewer_identity_fails_closed_without_exception(self):
        assignment = reviewer_assignment()
        assignment["reviewer_id"] = {"untrusted": "object"}
        record = base_record(review_status="IN_REVIEW", reviewer_assignments=[assignment])
        self.assertIn("REVIEWER_IDENTITIES_MUST_BE_NONEMPTY", self.validate(record))

    def test_malformed_scope_requirement_values_fail_closed_without_exception(self):
        record = base_record()
        record["review_scope"]["requirement_ids"] = [{"untrusted": "object"}]
        record["findings"] = [finding()]
        self.assertIn("REVIEW_SCOPE_REQUIREMENT_IDS_INVALID", self.validate(record))

    def test_malformed_recommendation_finding_reference_fails_closed_without_exception(self):
        item = recommendation()
        item["finding_ids"] = [{"untrusted": "object"}]
        record = base_record(recommendations=[item])
        self.assertIn("RECOMMENDATION_REFERENCES_UNKNOWN_FINDING", self.validate(record))

    def test_malformed_correction_finding_reference_fails_closed_without_exception(self):
        item = correction()
        item["finding_id"] = {"untrusted": "object"}
        record = base_record(corrections=[item])
        self.assertIn("CORRECTION_REFERENCES_UNKNOWN_FINDING", self.validate(record))

    def test_malformed_status_and_revision_fail_closed_without_exception(self):
        previous = base_record()
        current = base_record()
        previous["review_status"] = {"invalid": "status"}
        previous["record_revision"] = {"invalid": "revision"}
        current["review_status"] = {"invalid": "status"}
        current["record_revision"] = {"invalid": "revision"}
        errors = validate_review_transition(previous, current, SCHEMA)
        self.assertIn("REVIEW_RECORD_REVISION_MUST_INCREMENT_BY_ONE", errors)
        self.assertTrue(any(error.startswith("ILLEGAL_REVIEW_STATUS_TRANSITION") for error in errors))

    def test_invalid_required_review_role_input_fails_closed(self):
        record = base_record(review_status="IN_REVIEW", reviewer_assignments=[reviewer_assignment()])
        self.assertIn("REQUIRED_REVIEW_ROLES_INVALID", self.validate(record, required_review_roles={"not-a-list"}))

    def test_independence_policy_type_is_validated(self):
        record = base_record(review_status="IN_REVIEW", reviewer_assignments=[reviewer_assignment()])
        self.assertIn("INDEPENDENT_REVIEW_POLICY_MUST_BE_BOOLEAN",
                      self.validate(record, require_independent_reviewer="yes"))

if __name__ == "__main__":
    unittest.main()
