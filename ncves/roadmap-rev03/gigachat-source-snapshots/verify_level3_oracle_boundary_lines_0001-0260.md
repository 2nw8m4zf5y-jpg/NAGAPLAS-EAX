#!/usr/bin/env python3
"""Level-3 fail-closed and oracle-boundary verification across all 250 NCVES cases."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

EXPECTED_CASES = 250
EXPECTED_ORACLE_AUTHOR = "Independent Auditor for independent verification; Engineering Assistant is specification author only."
EXPECTED_CLASS = {
    "SUT_EXECUTED": "SUT_EXECUTION",
    "CONTROL_OBSERVED": "CONTROL_OBSERVATION",
    "SOURCE_CAPTURE_ONLY": "SOURCE_CAPTURE",
}
ZERO_COUNTERS = ("failures", "errors", "skipped", "expected_failures", "unexpected_successes")

def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()

AUDITOR_CLAIM_FIELDS = frozenset({
    "author_role", "actor", "source_plugin", "authored", "executed", "verified",
    "verdict_issued", "accepted", "owner_accepted", "owner_acceptance",
    "test_id", "auditor_record_ref", "evidence_digest", "source_commit_sha",
    "manifest_revision", "manifest_blob_sha", "register_blob_sha", "schema_revision",
    "lifecycle_stage", "verdict", "signature", "trust_root_id", "supersedes",
})

def is_auditor_lifecycle_claim(payload: dict[str, Any]) -> bool:
    return bool(AUDITOR_CLAIM_FIELDS.intersection(payload))

def validate_auditor_evidence_records(
    records: list[dict[str, Any]],
    tests: list[dict[str, Any]],
    source_commit: str | None,
    manifest_revision: str | None,
    manifest_blob_sha: str,
    register_blob_sha: str,
) -> list[str]:
    """Fail closed: no Auditor trust root or independently controlled registry is configured."""
    errors: list[str] = []
    by_id = {item.get("test_id"): item for item in tests if isinstance(item.get("test_id"), str)}
    seen: dict[str, dict[str, Any]] = {}
    for record in records:
        envelope_id = record.get("envelope_test_id")
        payload = record.get("payload")
        if not isinstance(envelope_id, str) or envelope_id not in by_id:
            errors.append(f"{envelope_id!r}: unknown or unregistered envelope test_id")
            continue
        if by_id[envelope_id].get("oracle_author") != EXPECTED_ORACLE_AUTHOR:
            errors.append(f"{envelope_id}: case is not assigned to Independent Auditor")
        if envelope_id in seen:
            errors.append(f"{envelope_id}: duplicate or conflicting Auditor evidence records are forbidden")
        else:
            seen[envelope_id] = record
        if not isinstance(payload, dict):
            errors.append(f"{envelope_id}: Auditor evidence payload must be an object")
            continue
        if "test_id" in payload:
            if payload.get("test_id") != envelope_id:
                errors.append(f"{envelope_id}: nested test_id override or disagreement")
            else:
                errors.append(f"{envelope_id}: nested test_id is forbidden; envelope owns case identity")
        if not payload.get("auditor_record_ref"):
            errors.append(f"{envelope_id}: missing immutable Auditor-origin record reference")
        digest = payload.get("evidence_digest")
        if not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            errors.append(f"{envelope_id}: missing or malformed evidence SHA-256 digest")
        if payload.get("source_commit_sha") != source_commit:
            errors.append(f"{envelope_id}: source commit binding mismatch")
        if payload.get("manifest_revision") != manifest_revision or payload.get("manifest_blob_sha") != manifest_blob_sha:
            errors.append(f"{envelope_id}: active manifest binding mismatch")
        if payload.get("register_blob_sha") != register_blob_sha:
            errors.append(f"{envelope_id}: frozen-register binding mismatch")
        if not payload.get("schema_revision"):
            errors.append(f"{envelope_id}: missing oracle evidence schema revision")
        if payload.get("owner_accepted") is True or payload.get("owner_acceptance") is True:
            errors.append(f"{envelope_id}: owner acceptance cannot be asserted by Engineering or Auditor evidence")
        if payload.get("accepted") is True and payload.get("verdict_issued") is not True:
            errors.append(f"{envelope_id}: independent acceptance requires an issued case verdict")
        if payload.get("supersedes"):
            errors.append(f"{envelope_id}: supersession is unsupported by the active evidence schema")
        errors.append(
            f"{envelope_id}: BLOCKED; no independently verified Auditor trust root or technically separated evidence registry is available"
        )
    return errors

def summarize_oracle_coverage(tests: list[dict[str, Any]], oracle_results: list[dict[str, Any]]) -> dict[str, Any]:
    """Count assignment only; Engineering-controlled claims never establish Auditor lifecycle events."""
    assigned = sum(x.get("oracle_author") == EXPECTED_ORACLE_AUTHOR for x in tests)
    return {
        "cases_assigned_to_auditor_oracle_authority_count": assigned,
        "independent_oracle_authored_count": 0,
        "independent_oracle_executed_count": 0,
        "independent_oracle_verified_count": 0,
        "independent_verdicts_issued_count": 0,
        "independently_accepted_count": 0,
        "auditor_trust_model_status": "BLOCKED_NO_VERIFIABLE_TRUST_ROOT",
        "untrusted_auditor_claim_count": len(oracle_results),
    }

def safe_file(root: Path, relative: str, label: str) -> Path:
    if not isinstance(relative, str) or not relative:
        raise ValueError(f"{label}: missing path")
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"{label}: unsafe path {relative!r}")
    root_resolved = root.resolve()
    resolved = (root_resolved / candidate).resolve()
    if not resolved.is_relative_to(root_resolved) or not resolved.is_file():
        raise ValueError(f"{label}: missing or out-of-root file {relative}")
    return resolved

def validate_method_results(observation: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    methods = observation.get("method_results", [])
    if not isinstance(methods, list):
        return ["method_results is not an array"]
    for index, result in enumerate(methods):
        prefix = f"method_results[{index}]"
        if not isinstance(result, dict):
            errors.append(f"{prefix} is not an object")
            continue
        if result.get("assertions_passed") is not True:
            errors.append(f"{prefix} assertions_passed is not true")
        if not isinstance(result.get("tests_run"), int) or result["tests_run"] < 1:
            errors.append(f"{prefix} tests_run is not positive")
        for key in ZERO_COUNTERS:
            if result.get(key) != 0:
                errors.append(f"{prefix} {key} is not zero")
    return errors

def validate_control_observation(observation: dict[str, Any]) -> list[str]:
    control = observation.get("adversarial_control_observation")
    if not isinstance(control, dict):
        return ["adversarial_control_observation is missing"]
    errors: list[str] = []
    safe_state = control.get("safe_state")
    reason = control.get("reason")
    if not isinstance(safe_state, str) or not safe_state.strip():
        errors.append("control safe_state is missing")
    elif safe_state.strip().upper() in {"PASS", "ACCEPTED", "APPROVED", "VERIFIED"}:
        errors.append("control safe_state improperly promotes semantic acceptance")
    if not isinstance(reason, str) or not reason.strip():
        errors.append("control reason is missing")
    if control.get("normative_activation_allowed") is not False:
        errors.append("control permits normative activation")
    if observation.get("semantic_verdict") != "NOT_ISSUED":
        errors.append("control semantic verdict is not NOT_ISSUED")
    if "PENDING_INDEPENDENT_AUDITOR" not in str(observation.get("independent_verification", "")):
        errors.append("control independent verification is not pending Auditor")
    return errors

def validate_source_capture(observation: dict[str, Any]) -> list[str]:
    analysis = observation.get("functional_analysis")
    if not isinstance(analysis, dict):
        return ["source functional_analysis is missing"]
    errors: list[str] = []
    if analysis.get("decision") != "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW":
        errors.append("source decision is not pending semantic review")
    if analysis.get("validation_errors") != []:
        errors.append("source structural validation errors are present")
    if analysis.get("semantic_verdict") != "NOT_ISSUED":
        errors.append("source semantic verdict is not NOT_ISSUED")
    if "PENDING_INDEPENDENT_AUDITOR" not in str(analysis.get("independent_verification", "")):
        errors.append("source independent verification is not pending Auditor")
    return errors

def verify(repo_root: Path, report_path: Path, manifest_path: Path, register_path: Path,
           level2_path: Path, locator_path: Path, output_path: Path) -> dict[str, Any]:
    report_bytes = report_path.read_bytes()
    manifest_bytes = manifest_path.read_bytes()
    register_bytes = register_path.read_bytes()
    report = json.loads(report_bytes)
    manifest = json.loads(manifest_bytes)
    register = json.loads(register_bytes)
    level2 = json.loads(level2_path.read_text(encoding="utf-8"))
    locator = json.loads(locator_path.read_text(encoding="utf-8"))

    if report.get("adapter_manifest_blob_sha") != git_blob_sha(manifest_bytes):
        raise ValueError("active manifest Git blob SHA differs from functional report")
    if report.get("register_blob_sha") != git_blob_sha(register_bytes):
        raise ValueError("frozen register Git blob SHA differs from functional report")
    if report.get("adapter_manifest_revision") != manifest.get("revision"):
        raise ValueError("functional report manifest revision differs from active manifest")
    if manifest.get("successor_register_blob_sha") != git_blob_sha(register_bytes):
        raise ValueError("manifest frozen-register pin differs from register file")

    source_pin_results = []
    for group in ("implementation_source_pins", "regression_test_source_pins", "execution_configuration_source_pins"):
        pins = manifest.get(group)
        if not isinstance(pins, dict):
            raise ValueError(f"manifest source pin group {group} is missing")
        for relative, expected in pins.items():
            path = safe_file(repo_root, relative, f"source pin {relative}")
            actual = git_blob_sha(path.read_bytes())
            source_pin_results.append({"path": relative, "expected": expected, "actual": actual, "verified": actual == expected})
    source_pin_failures = [item for item in source_pin_results if not item["verified"]]

    rows = report.get("results")
    bindings = manifest.get("bindings")
    tests = register.get("tests")
    if not isinstance(rows, list) or len(rows) != EXPECTED_CASES:
        raise ValueError("functional report does not contain exactly 250 cases")
    if not isinstance(bindings, list) or len(bindings) != EXPECTED_CASES:
        raise ValueError("active manifest does not contain exactly 250 bindings")
    if not isinstance(tests, list) or len(tests) != EXPECTED_CASES:
        raise ValueError("frozen register does not contain exactly 250 tests")
    row_ids = [x.get("test_id") for x in rows]
    binding_ids = [x.get("test_id") for x in bindings]
    register_ids = [x.get("test_id") for x in tests]
    if any(len(set(ids)) != EXPECTED_CASES for ids in (row_ids, binding_ids, register_ids)):
        raise ValueError("duplicate or missing case IDs")
    if set(row_ids) != set(binding_ids) or set(row_ids) != set(register_ids):
        raise ValueError("report, manifest and frozen register ID sets differ")

    if level2.get("status") != "PASS" or level2.get("case_pass_count") != EXPECTED_CASES or level2.get("case_fail_count") != 0:
        raise ValueError("Level-2 replay is not a complete 250/250 PASS")
    if level2.get("classification") != "ENGINEERING_VERIFICATION_ONLY_NOT_INDEPENDENT_ACCEPTANCE":
        raise ValueError("Level-2 classification does not preserve independent-acceptance boundary")
    if level2.get("source_commit") != report.get("execution_context", {}).get("commit_sha"):
        raise ValueError("Level-2 and functional report commit identities differ")
    active_manifest_blob_sha = git_blob_sha(manifest_bytes)
    if level2.get("manifest_revision") != manifest.get("revision"):
        raise ValueError("Level-2 manifest revision differs from active manifest revision")
    if level2.get("manifest_blob_sha") != active_manifest_blob_sha:
        raise ValueError("Level-2 manifest Git blob SHA differs from active manifest bytes")

    by_binding = {x["test_id"]: x for x in bindings}
    by_register = {x["test_id"]: x for x in tests}
    counts = {"SUT_EXECUTED": 0, "CONTROL_OBSERVED": 0, "SOURCE_CAPTURE_ONLY": 0}
    oracle_status_counts: dict[str, int] = {}
    method_result_count = 0
    control_safe_state_count = 0
    source_structural_count = 0
    engineering_reference_count = 0
    oracle_results: list[dict[str, Any]] = []
    case_results = []
    failures = []

    for row in rows:
        test_id = row["test_id"]
        binding = by_binding[test_id]
        record = by_register[test_id]
        case_errors: list[str] = []
        execution_class = binding.get("execution_class")
        counts[execution_class] = counts.get(execution_class, 0) + 1
        oracle_status = row.get("oracle_status")
        oracle_status_counts[oracle_status or "UNSET"] = oracle_status_counts.get(oracle_status or "UNSET", 0) + 1
        if record.get("oracle_author") != EXPECTED_ORACLE_AUTHOR:
            case_errors.append("frozen register does not assign independent oracle to Independent Auditor")
        if record.get("independent_oracle_required") is not True:
            case_errors.append("frozen register does not require independent oracle")
        if not record.get("independence_boundary"):
            case_errors.append("frozen register independence boundary is missing")
        if row.get("execution_class") != execution_class:
            case_errors.append("report execution class differs from manifest")
        if row.get("independent_verification") is None or "NOT VERIFIED" not in str(row.get("independent_verification")):