import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from ncgs_revocation_impact_oracle import validate_revocation_impact_scope


ROOT = Path(__file__).resolve().parents[2]
SOURCE_SCHEMA = ROOT / "docs" / "ncgs" / "source" / "schemas" / "revocation-record.schema.json"
CANDIDATE_SCHEMA = ROOT / "docs" / "ncgs" / "candidate" / "revocation-record-impact-scope-candidate.schema.json"


def base_revocation():
    return {
        "revocation_id": "REV-001",
        "target_type": "EVIDENCE",
        "target_id": "EVID-001",
        "reason_code": "TEST_DEFECT",
        "reason": "The evidence source is invalid.",
        "effective_from": "2026-12-14T10:00:00Z",
        "retroactive": False,
        "issued_at": "2026-12-14T10:00:00Z",
        "issued_by": "owner-001",
        "evidence_refs": ["EVID-REV-001"],
        "affected_contract_ids": ["NAGAPLAS-CGF-001"]
    }


def schema_errors(schema, instance):
    return list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(instance))


class RevocationImpactScopeCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_schema = json.loads(SOURCE_SCHEMA.read_text(encoding="utf-8"))
        cls.candidate_schema = json.loads(CANDIDATE_SCHEMA.read_text(encoding="utf-8"))

    def complete(self):
        record = base_revocation()
        record["affected_requirement_ids"] = ["NCGS-AC-019"]
        record["affected_decision_ids"] = []
        record["affected_baseline_ids"] = []
        return record

    def test_candidate_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.candidate_schema)

    def test_current_schema_accepts_record_without_requirement_decision_baseline_impact(self):
        self.assertEqual(schema_errors(self.source_schema, base_revocation()), [])

    def test_candidate_rejects_missing_affected_requirement_ids(self):
        record = self.complete()
        record.pop("affected_requirement_ids")
        self.assertTrue(schema_errors(self.candidate_schema, record))

    def test_candidate_rejects_missing_affected_decision_ids(self):
        record = self.complete()
        record.pop("affected_decision_ids")
        self.assertTrue(schema_errors(self.candidate_schema, record))

    def test_candidate_rejects_missing_affected_baseline_ids(self):
        record = self.complete()
        record.pop("affected_baseline_ids")
        self.assertTrue(schema_errors(self.candidate_schema, record))

    def test_candidate_rejects_duplicate_requirement_ids(self):
        record = self.complete()
        record["affected_requirement_ids"] = ["NCGS-AC-019", "NCGS-AC-019"]
        self.assertTrue(schema_errors(self.candidate_schema, record))

    def test_candidate_rejects_blank_decision_id(self):
        record = self.complete()
        record["affected_decision_ids"] = ["   "]
        self.assertTrue(schema_errors(self.candidate_schema, record))

    def test_candidate_rejects_whitespace_only_impact_ids(self):
        for field in (
            "affected_contract_ids",
            "affected_requirement_ids",
            "affected_decision_ids",
            "affected_baseline_ids",
        ):
            record = self.complete()
            record[field] = ["   "]
            with self.subTest(field=field):
                self.assertTrue(schema_errors(self.candidate_schema, record))

    def test_candidate_accepts_complete_scope_with_empty_unaffected_categories(self):
        self.assertEqual(schema_errors(self.candidate_schema, self.complete()), [])

    def test_candidate_preserves_retroactive_rationale_requirement(self):
        record = self.complete()
        record["retroactive"] = True
        self.assertTrue(schema_errors(self.candidate_schema, record))
        record["retroactive_rationale"] = "The source compromise predates detection."
        self.assertEqual(schema_errors(self.candidate_schema, record), [])

    def test_oracle_rejects_missing_requirement_scope(self):
        record = self.complete()
        record.pop("affected_requirement_ids")
        self.assertIn("MISSING_AFFECTED_REQUIREMENT_IDS",
                      validate_revocation_impact_scope(record))

    def test_oracle_rejects_missing_decision_scope(self):
        record = self.complete()
        record.pop("affected_decision_ids")
        self.assertIn("MISSING_AFFECTED_DECISION_IDS",
                      validate_revocation_impact_scope(record))

    def test_oracle_rejects_missing_baseline_scope(self):
        record = self.complete()
        record.pop("affected_baseline_ids")
        self.assertIn("MISSING_AFFECTED_BASELINE_IDS",
                      validate_revocation_impact_scope(record))

    def test_oracle_rejects_duplicate_and_blank_impact_ids(self):
        record = self.complete()
        record["affected_requirement_ids"] = ["NCGS-AC-019", "NCGS-AC-019"]
        record["affected_decision_ids"] = [" "]
        result = validate_revocation_impact_scope(record)
        self.assertIn("DUPLICATE_AFFECTED_REQUIREMENT_IDS", result)
        self.assertIn("INVALID_AFFECTED_DECISION_IDS_VALUE", result)

    def test_oracle_accepts_complete_typed_impact_scope(self):
        self.assertEqual(validate_revocation_impact_scope(self.complete()), ())


if __name__ == "__main__":
    unittest.main(verbosity=2)
