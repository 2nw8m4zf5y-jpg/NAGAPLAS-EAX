# NCVES Data-Driven Core Architecture Specification v0.2

**Status:** DRAFT / RESEARCH ONLY / NOT APPROVED  
**Decision class:** Architecture proposal; no implementation authorization  
**Baseline:** NAGAPLAS-EAX `engineering/ncves-l4-dep01-oracle-fail-closed-20261220` at `2fa3f03f1caade645a657dee930ca90507c3366a`  
**Scope:** Shared execution contracts, independent Oracle boundary, evidence model, and finite acceptance criteria for the 250-case NCVES Level-4 register.

## 1. Purpose

Define the smallest common contract layer that can orchestrate heterogeneous NCVES cases without flattening their domain semantics. The Core owns deterministic orchestration, source and fixture pin verification, contract validation, evidence publication, and state transitions. Domain adapters own observations. Oracle implementations own independent evaluation. Auditor and Owner authorities remain separate.

This document is a proposal. It does not modify or supersede NCGS, Master Test Register v0.3.2, existing manifests, Level-4 governance, or any accepted architecture decision.

## 2. Evidence basis and known constraints

The design is based on source inspection at the baseline SHA above. It is not a fresh execution report.

- The 250-case manifest uses typed execution classes. A class declaration is not proof that a case has executed.
- Existing code has a shared functional runner, fixture authority, Level-2 replay, Level-3 Oracle-boundary checks, domain adapters, and engineering reference Oracle implementations.
- Adapter signatures are not fully uniform; the current runner contains compatibility handling for optional execution context.
- Mechanical manifest/binding validation is repeated across runner and verification stages.
- DEP-01 has an algorithmically distinct engineering reference Oracle, but this is not equivalent to an independently authorized Auditor verdict.
- AC-001 has a distinct candidate implementation and differential tests, but its registry notes do not establish full semantic independence or acceptance.
- Production Auditor trust-root and external evidence-registry provisioning must be independently demonstrated. Code that checks those facilities is not proof that the facilities exist.
- Existing baseline evidence and register counts must be read from the exact selected commit. Do not mix PR #214 and PR #236 branch snapshots.

## 3. Architectural decision proposal

Adopt a **single data-driven orchestrator with typed domain adapters, separately registered Oracle implementations, and a content-addressed evidence/event layer**.

The Core is not a universal domain evaluator. It must not infer semantic correctness from adapter output, promote execution classes, or issue Auditor/Owner decisions.

### 3.1 Components

1. **Case Registry** — resolves an immutable CaseSpec by Test ID and exact register/manifest revision.
2. **Binding Resolver** — resolves an allowlisted adapter and Oracle binding, verifying source pins before import or execution.
3. **Fixture Authority** — freezes the selected fixture bytes and authority metadata before SUT execution.
4. **Orchestrator** — executes one case lifecycle with a stable adapter protocol and records each attempt.
5. **Domain Adapter** — invokes the SUT or performs the declared control observation; returns raw, typed Observation data.
6. **Oracle Registry** — resolves a separately versioned OracleSpec and its independence declaration.
7. **Oracle Evaluator** — evaluates the observation against frozen source/fixture inputs; it cannot mutate the observation.
8. **Evidence Store** — publishes immutable artifacts and append-only lifecycle events, then verifies read-back.
9. **Authority Gates** — validate Auditor signatures/trust and Owner authorization independently of engineering status.

### 3.2 Required lifecycle

`RESOLVE_CASE → VERIFY_SOURCE_PINS → FREEZE_FIXTURE → EXECUTE_ADAPTER → VALIDATE_OBSERVATION → PERSIST_OBSERVATION → EVALUATE_ORACLE → PERSIST_ORACLE_RESULT → AUDITOR_REVIEW → OWNER_GATE`

A case may stop at any gate. Stopping must create an explicit blocked/not-run outcome; it must never fabricate a downstream result.

## 4. Minimal data model

The JSON Schemas in `schemas/` define these records. Acceptance tests are an object keyed by stable DDC ID; the semantic validator also requires each key to equal the embedded test id.

