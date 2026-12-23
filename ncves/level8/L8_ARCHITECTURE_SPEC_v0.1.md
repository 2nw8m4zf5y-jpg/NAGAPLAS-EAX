# NCVES Level 8 Architecture Specification v0.1

**Mission:** NCVES-L8-AUTONOMOUS-CONTRACT-RESEARCH-001  
**Status:** ENGINEERING DESIGN / NOT OWNER-APPROVED / NOT IMPLEMENTED  
**Baseline:** NCVES Level-4 candidate SHA e3bcb669516a0c0baffee960bd1f73497ffce58f  
**Design principle:** Additive, reuse-first, source-traceable, fail-closed.

## 1. Purpose

Level 8 adds a generic autonomous contract research and completion engine. It transforms approved source documents into source-bound extraction candidates, stable requirement records, typed dependency graphs, contradiction findings, requirement-scoped research tasks, finite work packages, lifecycle events, evidence and recoverable checkpoints.

It does not replace the NCVES registry, NCGS-specific conformance logic, existing Level 1–7 test runner, evidence system or EAX archive.

## 2. Architectural layers

1. **Source custody:** approved source identity, original bytes, SHA-256, retrieval metadata and immutable source revision.
2. **Ingestion and parser adapters:** format detection, safe extraction, bounded resource use and explicit warnings for unsupported content.
3. **Requirement extraction:** source-anchored candidate identification, normative classification, atomicity analysis and parent/child lineage.
4. **Canonical registry adapter:** uses existing `SRC-*`, `REQ-*`, `DEP-*`, `FND-*`, `TST-*`, `EVD-*`, `AUD-*` and `DEC-*` records. Level 8 sidecars extend missing metadata without silently changing registry.schema v0.1.0.
5. **Dependency and contradiction analysis:** typed provenance-aware graph, cycle policy and deterministic structural conflict checks. Semantic findings remain candidates until independently reviewed or owner-decided.
6. **Research coordinator:** requirement-scoped source queries, authority/applicability checks, immutable source snapshots and non-authoritative research states.
7. **Work-package orchestrator:** finite tasks, bounded concurrency, idempotency, task attempts, lease epochs, fencing tokens and deterministic aggregation.
8. **Lifecycle and invalidation:** actor-authorized state transitions, append-only events, dependency-aware stale-result invalidation and revalidation scheduling.
9. **Evidence and trust adapter:** exact-SHA and artifact provenance using existing NCVES evidence mechanisms; external WORM and production Auditor trust remain explicit dependencies.
10. **Recovery and observability:** repository-first checkpoint recovery, queue reconciliation, structured logs and resource metrics.

## 3. Component boundaries

| Component | Responsibility | Must not do |
|---|---|---|
| SourceVault | Preserve original bytes and source identity | Rewrite canonical source or execute content |
| ParserSandbox | Extract text/structure under limits | Access credentials, network or unrestricted filesystem |
| RequirementExtractor | Emit source-anchored candidates | Declare normative authority or owner acceptance |
| RegistryAdapter | Validate and publish typed records/sidecars | Create a competing source of truth |
| GraphEngine | Build and validate typed edges | Promote inferred edges to proven edges |
| ContradictionAnalyzer | Detect structural and candidate semantic conflicts | Resolve normative conflicts autonomously |
| ResearchCoordinator | Plan and record requirement research | Treat LLM output or citations as acceptance |
| WorkPackageCoordinator | Assign finite work and aggregate isolated results | Allow workers to write shared registry state |
| LifecycleEngine | Enforce actor/state/evidence preconditions | Skip transitions or self-accept Engineering work |
| InvalidationEngine | Mark dependent research/tests/evidence stale | Reuse stale evidence |
| EvidenceAdapter | Bind artifacts to source SHA and execution identity | Claim WORM or independent trust without infrastructure |
| RecoveryManager | Reconcile checkpoint with live HEAD and records | Restore from unverified handoff text alone |

## 4. Source of truth and persistence

- Existing NCVES core records remain canonical for source, requirement, dependency, finding, test, evidence, audit and decision identities.
- Level 8-specific metadata is stored in versioned sidecar records keyed by those canonical IDs.
- Original source bytes are preserved by content hash and referenced from the approved canonical source repository. A new copy is created only when the owner authorizes that custody location.
- Persistent Level 8 state is stored in `ncves/level8/` as append-only, versioned records.
- Derived indexes and search indexes are rebuildable and are never the only source of truth.
- A publication batch is one Git commit. The coordinator uses compare-and-swap against the expected parent SHA. A concurrent update causes rejection and reconciliation, not silent overwrite.
- Git history is not WORM storage. External evidence custody and monotonic checkpoint infrastructure remain separate production dependencies.

## 5. Requirement identity and lineage

- IDs are never derived solely from line numbers.
- Prefer an explicit stable clause identifier from the source where one exists.
- Otherwise use source namespace plus stable section/anchor identity and normalized requirement fingerprint as candidate matching inputs.
- Formatting changes may preserve an ID when source lineage and normative meaning remain stable.
- Material changes create a new immutable version with predecessor/supersession links.
- Splits create new child IDs and preserve the original parent.
- Merges create a new ID with all predecessor IDs.
- Ambiguous identity matches require review; similarity scores never silently merge records.

## 6. Ingestion and extraction completeness

