import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = ROOT / "docs" / "ncgs" / "source" / "schemas"
SOURCE_EVENT = ROOT / "docs" / "ncgs" / "candidate" / "contract-transition-event.schema.json"
POLICY_ROOT = ROOT / "docs" / "ncgs" / "candidate" / "schema-policy"

OBJECTS = [
    ("baseline-manifest.schema.json", "properties/contracts/items", True),
    ("contract-record.schema.json", "properties/ai_provenance", True),
    ("contract-record.schema.json", "properties/ai_provenance/properties/tool_calls/items", True),
    ("contract-record.schema.json", "properties/relations/items", True),
    ("delegation-record.schema.json", "properties/scope/items", True),
    ("delegation-record.schema.json", "properties/signature", True),
    ("evidence-bundle.schema.json", "properties/source_identity", True),
    ("evidence-bundle.schema.json", "properties/execution", True),
    ("evidence-bundle.schema.json", "properties/artifact_refs/items", True),
    ("evidence-bundle.schema.json", "properties/ai_provenance", False),
    ("evidence-bundle.schema.json", "properties/ai_provenance/properties/tool_calls/items", False),
    ("human-review-attestation.schema.json", "properties/checklist_results/items", True),
    ("human-review-attestation.schema.json", "properties/signature", True),
]


def load_schema(policy, name):
    if policy == "source":
        path = SOURCE_EVENT if name == "contract-transition-event.schema.json" else SOURCE_DIR / name
    else:
        path = POLICY_ROOT / policy / name
    return json.loads(path.read_text(encoding="utf-8"))


def at_pointer(schema, pointer):
    value = schema
    for part in pointer.split("/"):
        value = value[part]
    return value


def _string_value(schema):
    fmt = schema.get("format")
    if fmt == "date-time":
        candidates = ["2026-12-14T00:00:00Z"]
    elif fmt == "uri":
        candidates = ["https://example.test/artifact"]
    elif fmt == "date":
        candidates = ["2026-12-14"]
    else:
        pattern = schema.get("pattern", "")
        if "a-f0-9" in pattern and "64" in pattern:
            candidates = ["a" * 64]
        elif "a-f0-9" in pattern and "40" in pattern:
            candidates = ["a" * 40]
        elif "A-Z" in pattern:
            candidates = ["CONTRACT-A"]
        elif "0-9" in pattern and "\\." in pattern:
            candidates = ["1.0.0"]
        else:
            candidates = [
                "value", "x", "CONTRACT-A", "1.0.0", "a" * 64, "a" * 40,
                "https://example.test/artifact", "2026-12-14T00:00:00Z",
                "Ed25519", "PASS", "SUCCESS", "HARD_PREREQUISITE"
            ]
    candidates += ["A" * max(1, schema.get("minLength", 1)), "x" * max(1, schema.get("minLength", 1))]
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    for candidate in candidates:
        if validator.is_valid(candidate):
            return candidate
    raise AssertionError(f"No valid string fixture for schema: {schema}")


def minimal_instance(schema):
    if not schema:
        return "value"
    if "const" in schema:
        return copy.deepcopy(schema["const"])
    if "enum" in schema:
        return copy.deepcopy(schema["enum"][0])
    kind = schema.get("type")
    if isinstance(kind, list):
        for option in kind:
            if option == "null":
                return None
            candidate_schema = dict(schema)
            candidate_schema["type"] = option
            try:
                return minimal_instance(candidate_schema)
            except AssertionError:
                continue
    if kind is None and "properties" in schema:
        kind = "object"
    if kind == "object":
        props = schema.get("properties", {})
        return {key: minimal_instance(props[key]) for key in schema.get("required", [])}
    if kind == "array":
        count = schema.get("minItems", 0)
        return [minimal_instance(schema["items"]) for _ in range(count)]
    if kind == "string":
        return _string_value(schema)
    if kind == "integer":
        return schema.get("minimum", 0)
    if kind == "number":
        return schema.get("minimum", 0)
    if kind == "boolean":
        return False
    if kind == "null":
        return None
    if "oneOf" in schema:
        for option in schema["oneOf"]:
            try:
                candidate = minimal_instance(option)
                if Draft202012Validator(schema, format_checker=FormatChecker()).is_valid(candidate):
                    return candidate
            except (AssertionError, KeyError):
                continue
    raise AssertionError(f"Unsupported fixture schema: {schema}")


