#!/usr/bin/env python3
"""Level-3 fail-closed and oracle-boundary verification across all 250 NCVES cases."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any
from auditor_provenance import COUNTER_KEYS, lifecycle_from_environment

EXPECTED_CASES = 250
EXPECTED_ORACLE_AUTHOR = "Independent Auditor for independent verification; Engineering Assistant is specification author only."
EXPECTED_MANIFEST_COMPATIBILITY_POLICY = {
    "policy_id": "NCVES-MANIFEST-COMPAT-001",
    "legacy_manifests": "HISTORICAL_ONLY_NO_CURRENT_EXECUTION_OR_ACCEPTANCE",
    "missing_dep01_execution_scope": "REJECT_FAIL_CLOSED",
    "missing_ncgs_structural_execution_scope": "REJECT_FAIL_CLOSED",
    "scope_note_inference": "PROHIBITED",
}
DEP01_EXECUTION_SCOPE = "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"
STRUCTURAL_NCGS_SCOPE = "STRUCTURAL_NCGS_TRACEABILITY_ONLY"

def validate_execution_scope_binding(test_id: str, binding: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if test_id == "NCVES-RM-DEP-01":
        expected_scope = DEP01_EXECUTION_SCOPE
    elif re.fullmatch(r"NCVES-RM-NCGS-OBL-\d{4}", test_id) or re.fullmatch(r"NCVES-RM-CG-\d{2}", test_id):
        expected_scope = STRUCTURAL_NCGS_SCOPE
    else:
        expected_scope = None
    if binding.get("execution_scope") != expected_scope:
        errors.append(f"{test_id}: structured execution_scope differs from reviewed case contract")
    if expected_scope is not None and binding.get("execution_class") != "SUT_EXECUTED":
        errors.append(f"{test_id}: {expected_scope} must remain attached to actual SUT_EXECUTED calls")
    return errors

def validate_manifest_execution_scope_contract(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if manifest.get("compatibility_policy") != EXPECTED_MANIFEST_COMPATIBILITY_POLICY:
        errors.append("active manifest compatibility policy missing/unsupported; legacy note-based inference is prohibited")
    bindings = manifest.get("bindings")
    if not isinstance(bindings, list):
        return errors + ["active manifest bindings are missing or malformed"]
    ids = [item.get("test_id") for item in bindings if isinstance(item, dict)]
    if len(ids) != len(bindings) or len(ids) != len(set(ids)):
        errors.append("active manifest binding IDs are malformed or duplicated")
    for item in bindings:
        if not isinstance(item, dict):
            errors.append("active manifest binding is not an object")
            continue
        test_id = item.get("test_id")
        if not isinstance(test_id, str) or not test_id:
            errors.append("active manifest binding test_id is missing")
            continue
        errors.extend(validate_execution_scope_binding(test_id, item))
    return errors

def validate_dep01_observation_provenance(observation: dict[str, Any], fixture: dict[str, Any]) -> list[str]:
    """Level-3 independently derives returned edge IDs and exact record preservation from raw values."""
    errors: list[str] = []
    outputs = observation.get("sut_outputs") if isinstance(observation, dict) else None
    if not isinstance(outputs, dict):
        return ["DEP-01 direct SUT outputs are missing"]
    if set(outputs) != {"strongly_connected_components", "original_edge_records"}:
        errors.append("DEP-01 SUT output object contains adapter-derived or unsupported fields")
    expected = fixture.get("expected_observation", {}) if isinstance(fixture, dict) else {}
    payload = fixture.get("payload", {}) if isinstance(fixture, dict) else {}
    expected_ids = expected.get("cyclic_edge_ids") if isinstance(expected, dict) else None
    input_edges = payload.get("edges") if isinstance(payload, dict) else None
    if not isinstance(expected_ids, list) or not isinstance(input_edges, list):
        return errors + ["DEP-01 fixture lacks frozen raw cyclic-edge expectations"]
    expected_id_set = set(expected_ids)
    expected_records = sorted(
        [edge for edge in input_edges if isinstance(edge, dict) and edge.get("relation_id") in expected_id_set],
        key=lambda edge: edge.get("relation_id", ""),
    )
    returned = outputs.get("original_edge_records")
    if not isinstance(returned, list):
        errors.append("DEP-01 raw cyclic-edge records are missing")
        returned = []
    returned_ids = [edge.get("relation_id") if isinstance(edge, dict) else None for edge in returned]
    if returned_ids != expected_ids:
        errors.append("DEP-01 raw-return-derived identifiers differ from frozen fixture")
    if json.dumps(returned, ensure_ascii=False, sort_keys=True, separators=(",", ":")) != json.dumps(expected_records, ensure_ascii=False, sort_keys=True, separators=(",", ":")):
        errors.append("DEP-01 raw cyclic-edge records differ from frozen fixture")
    if outputs.get("strongly_connected_components") != expected.get("strongly_connected_components"):
        errors.append("DEP-01 SCC return differs from frozen fixture")
    assessment = observation.get("adapter_assessment") if isinstance(observation, dict) else None
    derived = assessment.get("adapter_derived") if isinstance(assessment, dict) else None
    if not isinstance(derived, dict) or derived.get("derivation_origin") != "ENGINEERING_ADAPTER_DERIVED_FROM_SUT_RETURNS_AND_FROZEN_FIXTURE":
        errors.append("DEP-01 adapter-derived assessment is not explicitly separated")
    return errors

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

def summarize_oracle_coverage(
    tests: list[dict[str, Any]],
    oracle_results: list[dict[str, Any]],
    lifecycle: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Count only cryptographically verified events from the external Auditor registry."""
    assigned = sum(x.get("oracle_author") == EXPECTED_ORACLE_AUTHOR for x in tests)
    result = {
        "cases_assigned_to_auditor_oracle_authority_count": assigned,
        **{key: 0 for key in COUNTER_KEYS},
        "auditor_trust_model_status": "BLOCKED_NO_VERIFIABLE_TRUST_ROOT",
        "untrusted_auditor_claim_count": len(oracle_results),
        "auditor_evidence_record_count": 0,
        "auditor_evidence_errors": [],
        "owner_acceptance_count": 0,
    }
    if lifecycle is None:
        return result
    status = lifecycle.get("auditor_trust_model_status", "UNAVAILABLE_FAIL_CLOSED")
    result["auditor_trust_model_status"] = (
        "BLOCKED_NO_VERIFIABLE_TRUST_ROOT" if status == "UNAVAILABLE_FAIL_CLOSED" else status
    )
    result["auditor_evidence_record_count"] = lifecycle.get("auditor_evidence_record_count", 0)
    result["auditor_evidence_errors"] = lifecycle.get("auditor_evidence_errors", [])
    result["owner_acceptance_count"] = lifecycle.get("owner_acceptance_count", 0)
    if status in {"PARTIAL_EXTERNAL_ATTESTATION", "VERIFIED_EXTERNAL_ATTESTATION"}:
        for key in COUNTER_KEYS:
            result[key] = lifecycle.get(key, 0)
    return result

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

