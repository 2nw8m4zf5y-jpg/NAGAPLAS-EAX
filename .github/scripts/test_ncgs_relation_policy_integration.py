import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[2]
CANDIDATE=ROOT/"docs"/"ncgs"/"candidate"

def load(name):
    return json.loads((CANDIDATE/name).read_text(encoding="utf-8"))

def relation_item(schema):
    return schema["properties"]["relations"]["items"]

def edge():
    return {"relation_id":"rel-1","relation_type":"IMPLEMENTS","target_id":"CONTRACT-B",
      "target_revision":"1.0.0","rationale":"Connects a source requirement to a target.",
      "owner":"owner","source_requirement_id":"REQ-A","target_requirement_id":"REQ-B",
      "exit_condition":"The target requirement is verified."}

class IntegratedRelationSchemaTests(unittest.TestCase):
    def test_both_integrated_schemas_are_draft_2020_12_valid(self):
        for name in ("contract-record-relations-strict.schema.json",
                     "contract-record-relations-namespaced-extensions.schema.json"):
            with self.subTest(name=name):
                Draft202012Validator.check_schema(load(name))

    def test_both_integrated_schemas_require_all_relation_completeness_fields(self):
        for name in ("contract-record-relations-strict.schema.json",
                     "contract-record-relations-namespaced-extensions.schema.json"):
            validator=Draft202012Validator(relation_item(load(name)))
            valid=edge()
            self.assertTrue(validator.is_valid(valid))
            for field in ("source_requirement_id","target_requirement_id","exit_condition"):
                with self.subTest(name=name,field=field):
                    missing=dict(valid); missing.pop(field)
                    self.assertFalse(validator.is_valid(missing))

    def test_strict_integrated_schema_rejects_unknown_relation_fields(self):
        validator=Draft202012Validator(relation_item(load("contract-record-relations-strict.schema.json")))
        value=edge(); value["unexpected"]="x"
        self.assertFalse(validator.is_valid(value))

    def test_namespaced_integrated_schema_rejects_unknown_direct_relation_fields(self):
        validator=Draft202012Validator(relation_item(load("contract-record-relations-namespaced-extensions.schema.json")))
        value=edge(); value["unexpected"]="x"
        self.assertFalse(validator.is_valid(value))

    def test_namespaced_integrated_schema_accepts_x_extension(self):
        validator=Draft202012Validator(relation_item(load("contract-record-relations-namespaced-extensions.schema.json")))
        value=edge(); value["extensions"]={"x-nagaplas.example":{"flag":True}}
        self.assertTrue(validator.is_valid(value))

    def test_namespaced_integrated_schema_rejects_unregistered_extension_key(self):
        validator=Draft202012Validator(relation_item(load("contract-record-relations-namespaced-extensions.schema.json")))
        value=edge(); value["extensions"]={"vendor":{"flag":True}}
        self.assertFalse(validator.is_valid(value))

    def test_integrated_candidates_retain_ai_provenance_minimum_lengths(self):
        for name in ("contract-record-relations-strict.schema.json",
                     "contract-record-relations-namespaced-extensions.schema.json"):
            schema=load(name)
            ai=schema["properties"]["ai_provenance"]
            self.assertEqual(ai["properties"]["provider"].get("minLength"),1)
            self.assertEqual(ai["properties"]["model_version"].get("minLength"),1)
            call=ai["properties"]["tool_calls"]["items"]
            self.assertEqual(call["properties"]["call_id"].get("minLength"),1)
            self.assertEqual(call["properties"]["tool_name"].get("minLength"),1)

    def test_dependency_type_remains_optional_in_both_integrated_candidates(self):
        for name in ("contract-record-relations-strict.schema.json",
                     "contract-record-relations-namespaced-extensions.schema.json"):
            schema=relation_item(load(name))
            self.assertNotIn("dependency_type",schema["required"])
            value=edge()
            self.assertTrue(Draft202012Validator(schema).is_valid(value))

    def test_integrated_candidates_are_closed_at_relation_object_boundary(self):
        strict=relation_item(load("contract-record-relations-strict.schema.json"))
        namespaced=relation_item(load("contract-record-relations-namespaced-extensions.schema.json"))
        self.assertIs(strict.get("additionalProperties"),False)
        self.assertIs(namespaced.get("additionalProperties"),False)


if __name__=="__main__":
    unittest.main(verbosity=2)
