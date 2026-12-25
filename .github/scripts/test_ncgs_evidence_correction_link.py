import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from ncgs_evidence_correction_link_oracle import validate_evidence_correction_links


ROOT = Path(__file__).resolve().parents[2]
SOURCE_SCHEMA = ROOT / "docs" / "ncgs" / "source" / "schemas" / "evidence-bundle.schema.json"
CANDIDATE_SCHEMA = ROOT / "docs" / "ncgs" / "candidate" / "evidence-bundle-correction-link-candidate.schema.json"


def base_evidence(evidence_id="EVID-001"):
    return {
        "evidence_id": evidence_id,
        "contract_id": "NAGAPLAS-CGF-001",
        "contract_revision": "0.3.2",
        "spec_hash": "a" * 64,
        "requirement_id": "NCGS-AC-019",
        "evidence_type": "REVIEW_RECORD",
        "method": "INDEPENDENT_REVIEW",
        "result": "FAIL",
        "actor_id": "reviewer-001",
        "actor_type": "HUMAN",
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
        "redaction_applied": False,
        "retention_until": "2027-01-14",
        "author_type": "HUMAN",
        "record_kind": "ORIGINAL"
    }


def schema_errors(schema, instance):
    return list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(instance))


class EvidenceCorrectionLinkCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_schema = json.loads(SOURCE_SCHEMA.read_text(encoding="utf-8"))
        cls.candidate_schema = json.loads(CANDIDATE_SCHEMA.read_text(encoding="utf-8"))

    def test_source_schema_accepts_unlinked_correction_record(self):
        record = base_evidence()
        record.pop("author_type")
        record.pop("record_kind")
        self.assertEqual(schema_errors(self.source_schema, record), [])

    def test_candidate_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.candidate_schema)

    def test_candidate_rejects_missing_record_kind(self):
        record = base_evidence()
        record.pop("record_kind")
        self.assertTrue(schema_errors(self.candidate_schema, record))

    def test_candidate_rejects_correction_without_replacement_link(self):
        record = base_evidence()
        record["record_kind"] = "CORRECTION"
        self.assertTrue(schema_errors(self.candidate_schema, record))

    def test_candidate_rejects_original_with_replacement_link(self):
        record = base_evidence()
        record["replaces_evidence_id"] = "EVID-000"
        self.assertTrue(schema_errors(self.candidate_schema, record))

    def test_candidate_accepts_original_without_replacement_link(self):
        self.assertEqual(schema_errors(self.candidate_schema, base_evidence()), [])

    def test_candidate_accepts_correction_with_replacement_link(self):
        record = base_evidence("EVID-002")
        record["record_kind"] = "CORRECTION"
        record["replaces_evidence_id"] = "EVID-001"
        self.assertEqual(schema_errors(self.candidate_schema, record), [])

    def test_oracle_rejects_missing_replacement_target(self):
        record = base_evidence("EVID-002")
        record["record_kind"] = "CORRECTION"
        record["replaces_evidence_id"] = "EVID-001"
        result = validate_evidence_correction_links([record])
        self.assertIn("REPLACEMENT_TARGET_MISSING:EVID-002:EVID-001", result)

    def test_oracle_rejects_self_replacement(self):
        record = base_evidence()
        record["record_kind"] = "CORRECTION"
        record["replaces_evidence_id"] = "EVID-001"
        result = validate_evidence_correction_links([record])
        self.assertIn("SELF_REPLACEMENT:EVID-001", result)

    def test_oracle_rejects_correction_cycle(self):
        first = base_evidence("EVID-001")
        first["record_kind"] = "CORRECTION"
        first["replaces_evidence_id"] = "EVID-002"
        second = base_evidence("EVID-002")
        second["record_kind"] = "CORRECTION"
        second["replaces_evidence_id"] = "EVID-001"
        result = validate_evidence_correction_links([first, second])
        self.assertTrue(any(x.startswith("CORRECTION_CYCLE:") for x in result))

    def test_oracle_accepts_acyclic_correction_chain(self):
        original = base_evidence("EVID-001")
        correction = base_evidence("EVID-002")
        correction["record_kind"] = "CORRECTION"
        correction["replaces_evidence_id"] = "EVID-001"
        later = base_evidence("EVID-003")
        later["record_kind"] = "CORRECTION"
        later["replaces_evidence_id"] = "EVID-002"
        self.assertEqual(
            validate_evidence_correction_links([original, correction, later]), ()
        )

    def test_oracle_rejects_duplicate_evidence_ids(self):
        first = base_evidence("EVID-001")
        second = base_evidence("EVID-001")
        self.assertTrue(any(
            x.startswith("DUPLICATE_EVIDENCE_ID:")
            for x in validate_evidence_correction_links([first, second])
        ))


if __name__ == "__main__":
    unittest.main(verbosity=2)