def count_crosswalk_method_selectors(crosswalk: dict[str, Any]) -> int:
    mappings = crosswalk.get("mappings")
    if not isinstance(mappings, list):
        raise ValueError("active AC crosswalk mappings are missing or malformed")
    total = 0
    for index, mapping in enumerate(mappings):
        if not isinstance(mapping, dict):
            raise ValueError(f"active AC crosswalk mapping {index} is not an object")
        selectors = mapping.get("method_selectors", [])
        if not isinstance(selectors, list):
            raise ValueError(f"active AC crosswalk mapping {index} method_selectors is not an array")
        total += len(selectors)
    return total


def active_ac_crosswalk_method_count(repo_root: Path, manifest: dict[str, Any]) -> tuple[int | None, list[str]]:
    pins = manifest.get("execution_configuration_source_pins")
    if not isinstance(pins, dict):
        return None, ["active manifest execution-configuration source pins are missing"]
    candidates = []
    for relative, expected_sha in pins.items():
        match = re.search(r"NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v(\\d+)\\.(\\d+)\\.json$", relative)
        if match:
            candidates.append(((int(match.group(1)), int(match.group(2))), relative, expected_sha))
    if not candidates:
        return None, ["active manifest has no pinned AC engine-test crosswalk"]
    _, relative, expected_sha = max(candidates, key=lambda item: item[0])
    try:
        path = safe_file(repo_root, relative, "active AC engine-test crosswalk")
        raw = path.read_bytes()
        actual_sha = git_blob_sha(raw)
        if actual_sha != expected_sha:
            return None, [f"active AC crosswalk source pin mismatch for {relative}: expected {expected_sha}, got {actual_sha}"]
        crosswalk = json.loads(raw)
        return count_crosswalk_method_selectors(crosswalk), []
    except Exception as exc:
        return None, [f"active AC crosswalk could not be verified: {exc}"]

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


