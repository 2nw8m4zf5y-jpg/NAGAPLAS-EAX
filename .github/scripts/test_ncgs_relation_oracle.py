import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from ncgs_relation_oracle import validate_relation_graph

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE_SCHEMA = ROOT / "docs" / "ncgs" / "candidate" / "contract-record-relations-candidate.schema.json"


def relation_schema():
    schema = json.loads(CANDIDATE_SCHEMA.read_text(encoding="utf-8"))
    return schema["properties"]["relations"]["items"]


def edge(relation_id="rel-a", target_id="CONTRACT-B", target_revision="1.0.0",
         source_requirement_id="REQ-A-01", target_requirement_id="REQ-B-02",
         dependency_type="HARD_PREREQUISITE"):
    value = {
        "relation_id": relation_id,
        "relation_type": "IMPLEMENTS",
        "target_id": target_id,
        "target_revision": target_revision,
        "rationale": "The source requirement is realized by the target requirement.",
        "owner": "contract-owner",
        "source_requirement_id": source_requirement_id,
        "target_requirement_id": target_requirement_id,
        "exit_condition": "The pinned target requirement is verified and accepted."
    }
    if dependency_type is not None:
        value["dependency_type"] = dependency_type
    return value


def record(contract_id, revision, relations):
    return {"contract_id": contract_id, "revision": revision, "relations": relations}


class RelationCandidateSchemaTests(unittest.TestCase):
    def test_candidate_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(json.loads(CANDIDATE_SCHEMA.read_text(encoding="utf-8")))

    def test_relation_requires_both_requirement_endpoints_and_exit_condition(self):
        schema = relation_schema()
        validator = Draft202012Validator(schema)
        valid = edge()
        self.assertTrue(validator.is_valid(valid))
        for field in ("source_requirement_id", "target_requirement_id", "exit_condition"):
            with self.subTest(field=field):
                missing = dict(valid)
                missing.pop(field)
                self.assertFalse(validator.is_valid(missing))

    def test_required_relation_strings_reject_whitespace_only_values(self):
        validator = Draft202012Validator(relation_schema())
        for field in ("relation_id", "rationale", "owner", "source_requirement_id",
                      "target_requirement_id", "exit_condition"):
            with self.subTest(field=field):
                invalid = edge()
                invalid[field] = "   "
                self.assertFalse(validator.is_valid(invalid))

    def test_target_revision_is_semver_pinned(self):
        validator = Draft202012Validator(relation_schema())
        self.assertTrue(validator.is_valid(edge(target_revision="2.4.1")))
        self.assertFalse(validator.is_valid(edge(target_revision="latest")))
        self.assertFalse(validator.is_valid(edge(target_revision="2.4")))

    def test_dependency_type_remains_optional_pending_literal_policy_resolution(self):
        validator = Draft202012Validator(relation_schema())
        self.assertTrue(validator.is_valid(edge(dependency_type=None)))

    def test_relation_unknown_property_policy_is_not_silently_closed(self):
        schema = relation_schema()
        self.assertNotIn("additionalProperties", schema)


class RelationGraphOracleTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            record("CONTRACT-A", "1.0.0", [edge()]),
            record("CONTRACT-B", "1.0.0", [])
        ]
        self.requirements = {
            ("CONTRACT-A", "1.0.0"): {"REQ-A-01"},
            ("CONTRACT-B", "1.0.0"): {"REQ-B-02"}
        }

    def test_valid_versioned_relation_graph_has_no_errors(self):
        self.assertEqual(validate_relation_graph(self.records, self.requirements), [])

    def test_missing_source_requirement_is_detected(self):
        self.records[0]["relations"][0]["source_requirement_id"] = "REQ-MISSING"
        self.assertTrue(any(x.startswith("SOURCE_REQUIREMENT_NOT_FOUND:") for x in
                            validate_relation_graph(self.records, self.requirements)))

    def test_missing_target_requirement_is_detected(self):
        self.records[0]["relations"][0]["target_requirement_id"] = "REQ-MISSING"
        self.assertTrue(any(x.startswith("TARGET_REQUIREMENT_NOT_FOUND:") for x in
                            validate_relation_graph(self.records, self.requirements)))

    def test_exact_target_revision_must_exist(self):
        self.records[0]["relations"][0]["target_revision"] = "2.0.0"
        self.assertIn("TARGET_CONTRACT_REVISION_NOT_FOUND:CONTRACT-B@2.0.0",
                      validate_relation_graph(self.records, self.requirements))

    def test_duplicate_relation_ids_are_global_not_just_per_record(self):
        self.records[1]["relations"] = [edge(relation_id="rel-a", target_id="CONTRACT-A",
                                              target_requirement_id="REQ-A-01")]
        self.assertIn("DUPLICATE_RELATION_ID:rel-a",
                      validate_relation_graph(self.records, self.requirements))

    def test_hard_prerequisite_cycle_is_detected_as_scc(self):
        self.records[1]["relations"] = [edge(
            relation_id="rel-b", target_id="CONTRACT-A",
            source_requirement_id="REQ-B-02", target_requirement_id="REQ-A-01")]
        errors = validate_relation_graph(self.records, self.requirements)
        self.assertIn("HARD_PREREQUISITE_CYCLE:CONTRACT-A@1.0.0,CONTRACT-B@1.0.0", errors)

    def test_non_hard_relation_cycle_is_not_misclassified_as_prerequisite_cycle(self):
        self.records[0]["relations"][0]["dependency_type"] = "OPTIONAL_RELATIONSHIP"
        self.records[1]["relations"] = [edge(
            relation_id="rel-b", target_id="CONTRACT-A",
            source_requirement_id="REQ-B-02", target_requirement_id="REQ-A-01",
            dependency_type="OPTIONAL_RELATIONSHIP")]
        errors = validate_relation_graph(self.records, self.requirements)
        self.assertFalse(any(x.startswith("HARD_PREREQUISITE_CYCLE:") for x in errors))

    def test_hard_prerequisite_self_loop_is_detected(self):
        self.records[0]["relations"][0]["target_id"] = "CONTRACT-A"
        self.records[0]["relations"][0]["target_requirement_id"] = "REQ-A-01"
        errors = validate_relation_graph(self.records, self.requirements)
        self.assertIn("HARD_PREREQUISITE_CYCLE:CONTRACT-A@1.0.0", errors)

    def test_large_hard_prerequisite_chain_is_processed_without_recursion(self):
        count = 1200
        records = []
        requirements = {}
        for i in range(count):
            contract_id = f"CONTRACT-{i:04d}"
            revision = "1.0.0"
            requirement_id = f"REQ-{i:04d}"
            requirements[(contract_id, revision)] = {requirement_id}
            relations = []
            if i + 1 < count:
                relations.append(edge(
                    relation_id=f"rel-{i:04d}",
                    target_id=f"CONTRACT-{i + 1:04d}",
                    target_revision=revision,
                    source_requirement_id=requirement_id,
                    target_requirement_id=f"REQ-{i + 1:04d}"
                ))
            records.append(record(contract_id, revision, relations))
        self.assertEqual(validate_relation_graph(records, requirements), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
