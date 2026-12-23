#!/usr/bin/env python3
"""Complete DDC v0.2 schema-instance and semantic validator; not production Core."""
from __future__ import annotations
import copy
import hashlib
import json
import re
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
VALIDATION_DIR = ROOT / "validation"
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
RECORD_SCHEMA_NAMES = (
    "case-spec.schema.json", "run-context.schema.json",
    "fixture-snapshot.schema.json", "observation.schema.json",
    "oracle-result.schema.json", "evidence-event.schema.json",
    "acceptance-suite.schema.json",
)

def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key: " + key)
        result[key] = value
    return result

def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)

def canonical_digest(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def set_path(target: dict, path: list, value: Any) -> None:
    node = target
    for part in path[:-1]:
        node = node[part]
    node[path[-1]] = value

def all_refs(node: Any):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref" and isinstance(value, str):
                yield value
            else:
                yield from all_refs(value)
    elif isinstance(node, list):
        for value in node:
            yield from all_refs(value)

def build_registry(schemas):
    return Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema))
        for schema in schemas.values()
    )

def resolve_every_ref(schemas, registry):
    count = 0
    for schema in schemas.values():
        resolver = registry.resolver(base_uri=schema["$id"])
        for ref in all_refs(schema):
            resolver.lookup(ref)
            count += 1
    return count

def validate_suite_key_ids(suite):
    tests = suite.get("tests")
    if not isinstance(tests, dict):
        raise ValueError("acceptance suite tests must be an object")
    for key, test in tests.items():
        if not isinstance(test, dict) or key != test.get("id"):
            raise ValueError("acceptance suite key/id mismatch: " + key)

def validate_oracle_bindings(case, run, fixture, observation, oracle):
    pins = [pin.get("content_sha256") for pin in case["source_pins"]]
    if not pins or any(not isinstance(value, str) or not SHA256_RE.fullmatch(value) for value in pins):
        raise ValueError("CaseSpec source pins require valid content_sha256")
    bindings = oracle["input_bindings"]
    bound = bindings["source_pin_content_sha256"]
    if not isinstance(bound, list) or sorted(bound) != sorted(pins):
        raise ValueError("Oracle source-pin bindings differ from CaseSpec")
    if oracle["case_id"] != case["case_id"] or observation["case_id"] != case["case_id"]:
        raise ValueError("case identity mismatch")
    if oracle["run_id"] != run["run_id"] or observation["run_id"] != run["run_id"]:
        raise ValueError("run identity mismatch")
    if bindings["fixture_sha256"] != fixture["sha256"] or observation["fixture_sha256"] != fixture["sha256"]:
        raise ValueError("fixture digest mismatch")
    if bindings["observation_sha256"] != canonical_digest(observation):
        raise ValueError("observation digest mismatch")

def validate_complete_records(schemas, registry, records):
    positive = records["positive"]
    for name in RECORD_SCHEMA_NAMES:
        validator = Draft202012Validator(
            schemas[name], registry=registry, format_checker=FormatChecker()
        )
        errors = list(validator.iter_errors(positive[name]))
        if errors:
            raise AssertionError(
                "positive " + name + " rejected: " +
                "; ".join(error.message for error in errors)
            )
    validate_suite_key_ids(positive["acceptance-suite.schema.json"])
    validate_oracle_bindings(
        positive["case-spec.schema.json"], positive["run-context.schema.json"],
        positive["fixture-snapshot.schema.json"], positive["observation.schema.json"],
        positive["oracle-result.schema.json"]
    )
    rejected = 0
    for name, mutation in records["negative_mutations"].items():
        candidate = copy.deepcopy(positive[name])
        if name == "acceptance-suite.schema.json":
            candidate["tests"][mutation["semantic_key"]]["id"] = mutation["embedded_id"]
            Draft202012Validator(
                schemas[name], registry=registry, format_checker=FormatChecker()
            ).validate(candidate)
            try:
                validate_suite_key_ids(candidate)
            except ValueError:
                rejected += 1
            else:
                raise AssertionError("suite key/id mismatch accepted")
            continue
        set_path(candidate, mutation["path"], mutation["value"])
        if "also" in mutation:
            set_path(candidate, mutation["also"]["path"], mutation["also"]["value"])
        try:
            Draft202012Validator(
                schemas[name], registry=registry, format_checker=FormatChecker()
            ).validate(candidate)
        except ValidationError:
            rejected += 1
        else:
            raise AssertionError("negative instance unexpectedly accepted: " + name)
    return len(RECORD_SCHEMA_NAMES), rejected

