#!/usr/bin/env python3
"""Independent Level-2 replay of all 250 NCVES case observations and evidence."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Any

EXPECTED_COUNT = 250
CLASS_TO_OBSERVATION = {
    "SUT_EXECUTED": "SUT_EXECUTION",
    "CONTROL_OBSERVED": "CONTROL_OBSERVATION",
    "SOURCE_CAPTURE_ONLY": "SOURCE_CAPTURE",
}

def validate_fixture_authority_binding(record: dict[str, Any], binding: dict[str, Any],
                                       authority: dict[str, Any], evidence: dict[str, Any],
                                       actual_fixture_sha256: str,
                                       authority_manifest_sha256: str) -> list[str]:
    errors: list[str] = []
    expected_reference = record.get("fixture")
    expected_path = binding.get("fixture_path_override", expected_reference)
    if authority.get("fixture_reference") != expected_reference:
        errors.append("fixture authority reference differs from frozen register")
    if authority.get("fixture_path") != expected_path:
        errors.append("fixture authority path differs from frozen register/manifest selection")
    if evidence.get("fixture_reference") != expected_reference:
        errors.append("evidence fixture_reference differs from frozen register")
    if evidence.get("fixture_path_used") != expected_path:
        errors.append("evidence fixture_path_used differs from canonical register/manifest selection")
    if evidence.get("fixture_path_used") != authority.get("fixture_path"):
        errors.append("evidence fixture path differs from trusted fixture authority")
    if evidence.get("fixture_file_sha256") != authority.get("fixture_file_sha256"):
        errors.append("evidence fixture digest differs from trusted fixture authority")
    if actual_fixture_sha256 != authority.get("fixture_file_sha256"):
        errors.append("fixture bytes differ from trusted fixture authority")
    if evidence.get("fixture_authority_manifest_sha256") != authority_manifest_sha256:
        errors.append("evidence fixture-authority manifest SHA-256 differs from report")
    return errors


HOST_CONTEXT_FIELDS = ("repository", "ref", "ref_name", "commit_sha", "host_run_id", "run_attempt")


def validate_acceptance_mode(acceptance_mode: str) -> None:
    """Only an actual host-bound invocation may produce a Level-2 acceptance result."""
    if acceptance_mode != "ACCEPTANCE":
        raise ValueError("Level-2 PASS is prohibited outside explicit ACCEPTANCE mode")


def validate_host_context_shape(expected_host_context: Any) -> list[str]:
    """Validate the six mandatory values obtained from the workflow host."""
    if not isinstance(expected_host_context, dict):
        return ["expected host execution context is required; None/non-object is fail-closed"]
    errors: list[str] = []
    for field in HOST_CONTEXT_FIELDS:
        value = expected_host_context.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"expected host execution context.{field} is missing")
    if errors:
        return errors
    repository = expected_host_context["repository"]
    ref = expected_host_context["ref"]
    ref_name = expected_host_context["ref_name"]
    commit_sha = expected_host_context["commit_sha"]
    host_run_id = expected_host_context["host_run_id"]
    run_attempt = expected_host_context["run_attempt"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        errors.append("expected host execution context.repository is malformed")
    if not (ref.startswith("refs/heads/") or ref.startswith("refs/tags/") or
            re.fullmatch(r"refs/pull/[1-9][0-9]*/merge", ref)):
        errors.append("expected host execution context.ref is malformed")
    elif ref.startswith("refs/heads/") and ref_name != ref[len("refs/heads/"):]:
        errors.append("expected host execution context.ref_name does not match branch ref")
    elif ref.startswith("refs/tags/") and ref_name != ref[len("refs/tags/"):]:
        errors.append("expected host execution context.ref_name does not match tag ref")
    elif ref.startswith("refs/pull/"):
        pull_number = ref.split("/")[2]
        if ref_name != f"{pull_number}/merge":
            errors.append("expected host execution context.ref_name does not match pull ref")
    if not re.fullmatch(r"[0-9a-f]{40}", commit_sha):
        errors.append("expected host execution context.commit_sha is malformed")
    if not re.fullmatch(r"[1-9][0-9]*", host_run_id):
        errors.append("expected host execution context.host_run_id is malformed")
    if not re.fullmatch(r"[1-9][0-9]*", run_attempt):
        errors.append("expected host execution context.run_attempt is malformed")
    return errors


def host_context_from_environment(environ: Any) -> dict[str, str]:
    """Read actual GitHub Actions context; never substitute report-supplied values."""
    env_names = {
        "repository": "GITHUB_REPOSITORY",
        "ref": "GITHUB_REF",
        "ref_name": "GITHUB_REF_NAME",
        "commit_sha": "GITHUB_SHA",
        "host_run_id": "GITHUB_RUN_ID",
        "run_attempt": "GITHUB_RUN_ATTEMPT",
    }
    context = {field: environ.get(env_name) for field, env_name in env_names.items()}
    errors = validate_host_context_shape(context)
    if errors:
        raise ValueError("; ".join(errors))
    return context


def validate_report_execution_context(report: dict[str, Any], expected_host_context: dict[str, Any],
                                      acceptance_mode: str = "ACCEPTANCE") -> list[str]:
    """Bind the report to complete actual host context; missing trust inputs never pass."""
    try:
        validate_acceptance_mode(acceptance_mode)
    except ValueError as exc:
        return [str(exc)]
    errors = validate_host_context_shape(expected_host_context)
    if errors:
        return errors
    report_context = report.get("execution_context")
    if not isinstance(report_context, dict):
        return ["functional report execution_context is missing or malformed"]
    for field in HOST_CONTEXT_FIELDS:
        if report_context.get(field) != expected_host_context[field]:
            errors.append(f"report execution_context.{field} differs from actual host workflow run")
    return errors


def validate_evidence_execution_context(row: dict[str, Any], evidence: dict[str, Any],
                                        report: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    report_context = report.get("execution_context")
    if not isinstance(report_context, dict):
        return ["functional report execution_context is missing or malformed"]
    required = ("repository", "ref", "ref_name", "commit_sha", "run_attempt", "host_run_id", "run_id")
    for field in required:
        value = report_context.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"report execution_context.{field} is missing")
    if not isinstance(report_context.get("commit_sha"), str) or not re.fullmatch(r"[0-9a-f]{40}", report_context.get("commit_sha", "")):
        errors.append("report execution_context.commit_sha is malformed")
    report_run_id = report.get("run_id")
    if not isinstance(report_run_id, str) or not report_run_id or report_context.get("run_id") != report_run_id:
        errors.append("report run_id differs from report execution_context.run_id")
    if row.get("run_id") != report_run_id:
        errors.append("result row run_id differs from functional report run_id")
    if evidence.get("run_id") != report_run_id:
        errors.append("evidence run_id differs from functional report run_id")
    if evidence.get("baseline_commit_sha") != report_context.get("commit_sha"):
        errors.append("evidence baseline_commit_sha differs from exact report source commit")
    evidence_context = evidence.get("execution_context")
    if not isinstance(evidence_context, dict):
        return errors + ["evidence execution_context is missing or malformed"]
    for field in ("repository", "ref", "ref_name", "commit_sha", "run_attempt", "host_run_id", "run_id"):
        if evidence_context.get(field) != report_context.get(field):
            errors.append(f"evidence execution_context.{field} differs from functional report")
    execution_id = evidence_context.get("execution_id")
    if not isinstance(execution_id, str) or not execution_id.strip():
        errors.append("evidence execution_context.execution_id is missing")
    row_execution_id = row.get("execution_id")
    if not isinstance(row_execution_id, str) or not row_execution_id.strip():
        errors.append("result row execution_id is missing")
    elif execution_id != row_execution_id:
        errors.append("evidence execution_id differs from its functional report result row")
    return errors


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def git_blob_sha(data: bytes) -> str:
    """Return the Git blob object ID for the exact loaded file bytes."""
    header = f"blob {len(data)}\0".encode("ascii")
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

def verify(repo_root: Path, report_path: Path, fixture_root: Path, manifest_path: Path, register_path: Path, fixture_authority_path: Path, expected_count: int = EXPECTED_COUNT, *, expected_host_context: dict[str, Any], acceptance_mode: str = "ACCEPTANCE") -> dict[str, Any]:
    validate_acceptance_mode(acceptance_mode)
    host_context_errors = validate_host_context_shape(expected_host_context)
    if host_context_errors:
        raise ValueError("; ".join(host_context_errors))
    report = json.loads(report_path.read_text(encoding="utf-8"))
    host_context_errors = validate_report_execution_context(report, expected_host_context, acceptance_mode)
    if host_context_errors:
        raise ValueError("; ".join(host_context_errors))
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    manifest_identity_errors = validate_manifest_identity(report, manifest_bytes, manifest)
    if manifest_identity_errors:
        raise ValueError("; ".join(manifest_identity_errors))
    actual_manifest_blob_sha = git_blob_sha(manifest_bytes)
    rows = report.get("results")
    bindings = manifest.get("bindings")
    if not isinstance(rows, list) or len(rows) != expected_count:
        raise ValueError(f"functional report must contain exactly {expected_count} result rows")
    if not isinstance(bindings, list) or len(bindings) != expected_count:
        raise ValueError(f"active manifest must contain exactly {expected_count} bindings")
    row_ids = [row.get("test_id") for row in rows]
    binding_ids = [item.get("test_id") for item in bindings]
    if len(set(row_ids)) != expected_count or len(set(binding_ids)) != expected_count:
        raise ValueError("duplicate or missing case IDs in report/manifest")
    if set(row_ids) != set(binding_ids):
        raise ValueError("functional report and active manifest case ID sets differ")
    if report.get("register_blob_sha") != manifest.get("successor_register_blob_sha"):
        raise ValueError("functional report register blob differs from active manifest")
    register_bytes = register_path.read_bytes()
    register = json.loads(register_bytes.decode("utf-8"))
    register_blob_sha = git_blob_sha(register_bytes)
    if register_blob_sha != report.get("register_blob_sha") or register_blob_sha != manifest.get("successor_register_blob_sha"):
        raise ValueError("frozen register bytes do not match report and manifest register blob identity")
    records = register.get("tests")
    if not isinstance(records, list) or len(records) != expected_count:
        raise ValueError(f"frozen register must contain exactly {expected_count} records")
    record_ids = [item.get("test_id") for item in records]
    if len(set(record_ids)) != expected_count or set(record_ids) != set(row_ids):
        raise ValueError("frozen register and report case ID sets differ")
    authority_bytes = fixture_authority_path.read_bytes()
    authority_sha256 = sha256(authority_bytes)
    if report.get("fixture_authority_manifest_sha256") != authority_sha256:
        raise ValueError("fixture authority manifest SHA-256 differs from functional report")
    authority_manifest = json.loads(authority_bytes.decode("utf-8"))
    if authority_manifest.get("schema_revision") != "NCVES-FIXTURE-AUTHORITY-0.1":
        raise ValueError("fixture authority schema revision is unsupported")
    if authority_manifest.get("register_blob_sha") != register_blob_sha:
        raise ValueError("fixture authority register blob differs from frozen register")
    if authority_manifest.get("adapter_manifest_revision") != manifest.get("revision"):
        raise ValueError("fixture authority manifest revision differs from active manifest")
    if authority_manifest.get("adapter_manifest_blob_sha") != actual_manifest_blob_sha:
        raise ValueError("fixture authority adapter manifest blob differs from active manifest")
    report_context = report.get("execution_context")
    authority_context = authority_manifest.get("execution_context")
    if not isinstance(report_context, dict) or not isinstance(authority_context, dict):
        raise ValueError("report/fixture authority execution context is missing")
    for field in ("repository", "ref", "ref_name", "commit_sha", "host_run_id", "run_attempt"):
        if authority_context.get(field) != report_context.get(field):
            raise ValueError(f"fixture authority execution context {field} differs from report")
    authority_entries = authority_manifest.get("fixtures")
    if not isinstance(authority_entries, list) or len(authority_entries) != expected_count or authority_manifest.get("fixture_count") != expected_count:
        raise ValueError(f"fixture authority manifest must contain exactly {expected_count} entries")
    authority_ids = [item.get("test_id") for item in authority_entries if isinstance(item, dict)]
    if len(authority_ids) != expected_count or len(set(authority_ids)) != expected_count or set(authority_ids) != set(record_ids):
        raise ValueError("fixture authority case IDs differ from frozen register")
    authority_by_id = {item["test_id"]: item for item in authority_entries}
    record_by_id = {item["test_id"]: item for item in records}
    binding_by_id = {item["test_id"]: item for item in bindings}
    class_counts: dict[str, int] = {}
    per_case: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    oracle_passes = oracle_evaluations = 0
    evidence_count = 0
    for row in rows:
        test_id = row["test_id"]
        binding = binding_by_id[test_id]
        record = record_by_id[test_id]
        authority = authority_by_id[test_id]
        case_errors: list[str] = []
        case_class = binding.get("execution_class")
        class_counts[case_class] = class_counts.get(case_class, 0) + 1
        if row.get("execution_class") != case_class:
            case_errors.append("report execution class differs from manifest")
        evidence_path = safe_file(repo_root, row.get("evidence_path"), f"{test_id} evidence")
        evidence_bytes = evidence_path.read_bytes()
        evidence = json.loads(evidence_bytes.decode("utf-8"))
        evidence_hash = sha256(evidence_bytes)
        case_errors.extend(validate_evidence_execution_context(row, evidence, report))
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
        case_errors.extend(validate_fixture_authority_binding(record, binding, authority, evidence, fixture_hash, authority_sha256))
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
    if report.get("adapter_observation_count") != expected_count or evidence_count != expected_count:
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
        "fixture_authority_manifest_sha256": authority_sha256,
        "case_count": expected_count,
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
            "This replay independently rechecks artifact integrity, canonical fixture selection, fixture bytes and exact source/run provenance only.",
            "It does not establish semantic correctness of all NCVES cases.",
            "It does not create independent Auditor verdicts or owner acceptance.",
            "SUT_EXECUTED, CONTROL_OBSERVED and SOURCE_CAPTURE_ONLY retain their registered meanings.",
            "Fixture authority is a pre-execution artifact bound to the exact register, adapter manifest, source commit and CI run context."
        ]
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--report", required=True)
    parser.add_argument("--fixture-root", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--register", required=True)
    parser.add_argument("--fixture-authority-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repo_root).resolve()
    report_path = safe_file(root, args.report, "functional report")
    fixture_root = Path(args.fixture_root).resolve()
    manifest_path = safe_file(root, args.manifest, "active manifest")
    register_path = safe_file(root, args.register, "frozen register")
    fixture_authority_path = safe_file(root, args.fixture_authority_manifest, "fixture authority manifest")
    expected_host_context = host_context_from_environment(os.environ)
    result = verify(root, report_path, fixture_root, manifest_path, register_path, fixture_authority_path,
                    expected_host_context=expected_host_context, acceptance_mode="ACCEPTANCE")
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
