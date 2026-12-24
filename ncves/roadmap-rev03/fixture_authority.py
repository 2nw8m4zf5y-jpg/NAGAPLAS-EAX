#!/usr/bin/env python3
"""Freeze canonical register/manifest fixture selection and bytes before SUT execution."""
from __future__ import annotations
import argparse, hashlib, json, os, re
from pathlib import Path
from typing import Any

SCHEMA_REVISION = "NCVES-FIXTURE-AUTHORITY-0.4"
EXPECTED_COUNT = 250
CONTEXT_FIELDS = ("repository", "ref", "ref_name", "commit_sha", "run_id", "run_attempt")

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()

def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def safe_fixture(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative or "{" in relative or "}" in relative:
        raise ValueError(f"fixture path is not a concrete relative path: {relative!r}")
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"unsafe fixture path: {relative!r}")
    root_resolved = root.resolve()
    resolved = (root_resolved / candidate).resolve()
    if not resolved.is_relative_to(root_resolved) or not resolved.is_file():
        raise ValueError(f"fixture missing or outside fixture root: {relative}")
    return resolved

def expected_execution_scope(test_id: str) -> str | None:
    if test_id == "NCVES-RM-DEP-01":
        return "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"
    if re.fullmatch(r"NCVES-RM-NCGS-OBL-\d{4}", test_id) or re.fullmatch(r"NCVES-RM-CG-\d{2}", test_id):
        return "STRUCTURAL_NCGS_TRACEABILITY_ONLY"
    if re.fullmatch(r"NCVES-RM-ADV-(?:0[1-9]|1[0-7])", test_id):
        return "SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION"
    if test_id == "NCVES-RM-PHASE-00":
        return "PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE"
    if re.fullmatch(r"NCVES-RM-PHASE-(?:0[1-9]|1[0-3])", test_id) or re.fullmatch(r"NCVES-RM-GATE-(?:0[1-9]|1[0-2])", test_id):
        return "PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE"
    if re.fullmatch(r"NCVES-RM-AC-(?:00[1-9]|01[0-7]|019|020|021)", test_id):
        return "ONE_EXISTING_ENGINE_REGRESSION_METHOD_REPLAY_NOT_FULL_AC_ACCEPTANCE"
    if re.fullmatch(r"NCVES-RM-AC-(?:018|022)", test_id):
        return "OWNER_DECISION_BOUNDARY_SUT_GUARD_NOT_ACCEPTANCE"
    if re.fullmatch(r"NCVES-RM-FINDING-(?:00[1-9]|010)", test_id):
        return "APPEND_ONLY_FINDING_LIFECYCLE_HARNESS_NOT_AUDITOR_DISPOSITION"
    if re.fullmatch(r"NCVES-RM-COMP-(?:00[1-9]|01[0-9]|020)", test_id):
        return "VERSIONED_COMPONENT_SOURCE_COMPARISON_WITH_RECORDED_ODR001_BOUNDARY"
    if re.fullmatch(r"NCVES-RM-GOV-00[1-4]", test_id):
        return "GOVERNANCE_CONTROL_SCENARIO_NOT_NORMATIVE_APPROVAL"
    if re.fullmatch(r"NCVES-RM-DEP-0[23]", test_id):
        return "OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR"
    return None

