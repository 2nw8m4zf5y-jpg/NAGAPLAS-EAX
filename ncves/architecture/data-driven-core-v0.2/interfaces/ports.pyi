from __future__ import annotations

from typing import Literal, Mapping, NotRequired, Protocol, Sequence, TypedDict

ExecutionClass = Literal["SUT_EXECUTED", "CONTROL_OBSERVED", "SOURCE_CAPTURE_ONLY"]
OracleRole = Literal["ENGINEERING_REFERENCE", "INDEPENDENT_AUDITOR"]
OracleVerdict = Literal["NOT_RUN", "BLOCKED", "PASS", "FAIL"]
IndependenceDimension = Literal["PROVEN", "PARTIAL", "NOT_PROVEN", "NOT_APPLICABLE"]
RequiredIndependenceDimension = Literal[
    "algorithmic", "implementation", "interpretation", "role", "execution_trust"
]

class ExecutionScope(TypedDict):
    scope_id: str
    scope_kind: Literal["STRUCTURAL", "CONTROL", "FUNCTIONAL"]

class SourcePin(TypedDict):
    repository: str
    path: str
    git_blob_sha: str
    content_sha256: NotRequired[str]

class ArtifactRef(TypedDict):
    sha256: str
    media_type: str
    byte_length: int
    logical_role: str
    uri: NotRequired[str]

class AdapterBinding(TypedDict):
    adapter_id: str
    adapter_version: str
    entrypoint: str
    allowed_observation_types: Sequence[str]

class OraclePolicy(TypedDict):
    required: bool
    oracle_family: str
    minimum_role: OracleRole
    required_independence_dimensions: NotRequired[Sequence[RequiredIndependenceDimension]]

class FixturePolicy(TypedDict):
    selection_rule: str
    freeze_before_execution: Literal[True]
    allowed_media_types: NotRequired[Sequence[str]]

class CaseSpec(TypedDict):
    schema_version: Literal["0.2.0"]
    case_id: str
    requirement_refs: Sequence[str]
    execution_class: ExecutionClass
    execution_scope: Sequence[ExecutionScope]
    source_pins: Sequence[SourcePin]
    adapter_binding: AdapterBinding
    oracle_policy: OraclePolicy
    fixture_policy: FixturePolicy
    preconditions: NotRequired[Sequence[str]]
    procedure_ref: NotRequired[str]
    acceptance_criteria: NotRequired[Sequence[str]]
    supersedes_case_spec_sha256: NotRequired[str]

class RunContext(TypedDict):
    schema_version: Literal["0.2.0"]
    run_id: str
    attempt: int
    repository: str
    git_ref: str
    commit_sha: str
    register_sha256: str
    manifest_sha256: str
    runner_version: str
    started_at: str
    environment_digest: NotRequired[str]
    workflow_run_id: NotRequired[str]

class FixtureSnapshot(TypedDict):
    schema_version: Literal["0.2.0"]
    fixture_id: str
    sha256: str
    byte_length: int
    media_type: str
    authority_manifest_sha256: str
    frozen_at: str
    logical_path: NotRequired[str]

class Observation(TypedDict):
    schema_version: Literal["0.2.0"]
    case_id: str
    run_id: str
    execution_class: ExecutionClass
    execution_scope: Sequence[ExecutionScope]
    observation_type: str
    sut_outputs: Mapping[str, object]
    adapter_diagnostics: Mapping[str, object]
    source_commit_sha: str
    fixture_sha256: str
    observed_at: str
    artifact_refs: NotRequired[Sequence[ArtifactRef]]

class IndependenceAssessment(TypedDict):
    algorithmic: IndependenceDimension
    implementation: IndependenceDimension
    interpretation: IndependenceDimension
    role: IndependenceDimension
    execution_trust: IndependenceDimension

class OracleInputBindings(TypedDict):
    source_pin_content_sha256: Sequence[str]
    fixture_sha256: str
    observation_sha256: str

class OracleResult(TypedDict):
    schema_version: Literal["0.2.0"]
    case_id: str
    run_id: str
    oracle_id: str
    oracle_version: str
    oracle_role: OracleRole
    verdict: OracleVerdict
    method_ref: str
    rationale: str
    independence_assessment: IndependenceAssessment
    evaluated_at: str
    input_bindings: OracleInputBindings
    counterexamples: NotRequired[Sequence[str]]
    limitations: NotRequired[Sequence[str]]
    evidence_refs: NotRequired[Sequence[ArtifactRef]]

class Adapter(Protocol):
    def observe(
        self,
        case_spec: CaseSpec,
        fixture_snapshot: FixtureSnapshot,
        run_context: RunContext,
    ) -> Observation: ...

class Oracle(Protocol):
    def evaluate(
        self,
        case_spec: CaseSpec,
        fixture_snapshot: FixtureSnapshot,
        observation: Observation,
        source_bindings: Sequence[SourcePin],
    ) -> OracleResult: ...

class EvidenceStore(Protocol):
    def put_artifact(self, content: bytes, media_type: str, logical_role: str) -> ArtifactRef: ...
    def append_event(self, event: Mapping[str, object]) -> str: ...
    def read_artifact(self, sha256: str) -> bytes: ...
    def verify_chain(self, trusted_head_sha256: str) -> bool: ...

class AuthorityVerifier(Protocol):
    def verify_auditor_event(self, event: Mapping[str, object]) -> bool: ...
    def verify_owner_event(self, event: Mapping[str, object]) -> bool: ...
