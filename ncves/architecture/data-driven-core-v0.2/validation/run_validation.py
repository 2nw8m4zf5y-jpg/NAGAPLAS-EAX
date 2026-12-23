#!/usr/bin/env python3
"""NCVES DDC v0.2 schema/semantic fixture validator; not an SUT test runner."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")


def no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON object key: " + key)
        out[key] = value
    return out


def load(path):
    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=no_duplicates,
    )


def is_sha256(value):
    return isinstance(value, str) and SHA256_RE.fullmatch(value) is not None


def canonical_digest(value):
    raw = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def oracle_binding_valid(records):
    case = records["case_spec"]
    result = records["oracle_result"]
    fixture = records["fixture_snapshot"]
    observation = records["observation"]
    run = records["run_context"]

    pins = [pin.get("content_sha256") for pin in case["source_pins"]]
    if not pins or any(not is_sha256(value) for value in pins):
        return False

    bindings = result["input_bindings"]
    bound_pins = bindings["source_pin_content_sha256"]
    return (
        result["case_id"] == case["case_id"] == observation["case_id"]
        and result["run_id"] == run["run_id"] == observation["run_id"]
        and all(is_sha256(value) for value in bound_pins)
        and sorted(bound_pins) == sorted(pins)
        and is_sha256(bindings["fixture_sha256"])
        and bindings["fixture_sha256"] == fixture["sha256"] == observation["fixture_sha256"]
        and is_sha256(bindings["observation_sha256"])
        and bindings["observation_sha256"] == canonical_digest(observation)
    )


def positive_rule(fixture):
    rule = fixture["rule"]
    if rule == "V-01":
        return (
            fixture["execution_class"] != "SOURCE_CAPTURE_ONLY"
            or all(
                item["scope_kind"] != "FUNCTIONAL"
                for item in fixture["execution_scope"]
            )
        )
    if rule == "V-02":
        sequence = fixture["sequence"]
        predecessor = fixture["previous_event_sha256"]
        return (
            (sequence == 0 and predecessor is None)
            or (sequence >= 1 and is_sha256(predecessor))
        )
    if rule == "V-03":
        return fixture["key"] == fixture["test"]["id"]
    if rule == "V-04":
        return (
            "content_sha256" not in fixture["source_pin"]
            and "uri" not in fixture["artifact_ref"]
        )
    if rule == "V-05":
        return oracle_binding_valid(fixture["records"])
    return False


def negative_rule(fixture):
    rule = fixture["rule"]
    if rule == "V-01":
        return (
            fixture["execution_class"] == "SOURCE_CAPTURE_ONLY"
            and any(
                item["scope_kind"] == "FUNCTIONAL"
                for item in fixture["execution_scope"]
            )
        )
    if rule == "V-02":
        sequence = fixture["sequence"]
        predecessor = fixture["previous_event_sha256"]
        return not (
            (sequence == 0 and predecessor is None)
            or (sequence >= 1 and is_sha256(predecessor))
        )
    if rule == "V-03":
        if "raw_json" in fixture:
            try:
                json.loads(fixture["raw_json"], object_pairs_hook=no_duplicates)
            except ValueError:
                return True
            return False
        return fixture["key"] != fixture["test"]["id"]
    if rule == "V-04":
        return not is_sha256(fixture["source_pin"].get("content_sha256"))
    if rule == "V-05":
        return not oracle_binding_valid(fixture["records"])
    return False


def main():
    schema_dir = ROOT / "schemas"
    schemas = {
        path.name: load(path)
        for path in sorted(schema_dir.glob("*.schema.json"))
    }
    if not schemas:
        raise RuntimeError("no JSON Schema files found")

    resources = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema))
        for schema in schemas.values()
    )
    for schema in schemas.values():
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, registry=resources)

    fixture_set = load(ROOT / "validation" / "fixtures.json")
    failed = []

    for fixture in fixture_set["positive"]:
        if not positive_rule(fixture):
            failed.append(fixture["id"])

    for fixture in fixture_set["negative"]:
        if not negative_rule(fixture):
            failed.append(fixture["id"])

    suite = load(ROOT / "acceptance" / "acceptance-tests.json")
    tests = suite["tests"]
    if set(tests) != {item["id"] for item in tests.values()}:
        failed.append("SUITE_KEY_ID")

    if failed:
        print("FAIL", failed)
        return 1

    print(
        f"PASS: {len(schemas)} Draft 2020-12 schemas; "
        f"{len(fixture_set['positive'])} positive + "
        f"{len(fixture_set['negative'])} negative fixtures; "
        f"{len(tests)} unique acceptance IDs"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
