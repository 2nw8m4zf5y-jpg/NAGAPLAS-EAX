import unittest

from jsonschema import Draft202012Validator

from ncgs_review_authority_oracle import validate_reviewer_authority


ATTESTATION = {
    "reviewer_id": "reviewer-1",
    "reviewer_type": "HUMAN",
    "authenticated_identity_ref": "identity://reviewer-1",
    "review_scope": "FULL_CONTRACT",
    "signature": {"algorithm": "Ed25519", "key_id": "key-1", "value": "placeholder-signature"},
}
REGISTRY = {
    "reviewer-1": {
        "reviewer_id": "reviewer-1",
        "identity_ref": "identity://reviewer-1",
        "key_ids": ["key-1"],
        "scopes": ["FULL_CONTRACT"],
        "valid_from": "2026-01-01T00:00:00Z",
        "valid_until": "2027-01-01T00:00:00Z",
        "revoked": False,
    }
}
NOW = "2026-12-14T12:00:00Z"
ATTESTATION["reviewed_at"] = NOW


class ReviewerAuthorityCandidateTests(unittest.TestCase):
    def verify(self, attestation=None, registry=None, **kwargs):
        return validate_reviewer_authority(
            ATTESTATION if attestation is None else attestation,
            REGISTRY if registry is None else registry,
            required_scope=kwargs.get("required_scope", "FULL_CONTRACT"),
            artifact_author_ids=kwargs.get("artifact_author_ids", ("author-1",)),
            independent_review_required=kwargs.get("independent_review_required", True),
            at_time=kwargs.get("at_time", NOW),
        )

    def test_valid_trusted_reviewer_scope_and_interval_are_accepted(self):
        self.assertEqual(self.verify(), ())

    def test_unknown_reviewer_is_rejected(self):
        attestation = dict(ATTESTATION, reviewer_id="unknown")
        self.assertIn("REVIEWER_NOT_IN_TRUSTED_REGISTRY", self.verify(attestation))

    def test_non_human_reviewer_is_rejected(self):
        attestation = dict(ATTESTATION, reviewer_type="AI")
        self.assertIn("REVIEWER_MUST_BE_HUMAN", self.verify(attestation))

    def test_identity_reference_must_match_trusted_registry(self):
        attestation = dict(ATTESTATION, authenticated_identity_ref="identity://other")
        self.assertIn("REVIEWER_IDENTITY_BINDING_MISMATCH", self.verify(attestation))

    def test_signing_key_must_be_in_trusted_reviewer_entry(self):
        attestation = dict(ATTESTATION, signature={"algorithm":"Ed25519","key_id":"other","value":"sig"})
        self.assertIn("REVIEW_SIGNING_KEY_NOT_AUTHORIZED", self.verify(attestation))

    def test_attestation_scope_must_match_requested_review_scope(self):
        attestation = dict(ATTESTATION, review_scope="SECURITY_REVIEW")
        self.assertIn("ATTESTATION_REVIEW_SCOPE_MISMATCH",
                      self.verify(attestation, required_scope="FULL_CONTRACT"))

    def test_review_scope_must_be_authorized(self):
        self.assertIn("REVIEWER_SCOPE_NOT_AUTHORIZED", self.verify(required_scope="SECURITY_REVIEW"))

    def test_revoked_reviewer_authority_is_rejected(self):
        registry = {"reviewer-1": dict(REGISTRY["reviewer-1"], revoked=True)}
        self.assertIn("REVIEWER_AUTHORITY_REVOKED_OR_INVALID", self.verify(registry=registry))

    def test_expired_reviewer_authority_is_rejected(self):
        registry = {"reviewer-1": dict(REGISTRY["reviewer-1"], valid_until="2026-12-01T00:00:00Z")}
        self.assertIn("REVIEWER_AUTHORITY_OUTSIDE_VALIDITY_INTERVAL", self.verify(registry=registry))

    def test_not_yet_valid_reviewer_authority_is_rejected(self):
        registry = {"reviewer-1": dict(REGISTRY["reviewer-1"], valid_from="2026-12-15T00:00:00Z")}
        self.assertIn("REVIEWER_AUTHORITY_OUTSIDE_VALIDITY_INTERVAL", self.verify(registry=registry))

    def test_self_review_is_rejected_only_when_policy_requires_independence(self):
        self.assertIn("INDEPENDENT_REVIEWER_MUST_NOT_BE_ARTIFACT_AUTHOR",
                      self.verify(artifact_author_ids=("reviewer-1",), independent_review_required=True))
        self.assertEqual(self.verify(artifact_author_ids=("reviewer-1",),
                                     independent_review_required=False), ())

    def test_authority_time_must_match_attestation_reviewed_at(self):
        self.assertIn("AUTHORITY_CHECK_TIME_MISMATCH",
                      self.verify(at_time="2026-12-15T12:00:00Z"))

    def test_independence_policy_requires_artifact_author_identity_input(self):
        self.assertIn("ARTIFACT_AUTHOR_IDENTITIES_REQUIRED_FOR_INDEPENDENCE",
                      self.verify(artifact_author_ids=(), independent_review_required=True))

    def test_invalid_time_or_registry_fails_closed(self):
        self.assertIn("AUTHORITY_CHECK_TIME_INVALID", self.verify(at_time="not-a-time"))
        self.assertIn("TRUSTED_REVIEWER_REGISTRY_REQUIRED", self.verify(registry={}))

    def test_whitespace_only_authenticated_identity_reference_is_rejected(self):
        attestation = dict(ATTESTATION, authenticated_identity_ref="   ")
        registry = {"reviewer-1": dict(REGISTRY["reviewer-1"], identity_ref="   ")}
        self.assertIn("REVIEWER_IDENTITY_BINDING_MISMATCH",
                      self.verify(attestation, registry))

    def test_whitespace_only_signing_key_reference_is_rejected(self):
        attestation = dict(
            ATTESTATION,
            signature={"algorithm":"Ed25519","key_id":"   ","value":"sig"},
        )
        registry = {"reviewer-1": dict(REGISTRY["reviewer-1"], key_ids=["   "])}
        self.assertIn("REVIEW_SIGNING_KEY_NOT_AUTHORIZED",
                      self.verify(attestation, registry))

    def test_blank_scope_entries_are_rejected(self):
        registry = {"reviewer-1": dict(REGISTRY["reviewer-1"],
                                       scopes=["FULL_CONTRACT", "   "])}
        self.assertIn("REVIEWER_SCOPE_NOT_AUTHORIZED",
                      self.verify(registry=registry))

    def test_candidate_registry_schema_is_valid_and_rejects_unknown_fields(self):
        import json
        from pathlib import Path
        path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "reviewer-authority-entry-candidate.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        self.assertTrue(validator.is_valid(REGISTRY["reviewer-1"]))
        invalid = dict(REGISTRY["reviewer-1"], admin=True)
        self.assertFalse(validator.is_valid(invalid))
        for field, value in (("identity_ref", " "), ("reviewer_id", " ")):
            with self.subTest(field=field):
                bad = dict(REGISTRY["reviewer-1"], **{field:value})
                self.assertFalse(validator.is_valid(bad))
        for field in ("key_ids", "scopes"):
            with self.subTest(field=field):
                bad = dict(REGISTRY["reviewer-1"], **{field:[" "]})
                self.assertFalse(validator.is_valid(bad))

    def test_metadata_membership_does_not_claim_signature_cryptographic_verification(self):
        attestation = dict(ATTESTATION, signature={"algorithm":"Ed25519","key_id":"key-1","value":"not-cryptographically-valid"})
        self.assertEqual(self.verify(attestation), ())


if __name__ == "__main__":
    unittest.main(verbosity=2)
