# NCVES Bootstrap Architecture v0.1

**Status:** UNDER_RESEARCH / NOT APPROVED  
**Scope:** Phase A only. No individual contract is selected, parsed, or analyzed.  
**System root:** `ncves/`  
**Mandate:** `NCVES_Architecture_Mandate_v2.2.md`

## 1. Purpose and boundaries

NCVES is a coordinated engineering, typed-registry, dependency, verification, evidence, audit, and owner-authority system. This first implementation is a bounded bootstrap vertical slice. It provides typed records, deterministic cross-reference checks, dependency-cycle policy checks, and pure lifecycle/authority guards using synthetic NCVES-owned fixtures only.

The canonical source root is represented as a generic adapter boundary. This implementation does not enumerate, fetch, or analyze individual contract files. Phase B remains disabled until explicit owner acceptance of the bootstrap and explicit contract selection.

No content in this directory is an approved normative contract. A schema-valid record is not an owner-approved requirement. A passing test is not independent audit or owner acceptance.

## 2. Component architecture

| Component | Responsibility | Current bootstrap state |
|---|---|---|
| Engineering Engine | Research, proposed models, findings, corrections, tests | Specification started |
| Source Registry | Source identity, revision and blob binding | Schema defined; no live source ingestion |
| Requirement Registry | Typed requirement records and lineage | Schema defined; synthetic fixture |
| Dependency Engine | Typed edges, references and cycle policy | Deterministic reference/cycle checks implemented |
| Verification Engine | Schema, registry, reference, authority and lifecycle checks | Initial executable slice |
| Evidence Store | Evidence identity, commit binding, artifact digest, freshness and immutable event persistence | SQLite event store, hash chain, atomic projection and freshness-event persistence implemented; CI verification pending |
| Independent Auditor | Separate review identity and counterexamples | Interface specified; no audit performed |
| EAX Continuity | Raw transcripts on dedicated archive branch; engineering artifacts under ncves/ | Existing archive protocol remains external |
| Owner Gate | Owner-only decisions and Phase B authorization | Schema/guard constraints; no owner decision asserted |

## 3. Data and identity model

The initial registry uses JSON Schema Draft 2020-12. Eight typed record classes are represented: source, requirement, dependency, finding, test specification, evidence, audit, and decision. Every record carries a stable type-prefixed ID, schema version, creator, timestamp, independent maturity/execution/owner-decision/freshness axes, provenance binding, and history.

Git commit SHA and Git blob SHA are 40-character Git object identifiers. Artifact SHA-256 is a 64-character digest of artifact bytes. Workflow run IDs and check-run IDs are separate integer identities. Synthetic fixture identities are explicitly typed and cannot be mistaken for Git identities.

The first registry implementation checks entity-specific ID prefixes, global uniqueness, dangling references, exact source revision/blob bindings, artifact digest consistency, owner/Auditor/Verification evidence events, and dependency endpoints. Cycle detection examines all edges before applying per-edge policy, so a PERMITTED edge cannot hide a cycle containing a PROHIBITED edge. The verifier checks whether each edge belongs to any directed cycle before applying its policy. A cyclic PROHIBITED edge fails; a cyclic JUSTIFICATION_REQUIRED edge needs a sufficient justification. This avoids missing prohibited edges in overlapping cycles. The test gate rejects empty suites, skipped tests, expected failures, and unexpected successes.

## 4. Verification layers and implementation status

| Mandate layer | Bootstrap treatment | Status |
|---|---|---|
| 1 Structural | JSON parsing, Draft 2020-12 schema validation, IDs and registry structure | IMPLEMENTED; CI pending |
| 2 Requirement | Typed requirement shape, source binding and traceability references | PARTIAL IMPLEMENTATION |
| 3 Logical | Semantic contradiction and satisfiability analysis | NOT IMPLEMENTED; requires a bounded formal model |
| 4 Dependency | Typed references and cycle policy | IMPLEMENTED for initial graph model; CI pending |
| 5 Lifecycle | Pure finding-transition guard and actor/evidence checks | IMPLEMENTED for defined transitions; CI pending |
| 6 Authority | Owner-only decision and maturity promotion constraints | PARTIAL IMPLEMENTATION |
| 7 Evidence | Provenance, revision identity and digest shape | SCHEMA IMPLEMENTED; freshness engine pending |
| 8 Cross-source | Multi-source relationships | MODEL CAPABLE; no real source ingestion in Phase A |
| 9 Regression | Deterministic unit tests and push-triggered CI | WORKFLOW ADDED; CI pending |
| 10 Self-conformance | Synthetic positive, negative and adversarial fixtures | 31 stable test specifications catalogued; CI pending |