EXPECTED_ENGINEERING_REFERENCE_SCOPE = (
    "ALGORITHMIC_ONLY; NOT ROLE-INDEPENDENT OR OWNER-AUTHORITY-AUTHENTICATED"
)

def validate_engineering_reference_oracle(row: dict[str, Any], oracle: dict[str, Any]) -> list[str]:
    """Accept graph verification only when the overall result remains fail-closed."""
    errors: list[str] = []
    if not isinstance(oracle, dict):
        return ["engineering reference oracle result is missing or not an object"]
    if row.get("oracle_decision") != "BLOCKED" or oracle.get("decision") != "BLOCKED":
        errors.append("engineering reference must remain BLOCKED without authenticated owner authority")
    if oracle.get("graph_verdict") != "PASS":
        errors.append("engineering reference graph verdict is not PASS")
    if oracle.get("owner_decision_content_verified") is not True:
        errors.append("pinned owner-decision content is not verified")
    if oracle.get("owner_authority_authenticated") is not False:
        errors.append("engineering oracle incorrectly authenticates owner authority")
    if oracle.get("authority_gaps") != ["OWNER_AUTHORITY_NOT_AUTHENTICATED"]:
        errors.append("engineering reference authority gap is missing or inconsistent")
    if oracle.get("independence_scope") != EXPECTED_ENGINEERING_REFERENCE_SCOPE:
        errors.append("engineering reference independence scope is missing or overstated")
    if not oracle.get("common_mode_risks"):
        errors.append("engineering oracle common-mode risks are not recorded")
    if row.get("independent_verification") is None or "NOT VERIFIED" not in str(row.get("independent_verification")):
        errors.append("engineering reference result was promoted to independent verification")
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