def build_fixture_authority_manifest(register: dict[str, Any], adapter_manifest: dict[str, Any],
        fixture_root: Path, register_blob_sha: str, adapter_manifest_blob_sha: str,
        execution_context: dict[str, Any], expected_count: int = EXPECTED_COUNT) -> dict[str, Any]:
    records, bindings = register.get("tests"), adapter_manifest.get("bindings")
    if not isinstance(records, list) or len(records) != expected_count:
        raise ValueError(f"fixture authority requires exactly {expected_count} frozen register records")
    if not isinstance(bindings, list) or len(bindings) != expected_count:
        raise ValueError(f"fixture authority requires exactly {expected_count} manifest bindings")
    record_ids, binding_ids = [x.get("test_id") for x in records], [x.get("test_id") for x in bindings]
    if len(set(record_ids)) != expected_count or len(set(binding_ids)) != expected_count or set(record_ids) != set(binding_ids):
        raise ValueError("fixture authority register/manifest IDs are missing, duplicated or mismatched")
    if adapter_manifest.get("successor_register_blob_sha") != register_blob_sha:
        raise ValueError("fixture authority register blob differs from manifest successor binding")
    if not re.fullmatch(r"[0-9a-f]{40}", register_blob_sha or "") or not re.fullmatch(r"[0-9a-f]{40}", adapter_manifest_blob_sha or ""):
        raise ValueError("fixture authority Git blob SHA is malformed")
    for field in CONTEXT_FIELDS:
        value = execution_context.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"fixture authority execution context is missing {field}")
    if not re.fullmatch(r"[0-9a-f]{40}", execution_context["commit_sha"]):
        raise ValueError("fixture authority source commit SHA is malformed")
    binding_by_id = {x["test_id"]: x for x in bindings}
    fixtures = []
    for record in records:
        test_id = record["test_id"]
        binding = binding_by_id[test_id]
        expected_scope = expected_execution_scope(test_id)
        if binding.get("execution_scope") != expected_scope:
            raise ValueError(f"{test_id}: structured execution_scope differs from the reviewed case contract")
        fixture_reference = record.get("fixture")
        fixture_path = binding.get("fixture_path_override", fixture_reference)
        if not isinstance(fixture_reference, str) or not fixture_reference:
            raise ValueError(f"{test_id}: frozen register fixture reference is missing")
        path = safe_fixture(fixture_root, fixture_path)
        raw = path.read_bytes()
        fixture = json.loads(raw.decode("utf-8"))
        if not isinstance(fixture, dict) or fixture.get("test_id") != test_id:
            raise ValueError(f"{test_id}: fixture identity differs from frozen register")
        if fixture.get("source_revision") != record.get("source_revision"):
            raise ValueError(f"{test_id}: fixture source_revision differs from frozen register")
        if fixture.get("payload_sha256") != sha256(canonical_json(fixture.get("payload"))):
            raise ValueError(f"{test_id}: fixture canonical payload digest is invalid")
        if not isinstance(fixture.get("expected_observation"), dict):
            raise ValueError(f"{test_id}: fixture expected_observation must be an object")
        fixtures.append({"test_id": test_id, "fixture_reference": fixture_reference,
                         "fixture_path": fixture_path, "fixture_file_sha256": sha256(raw),
                         "execution_scope": expected_scope})
    return {
        "schema_revision": SCHEMA_REVISION, "register_blob_sha": register_blob_sha,
        "adapter_manifest_revision": adapter_manifest.get("revision"),
        "adapter_manifest_blob_sha": adapter_manifest_blob_sha,
        "execution_context": {
            "repository": execution_context["repository"], "ref": execution_context["ref"],
            "ref_name": execution_context["ref_name"], "commit_sha": execution_context["commit_sha"],
            "host_run_id": execution_context["run_id"], "run_attempt": execution_context["run_attempt"]},
        "fixture_count": len(fixtures),
        "execution_scope_counts": {
            scope: sum(item["execution_scope"] == scope for item in fixtures)
            for scope in sorted({item["execution_scope"] for item in fixtures if item["execution_scope"] is not None})
        },
        "fixtures": fixtures}

def write_manifest(path: Path, manifest: dict[str, Any]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data); stream.flush(); os.fsync(stream.fileno())
    if path.read_bytes() != data:
        raise IOError("fixture authority manifest read-back mismatch")
    return sha256(data)