- **CaseSpec** — immutable requirement/test identity, sources, execution class/scope, fixture policy, adapter binding, and required Oracle policy.
- **RunContext** — exact repository, commit, register/manifest digests, runner version, run ID, attempt, and environment identity.
- **FixtureSnapshot** — exact fixture bytes digest, selected path/URI, authority manifest digest, and freeze time.
- **Observation** — adapter-produced raw SUT outputs and diagnostics. It has no Auditor or Owner verdict field.
- **OracleResult** — independently attributable evaluation with explicit verdict, method, rationale, and independence assessment. Its input_bindings must exactly match all source-pin content digests, the frozen fixture digest, and the canonical Observation digest from referenced records. This is a cross-record invariant, not a standalone JSON Schema claim.
- **EvidenceEvent** — append-only event linking actor, stage, case/run, exact evidence digest, previous event digest, and optional signature.

### 4.1 Execution classes and scope

Execution class and execution scope are independent typed dimensions.

- `SUT_EXECUTED` means a declared SUT execution is attempted under the registered adapter contract.
- `CONTROL_OBSERVED` means a declared control-state observation is attempted. It is not silently converted to SUT execution.
- `SOURCE_CAPTURE_ONLY` means source/traceability capture only. It must not produce a functional execution claim.

Scope is a list of typed objects with a stable scope_id and controlled scope_kind: STRUCTURAL, CONTROL, or FUNCTIONAL. SOURCE_CAPTURE_ONLY is rejected whenever any scope item is FUNCTIONAL. The same rule applies to Observation records. Neither class nor scope alone implies a PASS.

## 5. Stable interfaces

All adapters MUST implement one signature:

```python
def observe(case_spec, fixture_snapshot, run_context) -> Observation:
    ...
```

All Oracles MUST implement:

```python
def evaluate(case_spec, fixture_snapshot, observation, source_bindings) -> OracleResult:
    ...
```

Implementations MAY use internal helpers, but the Core calls only these interfaces. Adapter/Oracle resolution must use explicit allowlisted identifiers, not arbitrary import paths supplied by an untrusted case record.

An adapter MUST NOT emit `AUDITOR_VERIFIED`, `OWNER_ACCEPTED`, or an independent semantic PASS. An Oracle MUST NOT sign as Auditor unless it is operating under the independently provisioned Auditor identity and authority policy.

## 6. State model: no overloaded PASS

Keep these axes separate:

| Axis | Allowed states | Authority |
|---|---|---|
| Execution | NOT_STARTED, BLOCKED, EXECUTED, ERROR | Orchestrator + adapter evidence |
| Oracle | NOT_RUN, BLOCKED, PASS, FAIL | Registered Oracle |
| Auditor | NOT_SUBMITTED, BLOCKED, VERIFIED, REJECTED | Independent Auditor authority |
| Owner | NOT_REQUESTED, BLOCKED, ACCEPTED, REJECTED | Owner authority |
| Freshness | CURRENT, STALE, INVALIDATED | Exact-SHA/provenance validator |

Overall readiness is derived from these axes and the policy version. No single component may set all axes. A changed source SHA invalidates downstream evidence unless an explicit replay/revalidation policy proves continued applicability.

## 7. Evidence storage and integrity

### 7.1 Artifact layer

Store exact artifact bytes by content digest (SHA-256). A manifest references the digest, media type, byte length, and logical role. Existing local file/SQLite persistence is a useful implementation detail, not a production durability claim.

### 7.2 Event layer

Store lifecycle events append-only. Each event includes:
- sequence 0 only for the genesis event; all later events use sequence >= 1;
- previous event digest (null only when sequence is 0; required SHA-256 for every sequence >= 1);
- stream validation comparing each event with the preceding verified event. Individual event schema validation does not prove complete chain integrity;
- canonical JSON digest and event schema version;
- actor identity and role;
- case/run identity and source commit;
- artifact digest references;
- timestamp and signature metadata where required.

A hash chain detects mutation/reordering relative to a trusted head; it does not by itself establish identity, availability, access control, independent custody, or WORM guarantees.

