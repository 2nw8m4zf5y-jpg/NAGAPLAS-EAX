# NCVES Data-Driven Core v0.1 — Validation Review 001

**Review status:** PARTIAL STATIC VALIDATION / FINDINGS OPEN
**Reviewed branch:** research/ncves-data-driven-core-v0.1-20261223
**Reviewed source commit:** 3cecd89cad332c548fb2b87dea0615db2f94af63
**Review scope:** Eight JSON Schema documents, acceptance-suite schema behavior, and typed interface consistency.
**Authority:** Review-only. No implementation, runner, adapter, normative contract, register, protected branch, or PR was changed.

## 1. Checks performed

- Re-read the live branch reference and confirmed the reviewed HEAD is 3cecd89cad332c548fb2b87dea0615db2f94af63.
- Re-read all eight schema documents and the acceptance suite, README, and interfaces/ports.pyi.
- The prior artifact record reports that all nine JSON documents parsed successfully; this review re-read the current files.
- Ran Draft 2020-12 metaschema checks against the eight fetched schema structures: 8/8 passed.
- Resolved the schema-reference graph against the common definitions: no unresolved references in the checked schema graph.
- Ran targeted adversarial schema probes. These are schema-level probes, not execution of the 22 behavioral acceptance scenarios.

**Limit:** The local validator probes used schema structures reconstructed from the live fetched documents. This report does not claim a byte-for-byte local checkout, full format assertion coverage, .pyi type-checking, or execution of the acceptance suite.

## 2. Confirmed findings

### DDC-REV-001 — SOURCE_CAPTURE_ONLY scope can be relabelled

**Severity:** HIGH
**Evidence:** schemas/case-spec.schema.json, blob fb767ba9f58f96fa203cd40fcc1a376b542fa232.

The conditional restriction rejects only the exact scope token SUT_FUNCTIONAL_EXECUTION. A CaseSpec with execution_class=SOURCE_CAPTURE_ONLY and execution_scope=[SUT_EXECUTION] passes schema validation.

**Impact:** The schema does not robustly prevent a source-capture case from declaring functional scope through another token. The Core must not rely on this narrow string exclusion.

**Required correction:** Define a typed scope representation with an explicit scope kind (for example STRUCTURAL vs FUNCTIONAL), or use an authoritative controlled scope registry and enforce class/scope compatibility in a mandatory cross-record validator. Add adversarial aliases to acceptance coverage.

### DDC-REV-002 — Event sequence and predecessor consistency are not enforced

**Severity:** HIGH
**Evidence:** schemas/evidence-event.schema.json, blob e105e07dde3099b5796b0905195af2071d825253.

The schema accepts both sequence 0 with a non-null previous_event_sha256 and sequence 1 with a null previous_event_sha256.

**Impact:** A record can be individually schema-valid while violating the event-stream genesis/continuity invariant.

**Required correction:** Enforce genesis and predecessor rules in the event-store/chain validator, and add explicit negative acceptance cases. A JSON Schema-only solution may require a clearer stream model; do not imply that individual-record validation proves chain validity.

### DDC-REV-003 — Acceptance test IDs are not unique by schema

**Severity:** MEDIUM
**Evidence:** schemas/acceptance-suite.schema.json, blob 426bfb9a99cfedef2fcbca0fd09db598eee8d8d1.

uniqueItems compares complete objects, not the id property. A 20-item suite containing two different test objects with the same DDC-001 ID passes the schema probe.

**Impact:** The current suite may contain unique IDs, but the schema does not guarantee that property.

**Required correction:** Add a mandatory suite-level semantic validator that extracts IDs and rejects duplicates, or revise the suite representation so identity is structurally unique. Preserve the existing DDC identifiers.

### DDC-REV-004 — Typed interface and schema optionality disagree

**Severity:** MEDIUM
**Evidence:** interfaces/ports.pyi, blob 18ab55cd956d1d4698ee6252751f62669bc8a46c; schemas/common.schema.json, blob e3f1f9886c059720f58b6872c7d1692e885b3068.

- SourcePin.content_sha256 is required by the TypedDict but optional in the JSON Schema.
- ArtifactRef.uri is required by the TypedDict but optional in the JSON Schema.

**Impact:** A document can pass schema validation but fail the declared static type contract, or callers may implement incompatible assumptions.

**Required correction:** Choose one normative optionality for each field and synchronize the schema and TypedDict. Add positive/negative fixtures for both decisions.

### DDC-REV-005 — Oracle input digests are not bound to the required inputs

**Severity:** MEDIUM
**Evidence:** schemas/oracle-result.schema.json, blob 13fd9b15f6bb5b7172da18ccc1456490192f92ab; acceptance scenario DDC-010.

The schema validates that input_digests contains one or more SHA-256 strings. It cannot establish that the set contains the exact required source-pin and fixture digests for the referenced CaseSpec/RunContext.

**Impact:** A syntactically valid OracleResult may omit a required digest while supplying an unrelated valid digest.

**Required correction:** Define the exact cross-record binding rule in the Core contract and test it against the frozen CaseSpec, RunContext, FixtureSnapshot, and Observation. Do not describe this as guaranteed by the standalone OracleResult schema.

## 3. Independence and authority boundary

The README correctly separates engineering reference results from Auditor verification and requires signed Auditor/Owner events. Retain that separation.

A self-declared oracle_role=INDEPENDENT_AUDITOR and five PROVEN fields in an OracleResult are not, by themselves, proof of identity or independent authority. Only the separately verified, correctly signed Auditor event under the external trust policy may advance the Auditor status axis. The same applies to Owner acceptance.

The signature_base64 field is only constrained as a non-empty string by the current schema. Cryptographic decoding, signature verification, signer authorization, trust-root pinning, and registry-head validation remain mandatory runtime checks.

## 4. Typed interface review

The interface uses generic Mapping[str, object] for adapter/oracle policy payloads and event payloads. This is flexible but weakens static guarantees relative to the JSON Schemas. The next revision should define typed nested contracts or generated types from the schemas, with one source of truth.

No mypy/pyright run was performed. No runtime implementation was created.

## 5. Acceptance-suite disposition

The 22 DDC scenarios remain SPECIFICATION_ONLY_NOT_EXECUTED. The probes in this review test schema acceptance/rejection only; they do not pass or fail the behavioral acceptance suite.

Before implementation planning, add at least:
- SOURCE_CAPTURE_ONLY with multiple alternate functional-scope identifiers;
- event genesis with predecessor and non-genesis without predecessor;
- duplicate test IDs with different scenario bodies;
- OracleResult containing a valid but incorrect/unrelated input digest;
- schema/TypedDict optionality parity fixtures;
- unsigned or wrongly attributed Auditor/Owner status-transition attempts.

## 6. Decision

**Primary verdict: CONDITIONAL.**

The architecture direction remains viable, but the current v0.1 schema/interface package is not ready to serve as an implementation contract until DDC-REV-001 through DDC-REV-005 are resolved and the revised schema/test package is revalidated.

No implementation authorization is inferred. NCGS, Master Test Register v0.3.2, existing manifests, PR #214, main, and the NCVES Runner/adapters remain outside this review's change scope.

## 7. Next bounded work package

1. Revise the scope model and event-chain invariants without weakening fail-closed behavior.
2. Align TypedDict optionality with JSON Schema.
3. Add a suite-level unique-ID validator and exact Oracle input-binding validator.
4. Add executable positive/negative schema fixtures and run Draft 2020-12 validation on the exact committed bytes.
5. Keep all work on the existing research branch; no merge or implementation refactor.