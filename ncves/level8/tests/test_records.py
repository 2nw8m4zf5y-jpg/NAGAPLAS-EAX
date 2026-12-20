from __future__ import annotations

import copy
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from ncves.engine.registry import load_json as load_core_json, validate_registry
from ncves.level8.engine.records import SCHEMA_PATH, load_json, load_schema, validate_l8_record, validate_l8_records

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "valid" / "records.json"
CORE_FIXTURE = Path(__file__).resolve().parents[2] / "fixtures" / "valid" / "registry.json"


class Level8RecordSchemaTests(unittest.TestCase):
    def setUp(self):
        self.records = load_json(FIXTURE)
        self.core = load_core_json(CORE_FIXTURE)

    def test_schema_definition_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(load_schema())

    def test_synthetic_l8_records_pass(self):
        self.assertEqual(validate_l8_records(self.records, self.core), [])

    def test_legacy_core_registry_remains_valid_without_migration(self):
        self.assertEqual(validate_registry(self.core), [])
        self.assertEqual(self.core["schema_version"], "0.1.0")

    def test_invalid_research_confidence_is_rejected(self):
        record = copy.deepcopy(self.records[1])
        record["confidence"] = 1.01
        self.assertTrue(validate_l8_record(record))

    def test_duplicate_l8_identity_is_rejected(self):
        records = [copy.deepcopy(item) for item in self.records]
        records.append(copy.deepcopy(records[0]))
        self.assertTrue(any("DUPLICATE_L8_ID" in error for error in validate_l8_records(records)))

    def test_dangling_work_package_dependency_is_rejected(self):
        records = [copy.deepcopy(item) for item in self.records]
        records[0]["dependencies"] = ["WPK-L8-MISSING-001"]
        self.assertTrue(any("DANGLING_WORK_PACKAGE_DEPENDENCY" in error for error in validate_l8_records(records)))

    def test_work_package_dependency_cycle_is_rejected(self):
        first = copy.deepcopy(self.records[0])
        second = copy.deepcopy(first)
        second.update(id="WPK-L8-SCHEMA-002", dependencies=["WPK-L8-SCHEMA-001"])
        first["dependencies"] = ["WPK-L8-SCHEMA-002"]
        self.assertTrue(any("WORK_PACKAGE_DEPENDENCY_CYCLE" in error for error in validate_l8_records([first, second])))

    def test_core_requirement_reference_must_resolve(self):
        record = copy.deepcopy(self.records[1])
        record["requirement_id"] = "REQ-MISSING-001"
        self.assertTrue(any("DANGLING_CORE_REFERENCE" in error for error in validate_l8_records([record], self.core)))

    def test_event_cannot_claim_owner_acceptance_with_engineering_actor(self):
        record = copy.deepcopy(self.records[2])
        record["new_state"] = "OWNER_ACCEPTED"
        self.assertTrue(validate_l8_record(record))


if __name__ == "__main__":
    unittest.main()
