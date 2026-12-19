#!/usr/bin/env python3
"""Independent Level-2 replay of all 250 NCVES case observations and evidence."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

EXPECTED_COUNT = 250
CLASS_TO_OBSERVATION = {
    "SUT_EXECUTED": "SUT_EXECUTION",
    "CONTROL_OBSERVED": "CONTROL_OBSERVATION",
    "SOURCE_CAPTURE_ONLY": "SOURCE_CAPTURE",
}

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def git_blob_sha(data: bytes) -> str:
    """Return the Git blob object ID for the exact loaded file bytes."""
    header = f"blob {len(data)}\\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()

def validate_manifest_identity(report: dict[str, Any], manifest_bytes: bytes,
                                manifest: dict[str, Any]) -> list[str]:
    """Require the report to identify the exact manifest bytes and revision loaded."""
    errors: list[str] = []
    actual_blob_sha = git_blob_sha(manifest_bytes)
    if report.get("adapter_manifest_blob_sha") != actual_blob_sha:
        errors.append("functional report manifest Git blob SHA differs from exact loaded manifest bytes")
    if report.get("adapter_manifest_revision") != manifest.get("revision"):
        errors.append("functional report manifest revision differs from exact loaded manifest revision")
    return errors

def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def compare_expected_subset(expected: Any, actual: Any, path: str = "$") -> list[str]:
    """Independent strict recursive subset comparator; arrays retain exact length and order."""
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return [f"{path}: expected object, received {type(actual).__name__}"]
        errors: list[str] = []
        for key, wanted in expected.items():
            if key not in actual:
                errors.append(f"{path}.{key}: expected field is missing")
            else:
                errors.extend(compare_expected_subset(wanted, actual[key], f"{path}.{key}"))
        return errors
    if isinstance(expected, list):
        if not isinstance(actual, list):
            return [f"{path}: expected array, received {type(actual).__name__}"]
        if len(expected) != len(actual):
            return [f"{path}: array length differs ({len(expected)} != {len(actual)})"]
        errors = []
        for index, (wanted, observed) in enumerate(zip(expected, actual)):
            errors.extend(compare_expected_subset(wanted, observed, f"{path}[{index}]"))
        return errors
    if isinstance(expected, bool):
        if not isinstance(actual, bool) or expected is not actual:
            return [f"{path}: boolean type/value mismatch"]
        return []
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        if isinstance(actual, bool) or not isinstance(actual, (int, float)) or expected != actual:
            return [f"{path}: numeric type/value mismatch"]
        return []
    if type(expected) is not type(actual) or expected != actual:
        return [f"{path}: scalar type/value mismatch"]
    return []

def safe_file(root: Path, relative: str, label: str) -> Path:
    if not isinstance(relative, str) or not relative:
        raise ValueError(f"{label}: empty or invalid path")
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"{label}: unsafe path {relative!r}")
    root_resolved = root.resolve()
    resolved = (root_resolved / candidate).resolve()
    if not resolved.is_relative_to(root_resolved) or not resolved.is_file():
        raise ValueError(f"{label}: file missing or outside root: {relative}")
    return resolved

def verify(repo_root: Path, report_path: Path, fixture_root: Path, manifest_path: Path) -> dict[str, Any]:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    manifest_identity_errors = validate_manifest_identity(report, manifest_bytes, manifest)
    if manifest_identity_errors:
        raise ValueError("; ".join(manifest_identity_errors))
    actual_manifest_blob_sha = git_blob_sha(manifest_bytes)
    rows = report.get("results")
    bindings = manifest.get("bindings")
    if not isinstance(rows, list) or len(rows) != EXPECTED_COUNT:
        raise ValueError(f"functional report must contain exactly {EXPECTED_COUNT} result rows")
    if not isinstance(bindings, list) or len(bindings) != EXPECTED_COUNT:
        raise ValueError(f"active manifest must contain exactly {EXPECTED_COUNT} bindings")
    row_ids = [row.get("test_id") for row in rows]
    binding_ids = [item.get("test_id") for item in bindings]
    if len(set(row_ids)) != EXPECTED_COUNT or len(set(binding_ids)) != EXPECTED_COUNT:
        raise ValueError("duplicate or missing case IDs in report/manifest")
    if set(row_ids) != set(binding_ids):
        raise ValueError("functional report and active manifest case ID sets differ")
    if report.get("register_blob_sha") != manifest.get("successor_register_blob_sha"):
        raise ValueError("functional report register blob differs from active manifest")
    binding_by_id = {item["test_id"]: item for item in bindings}
    class_counts: dict[str, int] = {}
    per_case: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    oracle_passes = oracle_evaluations = 0
    evidence_count = 0
    for row in rows:
        test_id = row["test_id"]
        binding = binding_by_id[test_id]
        case_errors: list[str] = []
        case_class = binding.get("execution_class")
        class_counts[case_class] = class_counts.get(case_class, 0) + 1
        if row.get("execution_class") != case_class:
            case_errors.append("report execution class differs from manifest")
        evidence_path = safe_file(repo_root, row.get("evidence_path"), f"{test_id} evidence")
        evidence_bytes = evidence_path.read_bytes()
        evidence = json.loads(evidence_bytes.decode("utf-8"))
        evidence_hash = sha256(evidence_bytes)
        if evidence_hash != row.get("evidence_sha256"):
            case_errors.append("evidence SHA-256 differs from report")
        if evidence.get("test_id") != test_id:
            case_errors.append("evidence test_id differs from report")
        if evidence.get("execution_class") != case_class:
            case_errors.append("evidence execution class differs from manifest")
        if evidence.get("adapter_manifest_blob_sha") != report.get("adapter_manifest_blob_sha"):
            case_errors.append("evidence manifest blob differs from report")
        if evidence.get("register_blob_sha") != report.get("register_blob_sha"):
            case_errors.append("evidence register blob differs from report")
        fixture_path = safe_file(fixture_root, evidence.get("fixture_path_used"), f"{test_id} fixture")
        fixture_bytes = fixture_path.read_bytes()
        fixture = json.loads(fixture_bytes.decode("utf-8"))
        fixture_hash = sha256(fixture_bytes)
        if fixture_hash != evidence.get("fixture_file_sha256"):
            case_errors.append("fixture SHA-256 differs from evidence")
        if fixture.get("test_id") != test_id:
            case_errors.append("fixture test_id differs from report")
        if fixture.get("source_revision") != evidence.get("source_revision"):
            case_errors.append("fixture source_revision differs from evidence")
        if fixture.get("payload_sha256") != sha256(canonical_json(fixture.get("payload"))):
            case_errors.append("fixture canonical payload SHA-256 mismatch")
        observation = evidence.get("observation")
        if not isinstance(observation, dict):
            case_errors.append("adapter observation is not an object")
        else:
            if observation.get("execution_class") != case_class:
                case_errors.append("observation execution class differs from manifest")
            wanted_type = CLASS_TO_OBSERVATION.get(case_class)
            if observation.get("observation_type") != wanted_type:
                case_errors.append("observation type differs from execution class")
            expected = fixture.get("expected_observation")
            if not isinstance(expected, dict):
                case_errors.append("fixture expected_observation is not an object")
            else:
                case_errors.extend(compare_expected_subset(expected, observation))
            if case_class in ("CONTROL_OBSERVED", "SOURCE_CAPTURE_ONLY"):
                if observation.get("semantic_verdict") != "NOT_ISSUED":
                    case_errors.append("non-SUT semantic verdict was improperly promoted")
        oracle_decision = row.get("oracle_decision")
        if oracle_decision is not None:
            oracle_evaluations += 1
            if oracle_decision == "PASS":
                oracle_passes += 1
        evidence_count += 1
        case_result = {
            "test_id": test_id,
            "execution_class": case_class,
            "level2_replay": "PASS" if not case_errors else "FAIL",
            "evidence_sha256": evidence_hash,
            "fixture_sha256": fixture_hash,
            "errors": case_errors,
        }
        per_case.append(case_result)
        if case_errors:
            failures.append(case_result)
    if class_counts != manifest.get("execution_class_counts"):
        failures.append({"test_id": "MANIFEST", "level2_replay": "FAIL", "errors": ["execution class totals differ"]})
    expected_counts = {
        "SUT_EXECUTED": report.get("executed_count"),
        "CONTROL_OBSERVED": report.get("control_observation_count"),
        "SOURCE_CAPTURE_ONLY": report.get("source_capture_count"),
    }
    if any(class_counts.get(key, 0) != value for key, value in expected_counts.items()):
        failures.append({"test_id": "REPORT_SUMMARY", "level2_replay": "FAIL", "errors": ["execution class summary differs"]})
    if report.get("adapter_observation_count") != EXPECTED_COUNT or evidence_count != EXPECTED_COUNT:
        failures.append({"test_id": "REPORT_SUMMARY", "level2_replay": "FAIL", "errors": ["adapter/evidence count is not 250"]})
    if report.get("oracle_evaluated_count") != oracle_evaluations or report.get("functional_pass_count") != oracle_passes:
        failures.append({"test_id": "ORACLE_SUMMARY", "level2_replay": "FAIL", "errors": ["oracle summary differs from case rows"]})
    if report.get("independently_verified_count") != 0:
        failures.append({"test_id": "ACCEPTANCE_BOUNDARY", "level2_replay": "FAIL", "errors": ["engineering replay cannot issue independent acceptance"]})
    return {
        "report_id": "NCVES-REV03-LEVEL2-INDEPENDENT-ARTIFACT-REPLAY-001",
        "classification": "ENGINEERING_VERIFICATION_ONLY_NOT_INDEPENDENT_ACCEPTANCE",
        "level": 2,
        "source_commit": report.get("execution_context", {}).get("commit_sha"),
        "manifest_revision": manifest.get("revision"),
        "manifest_blob_sha": actual_manifest_blob_sha,
        "register_blob_sha": report.get("register_blob_sha"),
        "case_count": EXPECTED_COUNT,
        "case_pass_count": sum(item["level2_replay"] == "PASS" for item in per_case),
        "case_fail_count": sum(item["level2_replay"] == "FAIL" for item in per_case),
        "execution_class_counts": class_counts,
        "evidence_hashes_verified": evidence_count,
        "oracle_evaluated_count": oracle_evaluations,
        "engineering_reference_oracle_passes": oracle_passes,
        "independent_acceptance_count": 0,
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "results": per_case,
        "non_claims": [
            "This replay independently rechecks artifact integrity and fixture-to-observation conformance only.",
            "It does not establish semantic correctness of all NCVES cases.",
            "It does not create independent Auditor verdicts or owner acceptance.",
            "SUT_EXECUTED, CONTROL_OBSERVED and SOURCE_CAPTURE_ONLY retain their registered meanings."
        ]
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--report", required=True)
    parser.add_argument("--fixture-root", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repo_root).resolve()
    report_path = safe_file(root, args.report, "functional report")
    fixture_root = Path(args.fixture_root).resolve()
    manifest_path = safe_file(root, args.manifest, "active manifest")
    result = verify(root, report_path, fixture_root, manifest_path)
    output = safe_file(root, args.output, "output") if (root / args.output).exists() else (root / args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    temp = output.with_suffix(output.suffix + ".tmp")
    temp.write_bytes(data)
    temp.replace(output)
    if output.read_bytes() != data:
        raise IOError("Level-2 report read-back mismatch")
    print(json.dumps({key: result[key] for key in ("report_id", "source_commit", "case_count", "case_pass_count", "case_fail_count", "execution_class_counts", "evidence_hashes_verified", "oracle_evaluated_count", "engineering_reference_oracle_passes", "independent_acceptance_count", "status")}, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PASS" else 2

if __name__ == "__main__":
    raise SystemExit(main())