def validate_fixture_authority_manifest(authority: dict[str, Any], register: dict[str, Any],
        adapter_manifest: dict[str, Any], register_blob_sha: str, adapter_manifest_blob_sha: str,
        execution_context: dict[str, Any], expected_count: int = EXPECTED_COUNT) -> dict[str, dict[str, Any]]:
    if authority.get("schema_revision") != SCHEMA_REVISION:
        raise ValueError("fixture authority schema revision is invalid")
    if authority.get("register_blob_sha") != register_blob_sha:
        raise ValueError("fixture authority register blob differs from active register")
    if authority.get("adapter_manifest_blob_sha") != adapter_manifest_blob_sha:
        raise ValueError("fixture authority adapter manifest blob differs from active manifest")
    if authority.get("adapter_manifest_revision") != adapter_manifest.get("revision"):
        raise ValueError("fixture authority manifest revision differs from active manifest")
    expected_context = {"repository": execution_context.get("repository"), "ref": execution_context.get("ref"),
        "ref_name": execution_context.get("ref_name"), "commit_sha": execution_context.get("commit_sha"),
        "host_run_id": execution_context.get("run_id"), "run_attempt": execution_context.get("run_attempt")}
    if authority.get("execution_context") != expected_context:
        raise ValueError("fixture authority source commit/repository/ref/run context differs from this execution")
    entries, records, bindings = authority.get("fixtures"), register.get("tests"), adapter_manifest.get("bindings")
    if not isinstance(entries, list) or len(entries) != expected_count or authority.get("fixture_count") != expected_count:
        raise ValueError(f"fixture authority must contain exactly {expected_count} entries")
    entry_ids = [x.get("test_id") for x in entries if isinstance(x, dict)]
    if len(entry_ids) != expected_count or len(set(entry_ids)) != expected_count:
        raise ValueError("fixture authority IDs are missing or duplicated")
    by_id, binding_by_id = {x["test_id"]: x for x in entries}, {x["test_id"]: x for x in bindings}
    for record in records:
        test_id = record["test_id"]
        entry = by_id.get(test_id)
        expected_reference = record.get("fixture")
        expected_path = binding_by_id[test_id].get("fixture_path_override", expected_reference)
        expected_scope = expected_execution_scope(test_id)
        if binding_by_id[test_id].get("execution_scope") != expected_scope:
            raise ValueError(f"{test_id}: active manifest execution_scope differs from the reviewed case contract")
        if entry is None or entry.get("fixture_reference") != expected_reference or entry.get("fixture_path") != expected_path:
            raise ValueError(f"{test_id}: fixture authority selection differs from frozen register/manifest")
        if entry.get("execution_scope") != expected_scope:
            raise ValueError(f"{test_id}: fixture authority execution_scope differs from active manifest")
        if not re.fullmatch(r"[0-9a-f]{64}", entry.get("fixture_file_sha256", "")):
            raise ValueError(f"{test_id}: fixture authority SHA-256 is malformed")
    expected_scope_counts = {
        scope: sum(binding.get("execution_scope") == scope for binding in bindings)
        for scope in sorted({binding.get("execution_scope") for binding in bindings if binding.get("execution_scope") is not None})
    }
    if authority.get("execution_scope_counts") != expected_scope_counts:
        raise ValueError("fixture authority execution_scope counts differ from active manifest")
    return by_id

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--register", required=True); parser.add_argument("--manifest", required=True)
    parser.add_argument("--fixture-root", required=True); parser.add_argument("--output", required=True)
    args = parser.parse_args()
    register_raw, manifest_raw = Path(args.register).read_bytes(), Path(args.manifest).read_bytes()
    register, manifest = json.loads(register_raw.decode("utf-8")), json.loads(manifest_raw.decode("utf-8"))
    context = {"repository": os.environ.get("GITHUB_REPOSITORY"), "ref": os.environ.get("GITHUB_REF"),
        "ref_name": os.environ.get("GITHUB_REF_NAME"), "commit_sha": os.environ.get("GITHUB_SHA"),
        "run_id": os.environ.get("GITHUB_RUN_ID"), "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT")}
    authority = build_fixture_authority_manifest(register, manifest, Path(args.fixture_root),
        git_blob_sha(register_raw), git_blob_sha(manifest_raw), context)
    digest = write_manifest(Path(args.output), authority)
    print(json.dumps({"schema_revision": SCHEMA_REVISION, "fixture_count": authority["fixture_count"],
        "fixture_authority_manifest_sha256": digest, "register_blob_sha": authority["register_blob_sha"],
        "adapter_manifest_blob_sha": authority["adapter_manifest_blob_sha"],
        "source_commit_sha": authority["execution_context"]["commit_sha"]}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