def validate_legacy_fixtures(data):
    sha = re.compile(r"^[a-f0-9]{64}$")
    def unique_pairs(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("duplicate key")
            out[key] = value
        return out
    def oracle_valid(records):
        case = records["case_spec"]; result = records["oracle_result"]
        fixture = records["fixture_snapshot"]; observation = records["observation"]
        run = records["run_context"]; pins = [p.get("content_sha256") for p in case["source_pins"]]
        bindings = result["input_bindings"]
        return (
            bool(pins) and all(isinstance(x, str) and sha.fullmatch(x) for x in pins)
            and sorted(bindings["source_pin_content_sha256"]) == sorted(pins)
            and result["case_id"] == case["case_id"] == observation["case_id"]
            and result["run_id"] == run["run_id"] == observation["run_id"]
            and bindings["fixture_sha256"] == fixture["sha256"] == observation["fixture_sha256"]
            and bindings["observation_sha256"] == canonical_digest(observation)
        )
    def valid(f, positive):
        rule = f["rule"]
        if rule == "V-01":
            ok = f["execution_class"] != "SOURCE_CAPTURE_ONLY" or all(
                item["scope_kind"] != "FUNCTIONAL" for item in f["execution_scope"])
        elif rule == "V-02":
            ok = ((f["sequence"] == 0 and f["previous_event_sha256"] is None)
                  or (f["sequence"] >= 1 and isinstance(f["previous_event_sha256"], str)
                      and sha.fullmatch(f["previous_event_sha256"])))
        elif rule == "V-03":
            if "raw_json" in f:
                try:
                    json.loads(f["raw_json"], object_pairs_hook=unique_pairs)
                    duplicate = False
                except ValueError:
                    duplicate = True
                return duplicate if not positive else not duplicate
            else:
                ok = f["key"] == f["test"]["id"]
        elif rule == "V-04":
            if positive:
                return "content_sha256" not in f["source_pin"] and "uri" not in f["artifact_ref"]
            else:
                return not bool(sha.fullmatch(f["source_pin"].get("content_sha256", "")))
        elif rule == "V-05":
            ok = oracle_valid(f["records"])
        else:
            ok = False
        return ok if positive else not ok
    for fixture in data["positive"]:
        if not valid(fixture, True):
            raise AssertionError("positive fixture failed: " + fixture["id"])
    for fixture in data["negative"]:
        if not valid(fixture, False):
            raise AssertionError("negative fixture failed: " + fixture["id"])
    return len(data["positive"]), len(data["negative"])

def main():
    schemas = {path.name: load(path) for path in sorted(SCHEMA_DIR.glob("*.schema.json"))}
    for schema in schemas.values():
        Draft202012Validator.check_schema(schema)
    registry = build_registry(schemas)
    ref_count = resolve_every_ref(schemas, registry)
    records = load(VALIDATION_DIR / "record-instances.json")
    positive_count, negative_count = validate_complete_records(schemas, registry, records)
    legacy = load(VALIDATION_DIR / "fixtures.json")
    legacy_positive, legacy_negative = validate_legacy_fixtures(legacy)
    suite_count = len(records["positive"]["acceptance-suite.schema.json"]["tests"])
    print(f"PASS: {len(schemas)} Draft 2020-12 schemas; {ref_count} $ref occurrences resolved")
    print(f"PASS: {positive_count}/{positive_count} complete positive record instances")
    print(f"PASS: {negative_count}/{negative_count} complete negative record mutations rejected")
    print(f"PASS: {legacy_positive} positive + {legacy_negative} negative legacy fixtures")
    print(f"PASS: {suite_count} acceptance IDs loaded; key/id equality enforced")
    print("LIMIT: schema/record conformance only; not production DDC Core runtime.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
