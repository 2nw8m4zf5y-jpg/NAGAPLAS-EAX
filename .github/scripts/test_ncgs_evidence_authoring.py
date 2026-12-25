import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from ncgs_evidence_authoring_oracle import validate_evidence_authorship


ROOT = Path(__file__).resolve().parents[2]
SOURCE_SCHEMA = ROOT / "docs" / "ncgs" / "source" / "schemas" / "evidence-bundle.schema.json"
CANDIDATE_SCHEMA = ROOT / "docs" / "ncgs" / "candidate" / "evidence-bundle-ai-attestation-candidate.schema.json"


def base_evidence():
    return {
        "evidence_id": "EVID-001",
        "contract_id": "NAGAPLAS-CGF-001",
        "contract_revision": "0.3.2",
        "spec_hash": "a" * 64,
        "requirement_id": "NCGS-AC-021",
        "evidence_type": "REVIEW_RECORD",
        "method": "INDEPENDENT_REVIEW",
        "result": "FAIL",
        "actor_id": "review-runner",
        "actor_type": "AI",
        "created_at": "2026-12-14T10:00:00Z",
        "source_identity": {
            "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            "commit_sha": "0" * 40
        },
        "artifact_refs": [{
            "artifact_id": "artifact-001",
            "uri": "https://example.invalid/evidence/001",
            "sha256": "b" * 64,
            "media_type": "text/plain"
        }],
        "ai_provenance": {
            "provider": "research-provider",
            "model_version": "test-version",
            "prompt_hash": "c" * 64,
            "tool_calls": []
        },
        "redaction_applied": False,
        "retention_until": "2027-01-14"
    }


def errors(schema, instance):
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    return list(validator.iter_errors(instance))


class EvidenceAuthorshipCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_schema = json.loads(SOURCE_SCHEMA.read_text(encoding="utf-8"))
        cls.candidate_schema = json.loads(CANDIDATE_SCHEMA.read_text(encoding="utf-8"))

    def test_candidate_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.candidate_schema)

    def test_current_schema_accepts_ai_fail_without_human_attestation(self):
        evidence = base_evidence()
        self.assertEqual(errors(self.source_schema, evidence), [])

    def test_current_schema_accepts_mixed_authorship_without_provenance_or_attestation(self):
        evidence = base_evidence()
        evidence["actor_type"] = "HUMAN"
        evidence.pop("ai_provenance")
        evidence.pop("human_review_attestation_ref", None)
        self.assertEqual(errors(self.source_schema, evidence), [])

    def test_candidate_rejects_missing_author_type(self):
        evidence = base_evidence()
        evidence["actor_type"] = "HUMAN"
        self.assertTrue(errors(self.candidate_schema, evidence))

    def test_candidate_rejects_ai_fail_without_attestation(self):
        evidence = base_evidence()
        evidence["author_type"] = "AI"
        self.assertTrue(errors(self.candidate_schema, evidence))

    def test_candidate_rejects_mixed_without_provenance(self):
        evidence = base_evidence()
        evidence["actor_type"] = "HUMAN"
        evidence["author_type"] = "MIXED"
        evidence.pop("ai_provenance")
        evidence["human_review_attestation_ref"] = "att-001"
        self.assertTrue(errors(self.candidate_schema, evidence))

    def test_candidate_rejects_mixed_without_attestation(self):
        evidence = base_evidence()
        evidence["actor_type"] = "HUMAN"
        evidence["author_type"] = "MIXED"
        evidence.pop("human_review_attestation_ref", None)
        self.assertTrue(errors(self.candidate_schema, evidence))

    def test_candidate_accepts_human_only_without_ai_provenance(self):
        evidence = base_evidence()
        evidence["actor_type"] = "HUMAN"
        evidence["author_type"] = "HUMAN"
        evidence.pop("ai_provenance")
        evidence.pop("human_review_attestation_ref", None)
        self.assertEqual(errors(self.candidate_schema, evidence), [])

    def test_candidate_accepts_ai_fail_with_provenance_and_attestation(self):
        evidence = base_evidence()
        evidence["author_type"] = "AI"
        evidence["human_review_attestation_ref"] = "att-001"
        self.assertEqual(errors(self.candidate_schema, evidence), [])

    def test_candidate_accepts_mixed_human_actor_with_provenance_and_attestation(self):
        evidence = base_evidence()
        evidence["actor_type"] = "HUMAN"
        evidence["author_type"] = "MIXED"
        evidence["human_review_attestation_ref"] = "att-001"
        self.assertEqual(errors(self.candidate_schema, evidence), [])

    def test_candidate_rejects_ai_actor_marked_human_authored(self):
        evidence = base_evidence()
        evidence["author_type"] = "HUMAN"
        evidence["human_review_attestation_ref"] = "att-001"
        self.assertTrue(errors(self.candidate_schema, evidence))

    def test_oracle_rejects_ai_fail_without_attestation(self):
        evidence = base_evidence()
        evidence["author_type"] = "AI"
        self.assertIn("HUMAN_REVIEW_ATTESTATION_REQUIRED",
                      validate_evidence_authorship(evidence))

    def test_oracle_rejects_mixed_without_provenance(self):
        evidence = base_evidence()
        evidence["actor_type"] = "HUMAN"
        evidence["author_type"] = "MIXED"
        evidence.pop("ai_provenance")
        evidence["human_review_attestation_ref"] = "att-001"
        self.assertIn("AI_PROVENANCE_REQUIRED",
                      validate_evidence_authorship(evidence))

    def test_oracle_rejects_mixed_without_attestation(self):
        evidence = base_evidence()
        evidence["actor_type"] = "HUMAN"
        evidence["author_type"] = "MIXED"
        evidence.pop("human_review_attestation_ref", None)
        self.assertIn("HUMAN_REVIEW_ATTESTATION_REQUIRED",
                      validate_evidence_authorship(evidence))

    def test_oracle_rejects_ai_actor_with_human_author_type(self):
        evidence = base_evidence()
        evidence["author_type"] = "HUMAN"
        self.assertIn("AI_ACTOR_REQUIRES_AI_OR_MIXED_AUTHORSHIP",
                      validate_evidence_authorship(evidence))

    def test_oracle_accepts_valid_mixed_authorship(self):
        evidence = base_evidence()
        evidence["actor_type"] = "HUMAN"
        evidence["author_type"] = "MIXED"
        evidence["human_review_attestation_ref"] = "att-001"
        self.assertEqual(validate_evidence_authorship(evidence), ())


if __name__ == "__main__":
    unittest.main(verbosity=2)