No row above is independently audited. CI results must bind to the exact commit on which they ran.

## 5. Finding and lifecycle boundary

The finding lifecycle is append-only. A transition guard is a pure decision function: it does not persist, overwrite, or close records. Engineering may investigate and propose corrections; verification may record test evidence; Auditor alone may assert independent verification; Owner alone may make owner decisions. Evidence-bearing transitions require evidence references. Rejected transitions leave the current state unchanged.

The bootstrap now includes a research SQLite event store with append-only per-stream hash chains, atomic event-plus-projection transactions, optimistic version checks, global event-ID idempotency, and recovery verification. It is not a multi-host database, a signed/non-repudiable log, or a production service. Runtime durability depends on a persistent local filesystem path supplied by the deployment host.

## 6. Evidence and freshness

Source bindings record repository/path plus a revision identity and blob identity. CI evidence must additionally bind workflow, run, attempt, check-run and exact commit. Artifact integrity uses SHA-256 over artifact bytes. It is never compared with a Git commit SHA.

Freshness is dependency-aware in the target design. The initial schema records CURRENT, STALE, INVALIDATED, UNBOUND, or UNKNOWN; automatic changed-path/transitive-dependency invalidation is not implemented yet.

## 7. GitHub workflow and security

The bootstrap workflow is research-only and push-triggered on the dedicated research branch. It uses read-only repository permissions, a pinned checkout action, no secrets, no privileged artifact execution, and no production enforcement. It pins checkout and Python setup Actions to verified full commit SHAs, runs the fail-closed finite unit suite, rejects empty/skipped suites, and validates the synthetic registry fixture. A workflow file alone is not evidence that CI ran.

The workflow is not a required check and does not change repository rulesets. No workflow-dispatch capability is assumed.

## 8. Independent audit boundary

Engineering implementation and self-tests are not independent audit. The audit record schema requires an Auditor creator identity. The separate Auditor plugin remains the independent reviewer and is not modified by this bootstrap. An independent audit must examine the exact implementation SHA, schema/model assumptions, counterexamples, test oracles, CI permissions, and evidence provenance.

## 9. Failure handling and limits

- Schema errors fail closed and prevent cross-record validation from being represented as successful.
- Duplicate IDs and dangling references are deterministic errors.
- Prohibited cycles fail validation; permitted cycles are not rejected by assumption.
- Owner-only and Auditor-only transitions are rejected by the pure guard.
- Missing tools, unexecuted CI, and unavailable external persistence remain NOT EXECUTED or BLOCKED, never PASS.
- Semantic completeness, natural-language contradiction detection, formal proof, source ingestion, independent audit, and owner approval remain outside this first slice. The new event-store implementation still requires exact-SHA CI and independent audit; no production persistence path is configured.

## 10. Next bounded increments

1. Execute the bootstrap suite on the exact branch head and correct any failures.
2. Add machine-readable verification reports with source/fixture/commit binding.
3. Integrate the SQLite event store with authenticated finding lifecycle transitions and persist evidence-freshness invalidation as immutable events.
4. Add dependency-aware evidence freshness evaluation.
5. Add a generic, read-only source adapter that accepts only owner-selected source identities; do not activate it for individual contracts during Phase A.
6. Add independent Auditor challenge and record its actual result.
7. Complete the remaining verification layers and bootstrap acceptance gates with finite test criteria.

**Current decision:** NCVES v2.2 is accepted as the working engineering mandate only. The architecture and implementation remain research candidates. Phase B is not authorized.
