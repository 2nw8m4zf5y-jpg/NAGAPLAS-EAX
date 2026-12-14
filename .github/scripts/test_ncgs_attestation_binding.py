import unittest

from ncgs_attestation_binding_oracle import validate_human_attestation_binding


def valid_pair():
    evidence = {
        "evidence_id": "EVID-ATT-001",
        "contract_id": "NAGAPLAS-CGF-001",
        "contract_revision": "0.3.2",
        "spec_hash": "a" * 64,
        "author_type": "MIXED",
        "actor_type": "HUMAN",
        "human_review_attestation_ref": "ATT-001",
        "artifact_refs": [
            {"artifact_id": "A-1", "sha256": "b" * 64},
            {"artifact_id": "A-2", "sha256": "c" * 64},
        ],
    }
    attestation = {
        "attestation_id": "ATT-001",
        "reviewer_id": "reviewer-1",
        "reviewer_type": "HUMAN",
        "contract_id": "NAGAPLAS-CGF-001",
        "contract_revision": "0.3.2",
        "spec_hash": "a" * 64,
        "reviewed_artifact_refs": ["b" * 64, "c" * 64],
        "reviewed_diff_sha256": "d" * 64,
        "review_scope": "Exact evidence bundle and associated change diff",
        "checklist_results": [{"check_id": "C-1", "result": "PASS", "notes": "checked"}],
        "findings": [],
        "decision": "ATTESTED",
        "authenticated_identity_ref": "identity://reviewer-1",
        "signature": {"algorithm": "Ed25519", "key_id": "key-1", "value": "signature"},
    }
    return evidence, attestation, "d" * 64


class AttestationBindingOracleTests(unittest.TestCase):
    def test_valid_exact_binding_is_accepted(self):
        e, a, diff = valid_pair()
        self.assertEqual(validate_human_attestation_binding(e, a, diff), ())

    def test_missing_attestation_object_is_rejected(self):
        e, _, diff = valid_pair()
        self.assertIn("HUMAN_ATTESTATION_OBJECT_REQUIRED",
                      validate_human_attestation_binding(e, None, diff))

    def test_reference_id_mismatch_is_rejected(self):
        e, a, diff = valid_pair()
        a["attestation_id"] = "ATT-OTHER"
        self.assertIn("ATTESTATION_REFERENCE_ID_MISMATCH",
                      validate_human_attestation_binding(e, a, diff))

    def test_contract_revision_and_spec_hash_mismatch_are_rejected(self):
        e, a, diff = valid_pair()
        a["contract_revision"] = "0.3.1"
        a["spec_hash"] = "e" * 64
        result = validate_human_attestation_binding(e, a, diff)
        self.assertIn("ATTESTATION_CONTRACT_REVISION_MISMATCH", result)
        self.assertIn("ATTESTATION_SPEC_HASH_MISMATCH", result)

    def test_contract_id_mismatch_is_rejected(self):
        e, a, diff = valid_pair()
        a["contract_id"] = "OTHER"
        self.assertIn("ATTESTATION_CONTRACT_ID_MISMATCH",
                      validate_human_attestation_binding(e, a, diff))

    def test_reviewer_must_be_human(self):
        e, a, diff = valid_pair()
        a["reviewer_type"] = "AI"
        self.assertIn("REVIEWER_MUST_BE_HUMAN",
                      validate_human_attestation_binding(e, a, diff))

    def test_rejected_attestation_cannot_satisfy_evidence(self):
        e, a, diff = valid_pair()
        a["decision"] = "REJECTED"
        self.assertIn("ATTESTATION_NOT_ACCEPTED",
                      validate_human_attestation_binding(e, a, diff))

    def test_artifact_hash_set_must_match_exactly(self):
        e, a, diff = valid_pair()
        a["reviewed_artifact_refs"] = ["b" * 64]
        self.assertIn("REVIEWED_ARTIFACT_HASH_SET_MISMATCH",
                      validate_human_attestation_binding(e, a, diff))

    def test_artifact_hash_order_does_not_change_set_binding(self):
        e, a, diff = valid_pair()
        a["reviewed_artifact_refs"].reverse()
        self.assertEqual(validate_human_attestation_binding(e, a, diff), ())

    def test_reviewed_diff_hash_must_match_expected_diff(self):
        e, a, diff = valid_pair()
        a["reviewed_diff_sha256"] = "f" * 64
        self.assertIn("REVIEWED_DIFF_HASH_MISMATCH",
                      validate_human_attestation_binding(e, a, diff))

    def test_missing_expected_diff_hash_fails_closed(self):
        e, a, _ = valid_pair()
        self.assertIn("EXPECTED_REVIEWED_DIFF_HASH_REQUIRED",
                      validate_human_attestation_binding(e, a, None))

    def test_authenticated_reviewer_identity_is_required(self):
        e, a, diff = valid_pair()
        a["authenticated_identity_ref"] = " "
        self.assertIn("AUTHENTICATED_IDENTITY_REFERENCE_REQUIRED",
                      validate_human_attestation_binding(e, a, diff))

    def test_attestation_must_have_review_scope_and_checklist(self):
        e, a, diff = valid_pair()
        a["review_scope"] = ""
        a["checklist_results"] = []
        result = validate_human_attestation_binding(e, a, diff)
        self.assertIn("REVIEW_SCOPE_REQUIRED", result)
        self.assertIn("REVIEW_CHECKLIST_REQUIRED", result)

    def test_attested_checklist_cannot_contain_failure(self):
        e, a, diff = valid_pair()
        a["checklist_results"] = [{"check_id": "C-1", "result": "FAIL", "notes": "failed"}]
        self.assertIn("ATTESTED_CHECKLIST_CONTAINS_FAILURE",
                      validate_human_attestation_binding(e, a, diff))

    def test_signature_metadata_must_be_present(self):
        e, a, diff = valid_pair()
        a["signature"] = {"algorithm": "RSA", "key_id": "", "value": ""}
        result = validate_human_attestation_binding(e, a, diff)
        self.assertIn("SIGNATURE_ALGORITHM_UNSUPPORTED", result)
        self.assertIn("SIGNATURE_KEY_ID_REQUIRED", result)
        self.assertIn("SIGNATURE_VALUE_REQUIRED", result)

    def test_human_only_evidence_does_not_require_attestation(self):
        e, _, diff = valid_pair()
        e["author_type"] = "HUMAN"
        self.assertEqual(validate_human_attestation_binding(e, None, diff), ())


if __name__ == "__main__":
    unittest.main(verbosity=2)
