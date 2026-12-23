from __future__ import annotations

from datetime import datetime
from typing import Literal, Mapping, NotRequired, Protocol, Sequence, TypedDict

ExecutionClass = Literal["SUT_EXECUTED", "CONTROL_OBSERVED", "SOURCE_CAPTURE_ONLY"]
OracleRole = Literal["ENGINEERING_REFERENCE", "INDEPENDENT_AUDITOR"]
OracleVerdict = Literal["NOT_RUN", "BLOCKED", "PASS", "FAIL"]
IndependenceDimension = Literal["PROVEN", "PARTIAL", "NOT_PROVEN", "NOT_APPLICABLE"]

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

class CaseSpec(TypedDict):
    schema_version: Literal["0.2.0"]
    case_id: str
    requirement_refs: Sequence[str]
    execution_class: ExecutionClass
    execution_scope: Sequence[ExecutionScope]
    source_pins: Sequence[SourcePin]
    adapter_binding: Mapping[str, object]
    oracle_policy: Mapping[str, object]
    fixture_policy: Mapping[str, object]

class RunContext(TypedDict):
    schema_version: Literal["0.1.0"]
    run_id: str
    attempt: int
    repository: str
    git_ref: str
    commit_sha: str
    register_sha256: str
    manifest_sha256: str
    runner_version: str
    started_at: str

class FixtureSnapshot(TypedDict):
    schema_version: Literal["0.1.0"]
    fixture_id: str
    sha256: str
    byte_length: int
    media_type: str
    authority_manifest_sha256: str
    frozen_at: str

class Observation(TypedDict):
    schema_version: Literal["0.1.0"]
    case_id: str
    run_id: str
    execution_class: ExecutionClass
    execution_scope: Sequence[str]
    observation_type: str
    sut_outputs: Mapping[str, object]
    adapter_diagnostics: Mapping[str, object]
    source_commit_sha: str
    fixture_sha256: str
    observed_at: str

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
    schema_version: Literal["0.1.0"]
    case_id: str
    run_id: str
    oracle_id: str
    oracle_version: str
    oracle_role: OracleRole
    verdict: OracleVerdict
    method_ref: str
    input_bindings: OracleInputBindings
    rationale: str
    independence_assessment: IndependenceAssessment
    evaluated_at: str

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
