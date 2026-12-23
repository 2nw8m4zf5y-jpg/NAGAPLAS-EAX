# NCVES Level 8 Data Contracts v0.1

**Status:** DESIGN SPECIFICATION / SCHEMAS PENDING VALIDATION  
**Compatibility baseline:** existing `ncves/schemas/registry.schema.json` v0.1.0.

## 1. Canonical identity reuse

| Entity | Canonical identity | Level 8 extension |
|---|---|---|
| Source | SRC-* | ING-* ingestion and source-document metadata |
| Requirement | REQ-* | EXT-* extraction/atomicity/source-anchor metadata |
| Dependency | DEP-* | provenance/confidence/typed relation edge extension |
| Finding/defect | FND-* | root cause, reproduction, remediation and regression extension |
| Test | TST-* | benchmark and execution binding extension |
| Evidence | EVD-* | trust, revocation, expiry and independent-verifier extension |
| Audit | AUD-* | independent scope and verdict references |
| Decision | DEC-* | owner-only authority basis and scope |

Level 8 must not generate a second canonical requirement ID for the same source clause. Sidecars reference the canonical ID.

## 2. New Level 8 entities

- IngestionJob (ING-*): source_id, original filename, MIME, byte size, raw SHA-256, repository/path/revision, retrieval time, parser/version, resource limits, status, warnings and output references.
- RequirementExtraction (EXT-*): requirement_id, source_id, source SHA, exact locator, fragment hash, exact and normalized text references, extraction method, normative cues, atomicity state, parent/child IDs, confidence and review state.
- DependencyEdgeExtension: canonical DEP-* ID, source/target REQ-*, relationship type, provenance class, source locator, confidence, cycle policy, verification state and evidence.
- ResearchResult (RSR-*): requirement ID, task spec version/hash, provider/model/tool identity, source authority, source version/hash, retrieval time, applicability, supporting locators, limitations, confidence and research state.
- WorkPackage (WPK-*): objective, finite scope, baseline SHA, requirements, dependencies, risks, implementation/test/evidence plans, owner, state, attempt, idempotency key, lease epoch, fencing token and output commit.
- LifecycleEvent (EVT-*): aggregate identity, previous/new state, actor/authority, timestamp, evidence, idempotency key, sequence, previous event hash and event payload digest.
- Checkpoint (CHK-*): repository/branch/commit/tree identity, registry/work-queue/evidence versions, active defects/blockers, last completed package and next authorized package.

## 3. Required validation rules

- IDs are unique within their entity namespace and are never reused for different content.
- Every sidecar points to an existing canonical record and exact source revision.
- Every source locator includes enough information to recover the original fragment. Page/table/row/cell are optional only when inapplicable.
- Source SHA-256 is lowercase 64-hex; Git commit/blob identities use their exact native format.
- Confidence is in [0,1] and never constitutes verification or acceptance.
- Inferred dependencies remain UNVERIFIED until a separate verification transition.
- Research states are monotonic only through authorized transitions; INVALIDATED cannot be silently promoted back to CURRENT.
- OWNER_ACCEPTED requires an Owner-authored decision record.
- INDEPENDENTLY_VERIFIED requires a separate Auditor principal and valid trust state.
- Work-package publication requires the current fencing token and exact baseline SHA.
- Event sequence is strictly increasing per aggregate; previous_event_hash must match the preceding event.
- Unknown fields are rejected unless a new schema version explicitly permits them.

## 4. Invalid states

Reject:
- missing or unresolved source identity;
- duplicate canonical requirement ID with different normative text;
- sidecar source SHA mismatch;
- source locator outside the bound document revision;
- dependency edge with missing endpoint;
- a prohibited cycle without an approved justification;
- stale evidence used as current evidence;
- worker output with expired or superseded fencing token;
- Engineer-authored record claiming Auditor or Owner authority;
- acceptance state without required evidence and authorized actor.

## 5. Versioning and compatibility

Each schema has a semantic version. Patch revisions may clarify descriptions without changing validation. Minor revisions may add optional fields. Major revisions may change required fields or semantics and require migration. Existing registry schema v0.1.0 remains untouched during the first Level 8 implementation. A migration must be idempotent, reversible and tested against historical fixtures.

## 6. Failure behavior

Validation failure preserves the input and emits a structured error; it never silently drops a record. Partial extraction is recorded as PARTIAL with warnings and exact missing-content locators. A failed publication leaves the previous committed state authoritative.


## Implementation checkpoint: schema foundation v0.1

The following 12 sidecar contracts have been implemented as JSON Schema Draft 2020-12 and validated by the dedicated Level 8 CI workflow:

- `source_document.schema.json`
- `requirement_extraction.schema.json`
- `dependency_edge.schema.json`
- `contradiction_finding.schema.json`
- `research_result.schema.json`
- `work_package.schema.json`
- `lifecycle_event.schema.json`
- `evidence_extension.schema.json`
- `defect_extension.schema.json`
- `checkpoint.schema.json`
- `worker_result.schema.json`
- `extraction_summary.schema.json`

The authoritative schema inventory is `L8_SCHEMA_REGISTRY_v0.1.json`. The executable validator is `ncves/level8/validate_schemas.py`; it validates schema definitions, a synthetic bundle, canonical NCVES ID references, source revision/path binding, dependency-cycle policy, work-package dependency cycles, worker fencing acceptance, and RFC 8785 SHA-256 lifecycle event digests.

**Validation evidence:** workflow run #4 (`50595527883`), commit `20df4e420ef39df5c0bc985cc45986c2f54308a1`; 21/21 Level 8 tests and 110/110 complete `ncves/tests` tests passed.

**Scope boundary:** this validates data contracts and validation behavior only. It does not implement document parsing, normative extraction, persistent registry transactions, research providers, worker scheduling, production trust roots, automated recovery, capacity benchmarks or independent Auditor acceptance. Those capabilities remain separately classified in the capability registry.