Track independent metrics:
- raw-byte custody;
- text extraction;
- structure/table/footnote/appendix extraction;
- normative candidate recall;
- classification coverage;
- source-location coverage;
- dependency extraction coverage.

A parser warning or unsupported diagram/embedded visual remains visible and prevents a COMPLETE ingestion status when it may contain normative content. Text extraction completeness is not semantic requirement completeness.

## 7. Dependency and contradiction model

Support the mission's typed relations: DEPENDS_ON, REFINES, DERIVED_FROM, CONFLICTS_WITH, BLOCKS, EVIDENCE_FOR, IMPLEMENTED_BY, VERIFIED_BY, SUPERSEDES, PARENT_OF, CHILD_OF and APPLIES_TO.

Every edge includes provenance type (source-explicit, derived, inferred, owner decision or test-observed), source location, confidence and verification status. Cycle policy is relation-specific. A CONFLICTS_WITH cycle is not automatically invalid; a DEPENDS_ON or PARENT_OF cycle may be prohibited or require justification.

Deterministic checks may prove structural conflicts. Semantic contradiction candidates remain unverified until independent evidence or owner decision.

## 8. Research and LLM boundary

Research results are typed as HYPOTHESIS, RESEARCH_FINDING, PROVEN_BY_SOURCE, IMPLEMENTATION_VERIFIED, INDEPENDENTLY_VERIFIED, OWNER_ACCEPTED, REJECTED or INVALIDATED.

Every result binds the source identity, source revision/hash, retrieval time, authority, applicability, supporting passage locators, limitations, tool/model version and task specification version where available.

An LLM is a non-authoritative worker. It cannot issue an Auditor verdict, authenticate owner authority, or transition a requirement to OWNER_ACCEPTED.

## 9. Parallel execution model

Use bounded fan-out with isolated workers:
- coordinator creates immutable task specs and unique idempotency keys;
- each worker receives a run/attempt identity and coordinator-issued lease epoch/fencing token;
- workers emit immutable result artifacts only;
- workers cannot publish shared registry changes;
- coordinator validates current token, input hashes and result schema;
- deterministic aggregator sorts and validates results;
- one coordinator commit publishes the batch using exact-parent compare-and-swap.

A stale or expired worker result is rejected. Retries reuse the idempotency key but increment attempt identity. Dead-letter tasks remain visible. Cancellation and timeout are recorded as lifecycle events.

## 10. API strategy

CLI and repository operations are the first implementation boundary. A stable versioned REST API is specified in `L8_API_SPEC_v0.1.yaml` but is not implemented. The API must never bypass the same schema, identity, lifecycle and evidence checks as the CLI.

## 11. Failure and recovery

All state-changing operations are append-only and idempotent. A failed parse preserves source identity and warnings but does not publish requirements. A failed registry compare-and-swap requires re-read and deterministic reconciliation. A failed trust check blocks promotion. Recovery starts from the last verified repository checkpoint and verifies live HEAD, record hashes, work queue, evidence index and stale dependencies.

## 12. Compatibility

Do not modify existing registry.schema v0.1.0 or existing Level 1–7 behavior in place. Level 8 uses sidecar schemas initially. Any later core-schema extension requires a new schema version, dual-read/dual-validation period, migration tests and explicit architecture review.

## 13. Capacity targets

Benchmark 120, 500, 1,000 and 5,000 requirements independently. These are test sizes, not known contract sizes. Larger sizes are supported only after measured resource limits and quality thresholds are published.

## 14. Required architecture deliverable map

| # | Deliverable | Specification location |
|---|---|---|
| 1 | Level 8 architecture | This document |
| 2 | Requirement registry schema | Existing registry plus L8 requirement sidecar schema |
| 3 | Source document schema | L8 ingestion/source schema |
| 4 | Dependency graph schema | L8 dependency-edge schema |
| 5 | Research result schema | L8 research-result schema |
| 6 | Evidence schema | Existing evidence plus L8 evidence extension |
| 7 | Defect schema | Existing finding plus L8 defect extension |
| 8 | Work package schema | L8 work-package schema |
| 9 | Lifecycle transitions | Event model and lifecycle-event schema |
| 10 | API specification | L8_API_SPEC_v0.1.yaml |
| 11 | Event model | L8_EVENT_MODEL_v0.1.md |
| 12 | Security threat model | L8_SECURITY_THREAT_MODEL_v0.1.md |
| 13 | Trust boundaries | Threat model and this document |
| 14 | Data migration plan | L8_MIGRATION_PLAN_v0.1.md |
| 15 | Compatibility specification | L8_COMPATIBILITY_SPEC_v0.1.md |
| 16 | Failure/recovery | L8_FAILURE_RECOVERY_SPEC_v0.1.md |
| 17 | Capacity benchmarks | L8_CAPACITY_BENCHMARK_SPEC_v0.1.md |
| 18 | Operational runbook | L8_OPERATIONAL_RUNBOOK_v0.1.md |
| 19 | Auditor handoff | L8_AUDITOR_HANDOFF_SPEC_v0.1.md |
| 20 | Owner acceptance | L8_OWNER_ACCEPTANCE_SPEC_v0.1.md |

## 15. Non-claims

This is an engineering architecture proposal. It is not owner-approved normative policy, not production implementation, not a security certification, not evidence of 5,000-requirement capacity and not independent Auditor acceptance.
