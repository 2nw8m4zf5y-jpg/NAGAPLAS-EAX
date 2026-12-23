#!/usr/bin/env python3
"""Run all 28 DDC scenarios against available code; BLOCKED is not acceptance PASS."""
import copy
import json
import subprocess
import sys
from pathlib import Path
from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "validation"))
from run_validation import load, build_registry, validate_suite_key_ids, validate_oracle_bindings

BLOCKERS = {
"DDC-001":"No production DDC Core adapter resolver/invoker; legacy Rev0.3 runner is not v0.2 Core.",
"DDC-002":"No production DDC Core allowlist resolver.",
"DDC-003":"No production DDC Core CaseSpec source-pin gate.",
"DDC-004":"No production DDC Core fixture-freeze orchestrator/evidence store.",
"DDC-005":"No production DDC Core execution-class/scope gate.",
"DDC-006":"No production DDC Core required-domain-scope binding validator.",
"DDC-008":"No DDC Core readiness aggregator.",
"DDC-009":"No DDC Core Auditor-counter derivation.",
"DDC-011":"No DDC Core immutable Observation/Oracle execution boundary.",
"DDC-012":"No production content-addressed immutable EvidenceStore.",
"DDC-013":"No production trusted-head event-chain verifier.",
"DDC-014":"No production EvidenceStore publication/read-back implementation.",
"DDC-015":"No DDC Core freshness/invalidation engine.",
"DDC-016":"No operational Auditor trust-root service or Core verifier to exercise fail-closed behavior.",
"DDC-017":"No externally provisioned Auditor trust root, signer identity, or registry-head verifier.",
"DDC-018":"No DDC Core overall-status/Owner authority aggregator.",
"DDC-019":"No production evidence-store persistence/reload implementation or independent reader.",
"DDC-020":"No DDC Core batch executor with per-case terminal evidence.",
"DDC-021":"No DDC Core attempt/idempotency store.",
"DDC-022":"No DDC Core execution path for end-to-end normative-source immutability."
}

def schema_reject(schema, record, registry):
    try:
        Draft202012Validator(schema, registry=registry).validate(record)
        return False
    except ValidationError:
        return True

def main():
    schemas = {p.name: load(p) for p in (ROOT / "schemas").glob("*.schema.json")}
    registry = build_registry(schemas)
    records = load(ROOT / "validation" / "record-instances.json")
    positive = records["positive"]
    suite = positive["acceptance-suite.schema.json"]
    tests = suite["tests"]
    results = {}

    def add(test_id, status, detail):
        results[test_id] = {"id": test_id, "status": status, "detail": detail}

    observation = copy.deepcopy(positive["observation.schema.json"])
    observation["auditor_verdict"] = "VERIFIED"
    add("DDC-007", "REJECT_RECORD" if schema_reject(
        schemas["observation.schema.json"], observation, registry) else "FAIL",
        "Observation schema rejects an unauthorized Auditor verdict field.")

    oracle = copy.deepcopy(positive["oracle-result.schema.json"])
    oracle["input_bindings"].pop("source_pin_content_sha256")
    add("DDC-010", "REJECT_RECORD" if schema_reject(
        schemas["oracle-result.schema.json"], oracle, registry) else "FAIL",
        "OracleResult schema rejects a missing required source-pin binding.")

    case = copy.deepcopy(positive["case-spec.schema.json"])
    case["execution_class"] = "SOURCE_CAPTURE_ONLY"
    case["execution_scope"] = [{"scope_id": "scope-functional", "scope_kind": "FUNCTIONAL"}]
    add("DDC-023", "REJECT_RECORD" if schema_reject(
        schemas["case-spec.schema.json"], case, registry) else "FAIL",
        "CaseSpec schema rejects FUNCTIONAL scope under SOURCE_CAPTURE_ONLY.")

    event = copy.deepcopy(positive["evidence-event.schema.json"])
    event["previous_event_sha256"] = "1" * 64
    add("DDC-024", "REJECT_RECORD" if schema_reject(
        schemas["evidence-event.schema.json"], event, registry) else "FAIL",
        "Genesis event schema rejects a non-null predecessor.")

    event = copy.deepcopy(positive["evidence-event.schema.json"])
    event["sequence"] = 1
    event["previous_event_sha256"] = None
    add("DDC-025", "REJECT_RECORD" if schema_reject(
        schemas["evidence-event.schema.json"], event, registry) else "FAIL",
        "Non-genesis event schema rejects a null predecessor.")

    suite_bad = copy.deepcopy(suite)
    suite_bad["tests"]["DDC-001"]["id"] = "DDC-002"
    try:
        validate_suite_key_ids(suite_bad)
        status = "FAIL"
    except ValueError:
        status = "REJECT_SUITE"
    add("DDC-026", status, "Semantic suite validator rejects map-key/embedded-ID mismatch.")

    oracle_bad = copy.deepcopy(positive["oracle-result.schema.json"])
    oracle_bad["input_bindings"]["source_pin_content_sha256"] = []
    try:
        validate_oracle_bindings(
            positive["case-spec.schema.json"], positive["run-context.schema.json"],
            positive["fixture-snapshot.schema.json"], positive["observation.schema.json"],
            oracle_bad
        )
        status = "FAIL"
    except (ValueError, KeyError):
        status = "REJECT_RECORD"
    add("DDC-027", status, "Cross-record validator rejects missing source-pin digest binding.")

    probe = ROOT / "validation" / "typecheck_probe.py"
    proc = subprocess.run(
        [sys.executable, "-m", "mypy", "--strict", "--no-incremental", str(probe)],
        cwd=ROOT, text=True, capture_output=True
    )
    add("DDC-028", "PASS" if proc.returncode == 0 else "FAIL",
        "Strict mypy optional-field probe: " + (proc.stdout + proc.stderr).strip())

    for test_id, reason in BLOCKERS.items():
        add(test_id, "BLOCKED", reason)

    ordered = [results[test_id] for test_id in tests]
    if len(ordered) != 28 or len(results) != 28:
        raise SystemExit("FAIL: expected 28 unique scenario results")
    counts = {
        state: sum(1 for item in ordered if item["status"] == state)
        for state in ("PASS", "REJECT_RECORD", "REJECT_SUITE", "BLOCKED", "FAIL")
    }
    report = {
        "suite_id": suite["suite_id"],
        "execution_status": "EXECUTED_WITH_BLOCKERS" if counts["BLOCKED"] else "EXECUTED",
        "acceptance_status": "BLOCKED" if counts["BLOCKED"] or counts["FAIL"] else "PASS",
        "scenario_count": 28,
        "counts": counts,
        "results": ordered
    }
    (ROOT / "acceptance" / "acceptance-results.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({key: value for key, value in report.items() if key != "results"},
                     ensure_ascii=False))
    for item in ordered:
        print(f'{item["id"]} {item["status"]}: {item["detail"]}')
    return 1 if counts["FAIL"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