def validate_ncgs_structural_sut(observation: dict[str, Any], test_id: str) -> list[str]:
    errors: list[str] = []
    if observation.get("execution_class") != "SUT_EXECUTED" or observation.get("observation_type") != "SUT_EXECUTION":
        errors.append("NCGS structural analysis is not an actual SUT execution")
    if observation.get("execution_scope") != STRUCTURAL_NCGS_SCOPE or observation.get("observation_scope") != STRUCTURAL_NCGS_SCOPE:
        errors.append("NCGS structural SUT scope is missing or incorrect")
    if observation.get("semantic_verdict") != "NOT_ISSUED":
        errors.append("NCGS structural SUT observation issued an unauthorized semantic verdict")
    if "PENDING_INDEPENDENT_AUDITOR" not in str(observation.get("independent_verification", "")):
        errors.append("NCGS structural SUT observation is not pending Independent Auditor")
    if observation.get("independent_oracle") != "INDEPENDENT_AUDITOR_REQUIRED":
        errors.append("NCGS structural SUT observation does not preserve Auditor oracle authority")
    analysis = observation.get("functional_analysis")
    if not isinstance(analysis, dict):
        return errors + ["NCGS structural SUT functional_analysis is missing"]
    if analysis.get("decision") != "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW":
        errors.append("NCGS structural SUT decision is not pending semantic review")
    if analysis.get("validation_errors") != []:
        errors.append("NCGS structural SUT analysis contains structural validation errors")
    if analysis.get("semantic_verdict") != "NOT_ISSUED":
        errors.append("NCGS structural SUT analysis issued a semantic verdict")
    if "PENDING_INDEPENDENT_AUDITOR" not in str(analysis.get("independent_verification", "")):
        errors.append("NCGS structural SUT analysis is not pending Independent Auditor")
    if test_id.startswith("NCVES-RM-CG-") and analysis.get("test_id") != test_id:
        errors.append("NCGS principle SUT analysis test_id differs from frozen case")
    if test_id.startswith("NCVES-RM-NCGS-OBL-") and analysis.get("candidate_id") != "NCGS-OBL-" + test_id.rsplit("-", 1)[-1]:
        errors.append("NCGS obligation SUT analysis candidate_id differs from frozen case")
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
    execution_scope_counts: dict[str, int] = {}
    oracle_status_counts: dict[str, int] = {}
    method_result_count = 0
    control_safe_state_count = 0
    source_structural_count = 0
    ncgs_structural_sut_count = 0
    source_capture_count = 0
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
        execution_scope = binding.get("execution_scope")
        case_errors.extend(validate_execution_scope_binding(test_id, binding))
        if execution_scope is not None:
            execution_scope_counts[execution_scope] = execution_scope_counts.get(execution_scope, 0) + 1
        if row.get("execution_scope") != execution_scope:
            case_errors.append("report execution_scope differs from manifest binding")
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
            case_errors.append("report promotes or omits independent-verification status")

        evidence_path = safe_file(repo_root, row.get("evidence_path"), f"{test_id} evidence")
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        oracle_result = evidence.get("oracle_result")
        if isinstance(oracle_result, dict) and is_auditor_lifecycle_claim(oracle_result):
            # Preserve the registered row ID as the envelope; never merge nested payload keys over it.
            oracle_results.append({"envelope_test_id": test_id, "payload": oracle_result})
        observation = evidence.get("observation")
        if not isinstance(observation, dict):
            case_errors.append("evidence observation is not an object")
            observation = {}
        if evidence.get("test_id") != test_id:
            case_errors.append("evidence test_id differs")
        if evidence.get("execution_class") != execution_class:
            case_errors.append("evidence execution class differs")
        if evidence.get("execution_scope") != execution_scope:
            case_errors.append("evidence execution_scope differs from manifest binding")
        if evidence.get("oracle_status") != oracle_status:
            case_errors.append("evidence oracle status differs from report")
        if evidence.get("case_decision") != row.get("case_decision"):
            case_errors.append("evidence case decision differs from report")
        if evidence.get("independent_verification") is None or "NOT VERIFIED" not in str(evidence.get("independent_verification")):
            case_errors.append("evidence promotes or omits independent-verification status")
        if observation.get("observation_type") != EXPECTED_CLASS.get(execution_class):
            case_errors.append("observation type differs from execution class")
        if test_id == "NCVES-RM-DEP-01":
            try:
                fixture_path = safe_file(repo_root / "ncves/roadmap-rev03", evidence.get("fixture_path_used"), f"{test_id} fixture")
                fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
                case_errors.extend(validate_dep01_observation_provenance(observation, fixture))
            except Exception as exc:
                case_errors.append(f"DEP-01 Level-3 raw-output provenance validation failed: {exc}")
        if observation.get("execution_scope") != execution_scope:
            case_errors.append("observation execution_scope differs from manifest binding")
        if observation.get("semantic_verdict") not in (None, "NOT_ISSUED", "PRELIMINARY_ENGINEERING_ASSESSMENT_ONLY"):
            case_errors.append("observation contains an unapproved semantic verdict")
        if row.get("oracle_decision") is not None:
            oracle = evidence.get("oracle_result")
            if not isinstance(oracle, dict) or oracle.get("decision") != row.get("oracle_decision"):
                case_errors.append("oracle result and report decision differ")
        elif evidence.get("oracle_result") is not None:
            case_errors.append("unregistered case contains an oracle result")

        if execution_class == "SUT_EXECUTED":
            if execution_scope == STRUCTURAL_NCGS_SCOPE:
                case_errors.extend(validate_ncgs_structural_sut(observation, test_id))
                ncgs_structural_sut_count += 1
            if oracle_status == "ENGINEERING_REFERENCE_EXECUTED":
                engineering_reference_count += 1
                oracle = evidence.get("oracle_result") or {}
                case_errors.extend(validate_engineering_reference_oracle(row, oracle))
            elif oracle_status != "NOT_REGISTERED" or row.get("oracle_decision") is not None:
                case_errors.append("SUT case without registered oracle has inconsistent status")
            methods = observation.get("method_results", [])
            if methods:
                method_result_count += len(methods)
                case_errors.extend(validate_method_results(observation))
        elif execution_class == "CONTROL_OBSERVED":
            if oracle_status != "NOT_REGISTERED" or row.get("oracle_decision") is not None:
                case_errors.append("control observation is incorrectly oracle-accepted")
            case_errors.extend(validate_control_observation(observation))
            control_safe_state_count += 1
        elif execution_class == "SOURCE_CAPTURE_ONLY":
            if oracle_status != "NOT_REGISTERED" or row.get("oracle_decision") is not None:
                case_errors.append("source capture is incorrectly oracle-accepted")
            case_errors.extend(validate_source_capture(observation))
            source_capture_count += 1
        else:
            case_errors.append("unknown execution class")

        result = {
            "test_id": test_id,
            "execution_class": execution_class,
            "execution_scope": execution_scope,
            "oracle_status": oracle_status,
            "level3_boundary": "PASS" if not case_errors else "FAIL",
            "errors": case_errors,
        }
        case_results.append(result)
        if case_errors:
            failures.append(result)

    auditor_claim_errors = validate_auditor_evidence_records(
        oracle_results,
        tests,
        report.get("execution_context", {}).get("commit_sha"),
        manifest.get("revision"),
        git_blob_sha(manifest_bytes),
        git_blob_sha(register_bytes),
    )
    if auditor_claim_errors:
        failures.append({
            "test_id": "AUDITOR_EVIDENCE_TRUST_BOUNDARY",
            "level3_boundary": "FAIL",
            "errors": auditor_claim_errors,
        })

    locator_rows = locator.get("locators", [])
    locator_summary = locator.get("summary", {})
    locator_errors = []
    if len(locator_rows) != 17 or locator_summary.get("locator_count") != 17:
        locator_errors.append("locator crosswalk does not contain exactly 17 claims")
    if locator_summary.get("independent_semantic_support_verified") != 0:
        locator_errors.append("locator crosswalk improperly promotes independent semantic support")
    if locator_summary.get("auditor_disposition_pending") != 17:
        locator_errors.append("locator auditor-pending count is not 17")
    for item in locator_rows:
        if item.get("independent_semantic_support_verified") is not False:
            locator_errors.append(f"{item.get('test_id')}: independent semantic support is not explicitly false")
        if item.get("independent_verification") != "PENDING_INDEPENDENT_AUDITOR":
            locator_errors.append(f"{item.get('test_id')}: independent verification is not pending")
        if item.get("auditor_disposition") != "PENDING":
            locator_errors.append(f"{item.get('test_id')}: Auditor disposition is not pending")

    if source_pin_failures:
        failures.append({"test_id": "SOURCE_PINS", "level3_boundary": "FAIL", "errors": source_pin_failures})
    if locator_errors:
        failures.append({"test_id": "LOCATOR_CROSSWALK", "level3_boundary": "FAIL", "errors": locator_errors})
    if counts != manifest.get("execution_class_counts"):
        failures.append({"test_id": "CLASS_COUNTS", "level3_boundary": "FAIL", "errors": ["execution class counts differ from manifest"]})
    if report.get("execution_scope_counts") != execution_scope_counts:
        failures.append({"test_id": "REPORT_SCOPE_SUMMARY", "level3_boundary": "FAIL", "errors": ["functional report execution_scope counts differ from case rows"]})
    if level2.get("execution_scope_counts") != execution_scope_counts:
        failures.append({"test_id": "LEVEL2_SCOPE_SUMMARY", "level3_boundary": "FAIL", "errors": ["Level-2 execution_scope counts differ from active manifest bindings"]})
    if report.get("independently_verified_count") != 0:
        failures.append({"test_id": "INDEPENDENT_ACCEPTANCE_BOUNDARY", "level3_boundary": "FAIL", "errors": ["engineering report contains independent verdicts"]})
    if report.get("oracle_registered_count") != 1 or report.get("oracle_evaluated_count") != 1:
        failures.append({"test_id": "ORACLE_COVERAGE", "level3_boundary": "FAIL", "errors": ["unexpected engineering oracle coverage; inspect individually"]})
    expected_method_result_count, crosswalk_count_errors = active_ac_crosswalk_method_count(repo_root, manifest)
    if crosswalk_count_errors:
        failures.append({"test_id": "ACTIVE_AC_CROSSWALK", "level3_boundary": "FAIL", "errors": crosswalk_count_errors})
    manifest_bindings = manifest.get("bindings", [])
    expected_control_safe_state_count = sum(1 for item in manifest_bindings if item.get("execution_class") == "CONTROL_OBSERVED")
    expected_ncgs_structural_sut_count = sum(1 for item in manifest_bindings if item.get("execution_scope") == STRUCTURAL_NCGS_SCOPE)
    expected_source_capture_count = sum(1 for item in manifest_bindings if item.get("execution_class") == "SOURCE_CAPTURE_ONLY")
    expected_engineering_reference_count = report.get("oracle_evaluated_count")
    class_summary_errors = []
    if engineering_reference_count != expected_engineering_reference_count:
        class_summary_errors.append(f"engineering reference count expected {expected_engineering_reference_count}, observed {engineering_reference_count}")
    if expected_method_result_count is not None and method_result_count != expected_method_result_count:
        class_summary_errors.append(f"mapped method result count expected {expected_method_result_count} from active crosswalk, observed {method_result_count}")
    if control_safe_state_count != expected_control_safe_state_count:
        class_summary_errors.append(f"control safe-state count expected {expected_control_safe_state_count} from manifest bindings, observed {control_safe_state_count}")
    if ncgs_structural_sut_count != expected_ncgs_structural_sut_count:
        class_summary_errors.append(f"NCGS structural SUT count expected {expected_ncgs_structural_sut_count} from manifest bindings, observed {ncgs_structural_sut_count}")
    if source_capture_count != expected_source_capture_count:
        class_summary_errors.append(f"source-capture count expected {expected_source_capture_count} from manifest bindings, observed {source_capture_count}")
    if class_summary_errors:
        failures.append({"test_id": "CLASS_SPECIFIC_SUMMARY", "level3_boundary": "FAIL", "errors": class_summary_errors})

    auditor_lifecycle = lifecycle_from_environment(
        tests,
        repo_root,
        source_commit_sha=report.get("execution_context", {}).get("commit_sha"),
        manifest_revision=manifest.get("revision"),
        manifest_blob_sha=git_blob_sha(manifest_bytes),
        register_blob_sha=git_blob_sha(register_bytes),
    )
    if auditor_lifecycle.get("auditor_trust_model_status") in {
        "INVALID_TRUST_ROOT_FAIL_CLOSED", "INVALID_REGISTRY_FAIL_CLOSED", "REJECTED_FAIL_CLOSED"
    }:
        failures.append({
            "test_id": "AUDITOR_EXTERNAL_LIFECYCLE",
            "level3_boundary": "FAIL",
            "errors": auditor_lifecycle.get("auditor_evidence_errors", ["external Auditor lifecycle rejected"]),
        })
    oracle_coverage = summarize_oracle_coverage(tests, oracle_results, auditor_lifecycle)
    if oracle_coverage["independent_verdicts_issued_count"] > oracle_coverage["cases_assigned_to_auditor_oracle_authority_count"]:
        failures.append({
            "test_id": "INDEPENDENT_VERDICT_COUNT",
            "level3_boundary": "FAIL",
            "errors": ["independent verdict count exceeds Auditor-assigned case count"],
        })

    return {
        "report_id": "NCVES-REV03-LEVEL3-ORACLE-BOUNDARY-VERIFICATION-001",
        "classification": "ENGINEERING_FAIL_CLOSED_AND_ORACLE_BOUNDARY_VERIFICATION_ONLY",
        "level": 3,
        "source_commit": report.get("execution_context", {}).get("commit_sha"),
        "manifest_revision": manifest.get("revision"),
        "manifest_git_blob_sha": git_blob_sha(manifest_bytes),
        "register_git_blob_sha": git_blob_sha(register_bytes),
        "case_count": EXPECTED_CASES,
        "case_pass_count": sum(x["level3_boundary"] == "PASS" for x in case_results),
        "case_fail_count": sum(x["level3_boundary"] == "FAIL" for x in case_results),
        "execution_class_counts": counts,
        "execution_scope_counts": execution_scope_counts,
        "oracle_status_counts": oracle_status_counts,
        "independent_oracle_required_count": sum(x.get("independent_oracle_required") is True for x in tests),
        **oracle_coverage,
        "source_pin_count": len(source_pin_results),
        "source_pin_verified_count": len(source_pin_results) - len(source_pin_failures),
        "source_pin_failures": source_pin_failures,
        "mapped_regression_method_results": method_result_count,
        "control_safe_state_observations": control_safe_state_count,
        "source_structural_analyses": ncgs_structural_sut_count,
        "ncgs_structural_sut_executions": ncgs_structural_sut_count,
        "source_capture_only_count": source_capture_count,
        "engineering_reference_oracle_count": engineering_reference_count,
        "locator_claims": len(locator_rows),
        "locator_independent_semantic_verdicts": locator_summary.get("independent_semantic_support_verified"),
        "locator_auditor_dispositions_pending": locator_summary.get("auditor_disposition_pending"),
        "locator_errors": locator_errors,
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "results": case_results,
        "non_claims": [
            "Level 3 checks fail-closed classification, source pins, oracle-authority boundaries and safe-state reporting only.",
            "It does not independently reproduce the 250 semantic oracles.",
            "It does not grant Independent Auditor verdicts, owner acceptance, normative approval or release readiness.",
            "All 250 cases still require the Independent Auditor role assigned by the frozen register.",
            "Auditor lifecycle counters increment only after an externally pinned trust root, Ed25519 signatures, case/source bindings and an external evidence registry are verified; absent these, counters remain zero.",
            "Owner acceptance is a separate OWNER-key event and is never inferred from Engineering or Auditor evidence."
        ]
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--report", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--register", required=True)
    parser.add_argument("--level2-report", required=True)
    parser.add_argument("--locator-crosswalk", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repo_root).resolve()
    result = verify(
        root,
        safe_file(root, args.report, "functional report"),
        safe_file(root, args.manifest, "active manifest"),
        safe_file(root, args.register, "frozen register"),
        safe_file(root, args.level2_report, "Level-2 report"),
        safe_file(root, args.locator_crosswalk, "locator crosswalk"),
        root / args.output,
    )
    output = root / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    temp = output.with_suffix(output.suffix + ".tmp")
    temp.write_bytes(payload)
    temp.replace(output)
    if output.read_bytes() != payload:
        raise IOError("Level-3 report read-back mismatch")
    print(json.dumps({key: result[key] for key in (
        "report_id", "source_commit", "case_count", "case_pass_count", "case_fail_count",
        "execution_class_counts", "oracle_status_counts", "source_pin_count",
        "source_pin_verified_count", "mapped_regression_method_results",
        "control_safe_state_observations", "source_structural_analyses",
        "engineering_reference_oracle_count", "cases_assigned_to_auditor_oracle_authority_count",
        "independent_oracle_authored_count", "independent_oracle_executed_count",
        "independent_oracle_verified_count", "independent_verdicts_issued_count",
        "independently_accepted_count", "auditor_trust_model_status",
        "untrusted_auditor_claim_count", "auditor_evidence_record_count",
        "auditor_evidence_errors", "owner_acceptance_count",
        "locator_claims", "locator_independent_semantic_verdicts", "status"
    )}, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PASS" else 2

if __name__ == "__main__":
    raise SystemExit(main())