class NestedSchemaExtensionPolicyTests(unittest.TestCase):
    def test_source_has_exactly_eleven_open_and_two_already_closed_nested_objects(self):
        open_paths = []
        closed_paths = []
        for name, pointer, expected_open in OBJECTS:
            nested = at_pointer(load_schema("source", name), pointer)
            (open_paths if nested.get("additionalProperties") is not False else closed_paths).append(
                f"{name}#/{pointer}"
            )
        self.assertEqual(len(open_paths), 11)
        self.assertEqual(len(closed_paths), 2)
        self.assertTrue(all(path in open_paths for name, pointer, is_open in OBJECTS
                            for path in ([f"{name}#/{pointer}"] if is_open else [])))

    def test_current_source_accepts_unknown_direct_properties_on_all_eleven_open_objects(self):
        for name, pointer, is_open in OBJECTS:
            if not is_open:
                continue
            with self.subTest(schema=name, pointer=pointer):
                nested = at_pointer(load_schema("source", name), pointer)
                fixture = minimal_instance(nested)
                self.assertTrue(Draft202012Validator(nested, format_checker=FormatChecker()).is_valid(fixture))
                fixture["__unexpected_field__"] = "unrecognized"
                self.assertTrue(Draft202012Validator(nested, format_checker=FormatChecker()).is_valid(fixture))

    def test_strict_candidate_rejects_unknown_direct_properties_on_all_thirteen_objects(self):
        for name, pointer, _ in OBJECTS:
            with self.subTest(schema=name, pointer=pointer):
                nested = at_pointer(load_schema("strict", name), pointer)
                fixture = minimal_instance(nested)
                fixture["__unexpected_field__"] = "unrecognized"
                self.assertFalse(Draft202012Validator(nested, format_checker=FormatChecker()).is_valid(fixture))

    def test_namespaced_candidate_rejects_unknown_direct_properties_on_all_thirteen_objects(self):
        for name, pointer, _ in OBJECTS:
            with self.subTest(schema=name, pointer=pointer):
                nested = at_pointer(load_schema("namespaced-extensions", name), pointer)
                fixture = minimal_instance(nested)
                fixture["__unexpected_field__"] = "unrecognized"
                self.assertFalse(Draft202012Validator(nested, format_checker=FormatChecker()).is_valid(fixture))

    def test_namespaced_candidate_accepts_x_namespaced_extension_on_all_thirteen_objects(self):
        for name, pointer, _ in OBJECTS:
            with self.subTest(schema=name, pointer=pointer):
                nested = at_pointer(load_schema("namespaced-extensions", name), pointer)
                fixture = minimal_instance(nested)
                fixture["extensions"] = {"x-nagaplas.example": {"feature_flag": True}}
                self.assertTrue(Draft202012Validator(nested, format_checker=FormatChecker()).is_valid(fixture))

    def test_namespaced_candidate_rejects_unregistered_extension_key_on_all_thirteen_objects(self):
        for name, pointer, _ in OBJECTS:
            with self.subTest(schema=name, pointer=pointer):
                nested = at_pointer(load_schema("namespaced-extensions", name), pointer)
                fixture = minimal_instance(nested)
                fixture["extensions"] = {"vendor": {"feature_flag": True}}
                self.assertFalse(Draft202012Validator(nested, format_checker=FormatChecker()).is_valid(fixture))

    def test_strict_candidate_does_not_add_an_extension_escape_hatch(self):
        for name, pointer, _ in OBJECTS:
            with self.subTest(schema=name, pointer=pointer):
                nested = at_pointer(load_schema("strict", name), pointer)
                fixture = minimal_instance(nested)
                fixture["extensions"] = {"x-nagaplas.example": True}
                self.assertFalse(Draft202012Validator(nested, format_checker=FormatChecker()).is_valid(fixture))

    def test_all_fourteen_candidate_schemas_are_valid_draft_2020_12(self):
        for policy in ("strict", "namespaced-extensions"):
            for path in (POLICY_ROOT / policy).glob("*.schema.json"):
                with self.subTest(path=str(path)):
                    Draft202012Validator.check_schema(json.loads(path.read_text(encoding="utf-8")))

    def test_conditional_and_union_schema_fragments_are_not_mistaken_for_data_objects(self):
        for policy in ("strict", "namespaced-extensions"):
            source_event = load_schema("source", "contract-transition-event.schema.json")
            candidate_event = load_schema(policy, "contract-transition-event.schema.json")
            self.assertEqual(source_event.get("allOf"), candidate_event.get("allOf"))
            self.assertEqual(source_event.get("oneOf"), candidate_event.get("oneOf"))
            source_record = load_schema("source", "contract-record.schema.json")
            candidate_record = load_schema(policy, "contract-record.schema.json")
            self.assertEqual(source_record.get("allOf"), candidate_record.get("allOf"))

    def test_source_ai_provenance_schema_drift_is_characterized(self):
        record = load_schema("source", "contract-record.schema.json")
        evidence = load_schema("source", "evidence-bundle.schema.json")
        a = at_pointer(record, "properties/ai_provenance")
        b = at_pointer(evidence, "properties/ai_provenance")
        self.assertEqual(a["required"], b["required"])
        self.assertIsNot(a.get("additionalProperties"), False)
        self.assertIs(b.get("additionalProperties"), False)
        for field in ("provider", "model_version"):
            self.assertNotIn("minLength", a["properties"][field])
            self.assertEqual(b["properties"][field].get("minLength"), 1)
        a_call = at_pointer(record, "properties/ai_provenance/properties/tool_calls/items")
        b_call = at_pointer(evidence, "properties/ai_provenance/properties/tool_calls/items")
        for field in ("call_id", "tool_name"):
            self.assertNotIn("minLength", a_call["properties"][field])
            self.assertEqual(b_call["properties"][field].get("minLength"), 1)
        self.assertIsNot(a_call.get("additionalProperties"), False)
        self.assertIs(b_call.get("additionalProperties"), False)

    def test_both_candidate_policies_harmonize_duplicate_ai_provenance_shapes(self):
        for policy in ("strict", "namespaced-extensions"):
            record = load_schema(policy, "contract-record.schema.json")
            evidence = load_schema(policy, "evidence-bundle.schema.json")
            a = at_pointer(record, "properties/ai_provenance")
            b = at_pointer(evidence, "properties/ai_provenance")
            self.assertEqual(a["required"], b["required"])
            self.assertEqual(a["properties"], b["properties"])
            self.assertEqual(a.get("additionalProperties"), b.get("additionalProperties"))
            a_call = at_pointer(record, "properties/ai_provenance/properties/tool_calls/items")
            b_call = at_pointer(evidence, "properties/ai_provenance/properties/tool_calls/items")
            self.assertEqual(a_call["required"], b_call["required"])
            self.assertEqual(a_call["properties"], b_call["properties"])
            self.assertEqual(a_call.get("additionalProperties"), b_call.get("additionalProperties"))

    def test_signature_object_shapes_are_identical_across_delegation_and_attestation(self):
        delegation = load_schema("source", "delegation-record.schema.json")
        attestation = load_schema("source", "human-review-attestation.schema.json")
        a = at_pointer(delegation, "properties/signature")
        b = at_pointer(attestation, "properties/signature")
        self.assertEqual(a["required"], b["required"])
        self.assertEqual(a["properties"], b["properties"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
