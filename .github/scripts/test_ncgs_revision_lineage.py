import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from ncgs_revision_lineage_oracle import validate_revision_lineage


class RevisionLineageCandidateTests(unittest.TestCase):
    def test_initial_revision_has_no_predecessor_or_change_classification(self):
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.1.0",
                     "predecessor_revision":None,"change_classification":None}
        self.assertEqual(validate_revision_lineage(candidate, ()), ())

    def test_patch_revision_requires_registered_predecessor(self):
        existing = [
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.1",
             "predecessor_revision":None,"change_classification":None},
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
             "predecessor_revision":"0.3.1","change_classification":"PATCH"},
        ]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.2","change_classification":"PATCH"}
        self.assertEqual(validate_revision_lineage(candidate, existing), ())

    def test_minor_and_major_revision_increments_are_classified(self):
        existing = [
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.1",
             "predecessor_revision":None,"change_classification":None},
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
             "predecessor_revision":"0.3.1","change_classification":"PATCH"},
        ]
        minor = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.4.0",
                 "predecessor_revision":"0.3.2","change_classification":"MINOR"}
        major = {"contract_id":"NAGAPLAS-CGF-001","revision":"1.0.0",
                 "predecessor_revision":"0.3.2","change_classification":"MAJOR"}
        self.assertEqual(validate_revision_lineage(minor, existing), ())
        self.assertEqual(validate_revision_lineage(major, existing), ())

    def test_missing_predecessor_is_rejected_for_later_revision(self):
        existing = [{"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
                     "predecessor_revision":None,"change_classification":None}]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":None,"change_classification":"PATCH"}
        self.assertIn("PREDECESSOR_REVISION_NOT_REGISTERED",
                      validate_revision_lineage(candidate, existing))

    def test_unknown_predecessor_is_rejected(self):
        existing = [{"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
                     "predecessor_revision":None,"change_classification":None}]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.1","change_classification":"PATCH"}
        self.assertIn("PREDECESSOR_REVISION_NOT_REGISTERED",
                      validate_revision_lineage(candidate, existing))

    def test_change_classification_must_match_version_component(self):
        existing = [{"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
                     "predecessor_revision":None,"change_classification":None}]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.2","change_classification":"MINOR"}
        self.assertIn("CHANGE_CLASSIFICATION_VERSION_INCREMENT_MISMATCH",
                      validate_revision_lineage(candidate, existing))

    def test_revision_must_not_be_reused(self):
        existing = [{"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
                     "predecessor_revision":None,"change_classification":None}]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
                     "predecessor_revision":"0.3.2","change_classification":"PATCH"}
        self.assertIn("REVISION_ALREADY_REGISTERED",
                      validate_revision_lineage(candidate, existing))

    def test_existing_lineage_cycle_is_rejected(self):
        existing = [
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.1",
             "predecessor_revision":"0.3.2","change_classification":"PATCH"},
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
             "predecessor_revision":"0.3.1","change_classification":"PATCH"},
        ]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.2","change_classification":"PATCH"}
        self.assertIn("EXISTING_REVISION_LINEAGE_CYCLE",
                      validate_revision_lineage(candidate, existing))

    def test_existing_lineage_with_unregistered_predecessor_is_rejected(self):
        existing = [{"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
                     "predecessor_revision":"0.3.1","change_classification":"PATCH"}]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.2","change_classification":"PATCH"}
        self.assertIn("EXISTING_PREDECESSOR_NOT_REGISTERED:0.3.1",
                      validate_revision_lineage(candidate, existing))

    def test_existing_lineage_must_not_cross_contract_identity(self):
        existing = [{"contract_id":"OTHER","revision":"0.3.2",
                     "predecessor_revision":None,"change_classification":None}]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.2","change_classification":"PATCH"}
        self.assertTrue(any("EXISTING_LINEAGE_CONTRACT_MISMATCH" in e
                            for e in validate_revision_lineage(candidate, existing)))

    def test_existing_change_classification_is_checked_not_trusted(self):
        existing = [
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.1",
             "predecessor_revision":None,"change_classification":None},
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
             "predecessor_revision":"0.3.1","change_classification":"MINOR"},
        ]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.2","change_classification":"PATCH"}
        self.assertIn("EXISTING_CHANGE_CLASSIFICATION_VERSION_MISMATCH:0.3.2",
                      validate_revision_lineage(candidate, existing))

    def test_invalid_contract_identity_is_rejected(self):
        candidate = {"contract_id":"bad id","revision":"0.3.3",
                     "predecessor_revision":"0.3.2","change_classification":"PATCH"}
        existing = [{"contract_id":"bad id","revision":"0.3.2",
                     "predecessor_revision":None,"change_classification":None}]
        self.assertIn("CONTRACT_ID_INVALID", validate_revision_lineage(candidate, existing))

    def test_multiple_lineage_roots_are_rejected(self):
        existing = [
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.1",
             "predecessor_revision":None,"change_classification":None},
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.4.0",
             "predecessor_revision":None,"change_classification":None},
        ]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.4.1",
                     "predecessor_revision":"0.4.0","change_classification":"PATCH"}
        self.assertIn("EXISTING_LINEAGE_ROOT_COUNT_INVALID",
                      validate_revision_lineage(candidate, existing))

    def test_malformed_existing_predecessor_fails_closed(self):
        existing = [
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.1",
             "predecessor_revision":None,"change_classification":None},
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
             "predecessor_revision":["0.3.1"],"change_classification":"PATCH"},
        ]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.1","change_classification":"PATCH"}
        self.assertIn("EXISTING_PREDECESSOR_REVISION_INVALID:0.3.2",
                      validate_revision_lineage(candidate, existing))

    def test_unhashable_existing_change_classification_fails_closed(self):
        existing = [
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.1",
             "predecessor_revision":None,"change_classification":None},
            {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
             "predecessor_revision":"0.3.1","change_classification":["PATCH"]},
        ]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.2","change_classification":"PATCH"}
        self.assertIn("EXISTING_CHANGE_CLASSIFICATION_INVALID:0.3.2",
                      validate_revision_lineage(candidate, existing))

    def test_unhashable_candidate_change_classification_fails_closed(self):
        existing = [{"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.2",
                     "predecessor_revision":None,"change_classification":None}]
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                     "predecessor_revision":"0.3.2","change_classification":["PATCH"]}
        self.assertIn("CHANGE_CLASSIFICATION_INVALID",
                      validate_revision_lineage(candidate, existing))

    def test_extremely_large_semver_component_fails_closed(self):
        huge_revision = "9" * 5000 + ".0.0"
        candidate = {"contract_id":"NAGAPLAS-CGF-001","revision":huge_revision,
                     "predecessor_revision":None,"change_classification":None}
        self.assertIn("REVISION_SEMVER_INVALID", validate_revision_lineage(candidate, ()))

    def test_candidate_schema_is_valid_and_requires_lineage_fields(self):
        path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "revision-lineage-candidate.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        self.assertTrue(validator.is_valid({"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3",
                                            "predecessor_revision":"0.3.2","change_classification":"PATCH"}))
        self.assertFalse(validator.is_valid({"contract_id":"NAGAPLAS-CGF-001","revision":"0.3.3"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