### 7.3 Signatures and trust

Auditor and Owner events require signatures validated against separately provisioned trust roots. Private keys MUST NOT be stored in the repository or runner workspace. Registry ACLs, retention, immutability, backup/recovery, key custody, and trust-root publication require operational evidence separate from code tests.

Fail closed if trust root, signer identity, signature, registry head, or event chain cannot be verified.

## 8. Independence policy for Oracle

Each OracleSpec records five dimensions:

1. algorithmic independence;
2. implementation/dependency independence;
3. interpretation/source-selection independence;
4. authoring and decision-role independence;
5. execution environment and trust-boundary independence.

Each dimension is `PROVEN`, `PARTIAL`, `NOT_PROVEN`, or `NOT_APPLICABLE`, with evidence references. Overall independence is not a free-form self-assertion; the Auditor policy derives the allowed conclusion. A distinct file or algorithm alone is insufficient.

Engineering reference Oracle results may be used for development and regression. They MUST be labeled as engineering reference results and MUST NOT increment Auditor verification counters.

## 9. Compatibility and migration rules

- Frozen register and NCGS remain read-only.
- Existing manifests remain historical inputs; no silent in-place schema migration.
- A manifest adapter is responsible for translating a historical record into the v0.2 runtime contract while preserving the original bytes and digest.
- The Core MUST reject unknown execution classes, unknown required scopes, unpinned sources, duplicate case IDs, unresolved bindings, and incompatible schema versions.
- The Core MUST NOT infer missing Function IDs or create new normative requirements.
- Domain-specific semantics remain in domain adapters and Oracles.
- Level-2 replay and Level-3 boundary verification remain distinct gates. Shared mechanical validators may be factored, but the independent Oracle must not import the SUT's expected-result implementation.

## 10. Non-goals

This specification does not:
- declare NCVES Level 4 complete;
- authorize Level 5 or Normative Mode;
- replace the frozen 250-case register or NCGS;
- provision production Auditor/Owner trust infrastructure;
- prescribe a database vendor or cloud storage provider;
- authorize refactoring, merging, deployment, or changes to protected branches;
- assert that the proposed schemas or tests have already been executed.

## 11. Acceptance gate for v0.2

The proposal is ready for implementation planning only when:
1. all JSON Schemas parse and validate their positive/negative fixtures;
2. the acceptance cases in `acceptance/acceptance-tests.json` are implemented and pass;
3. four vertical slices demonstrate the same Core lifecycle without collapsing their domain semantics: NCGS obligation, control observation, one remaining-family case, and DEP-01;
4. a negative test proves that structural traceability cannot yield a semantic PASS;
5. a negative test proves engineering reference Oracle cannot yield Auditor VERIFIED;
6. exact-SHA replay, append-only event publication, read-back, chain validation, and stale-evidence invalidation are tested;
7. production trust/registry claims remain BLOCKED until independently provisioned and evidenced.

No implementation or acceptance claim follows from publishing this document.


## 12. v0.2 validation corrections

This revision resolves the five findings from VALIDATION-REVIEW-001:

1. Scope entries are typed objects with controlled STRUCTURAL / CONTROL / FUNCTIONAL kinds. SOURCE_CAPTURE_ONLY rejects FUNCTIONAL entries in both CaseSpec and Observation.
2. EvidenceEvent schema enforces genesis (sequence 0 + null predecessor) versus non-genesis (sequence >= 1 + SHA-256 predecessor). The stream validator additionally verifies sequence continuity and predecessor digest equality.
3. Acceptance tests are keyed by DDC ID in an object; the semantic validator rejects key/id mismatch. Duplicate raw JSON object keys are rejected by the fixture loader.
4. TypedDict fields SourcePin.content_sha256 and ArtifactRef.uri use NotRequired to match optional JSON Schema properties.
5. OracleResult uses explicit input_bindings. Cross-record validation requires exact equality with source-pin content digests, fixture digest, and canonical Observation digest. Missing or extra digests fail closed.

Positive and negative fixtures and an executable validator are included. These are specification-validation assets only; no NCVES Runner or adapter implementation is modified.
