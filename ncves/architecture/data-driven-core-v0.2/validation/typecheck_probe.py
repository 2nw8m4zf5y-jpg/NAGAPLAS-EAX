from ports import (
    AdapterBinding,
    ArtifactRef,
    CaseSpec,
    ExecutionScope,
    FixturePolicy,
    FixtureSnapshot,
    IndependenceAssessment,
    Observation,
    OracleInputBindings,
    OraclePolicy,
    OracleResult,
    RunContext,
    SourcePin,
)

scope: ExecutionScope = {"scope_id": "scope-1", "scope_kind": "STRUCTURAL"}
pin: SourcePin = {"repository": "owner/repo", "path": "src/a", "git_blob_sha": "a" * 40}
artifact: ArtifactRef = {
    "sha256": "b" * 64,
    "media_type": "application/json",
    "byte_length": 2,
    "logical_role": "fixture",
}
adapter: AdapterBinding = {
    "adapter_id": "sample.adapter",
    "adapter_version": "1.0",
    "entrypoint": "sample:observe",
    "allowed_observation_types": ("json",),
}
oracle_policy: OraclePolicy = {
    "required": True,
    "oracle_family": "sample",
    "minimum_role": "ENGINEERING_REFERENCE",
}
fixture_policy: FixturePolicy = {
    "selection_rule": "authority-manifest",
    "freeze_before_execution": True,
}
case: CaseSpec = {
    "schema_version": "0.2.0",
    "case_id": "CASE-1",
    "requirement_refs": ("REQ-1",),
    "execution_class": "SUT_EXECUTED",
    "execution_scope": (scope,),
    "source_pins": (pin,),
    "adapter_binding": adapter,
    "oracle_policy": oracle_policy,
    "fixture_policy": fixture_policy,
    "preconditions": ("ready",),
}
run: RunContext = {
    "schema_version": "0.2.0",
    "run_id": "RUN-1",
    "attempt": 1,
    "repository": "owner/repo",
    "git_ref": "refs/heads/test",
    "commit_sha": "c" * 40,
    "register_sha256": "d" * 64,
    "manifest_sha256": "e" * 64,
    "runner_version": "0.2.0",
    "started_at": "2026-12-23T00:00:00Z",
}
fixture: FixtureSnapshot = {
    "schema_version": "0.2.0",
    "fixture_id": "FIX-1",
    "sha256": "b" * 64,
    "byte_length": 2,
    "media_type": "application/json",
    "authority_manifest_sha256": "e" * 64,
    "frozen_at": "2026-12-23T00:00:00Z",
}
observation: Observation = {
    "schema_version": "0.2.0",
    "case_id": "CASE-1",
    "run_id": "RUN-1",
    "execution_class": "SUT_EXECUTED",
    "execution_scope": (scope,),
    "observation_type": "json",
    "sut_outputs": {},
    "adapter_diagnostics": {},
    "source_commit_sha": "c" * 40,
    "fixture_sha256": "b" * 64,
    "observed_at": "2026-12-23T00:00:00Z",
    "artifact_refs": (artifact,),
}
independence: IndependenceAssessment = {
    "algorithmic": "PARTIAL",
    "implementation": "PARTIAL",
    "interpretation": "PARTIAL",
    "role": "NOT_PROVEN",
    "execution_trust": "NOT_PROVEN",
}
bindings: OracleInputBindings = {
    "source_pin_content_sha256": ("f" * 64,),
    "fixture_sha256": "b" * 64,
    "observation_sha256": "a" * 64,
}
oracle: OracleResult = {
    "schema_version": "0.2.0",
    "case_id": "CASE-1",
    "run_id": "RUN-1",
    "oracle_id": "oracle.sample",
    "oracle_version": "1.0",
    "oracle_role": "ENGINEERING_REFERENCE",
    "verdict": "NOT_RUN",
    "method_ref": "method.md",
    "rationale": "typecheck fixture",
    "independence_assessment": independence,
    "evaluated_at": "2026-12-23T00:00:00Z",
    "input_bindings": bindings,
    "counterexamples": (),
    "limitations": (),
    "evidence_refs": (artifact,),
}

assert case["schema_version"] == run["schema_version"] == fixture["schema_version"]
assert observation["execution_scope"][0]["scope_kind"] == "STRUCTURAL"
assert oracle["input_bindings"]["fixture_sha256"] == fixture["sha256"]
