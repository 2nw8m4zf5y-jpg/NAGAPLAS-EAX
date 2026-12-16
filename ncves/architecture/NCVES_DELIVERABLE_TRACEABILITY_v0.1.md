# NCVES Deliverable Traceability v0.1

**Status:** RESEARCH INVENTORY / NOT APPROVED  
**Scope:** Phase A system bootstrap only. This matrix maps the twenty logical deliverables in mandate v2.2 to real artifacts and honest implementation states. No placeholder files are created for unfinished items.

| ID | Logical deliverable | Current artifact / evidence | State | Remaining work |
|---|---|---|---|---|
| NCVES-001 | Mission, Scope, Actors and Authority | NCVES_BOOTSTRAP_ARCHITECTURE_v0.1.md; NCVES_BOOTSTRAP_REQUIREMENTS_v0.1.json | PARTIAL | Complete role lifecycle and owner-gate verification |
| NCVES-002 | System Context and Component Architecture | NCVES_BOOTSTRAP_ARCHITECTURE_v0.1.md | PARTIAL | Formalize interfaces, data ownership and failure contracts |
| NCVES-003 | Source Registry and Canonical Source Adapter | registry.schema.json; engine/registry.py | PARTIAL / IMPLEMENTED_NOT_VERIFIED | Exact-commit read-only adapter and blob identity checks are implemented; cross-repository authorization and large-file fallback remain unverified; no contract files inspected |
| NCVES-004 | Typed Requirement Model and Schema Set | registry.schema.json; bootstrap requirements register | PARTIAL | Persisted registry service and migration policy not implemented |
| NCVES-005 | Requirement Identity and Revision Lineage | registry.schema.json; source revision/blob binding checks | PARTIAL | Split/merge/supersession matching and lineage migration not implemented |
| NCVES-006 | Dependency Graph and Conflict Semantics | engine/registry.py; cycle-policy tests | PARTIAL | Full typed-edge semantics, conflict solver and exhaustive graph analysis remain |
| NCVES-007 | Finding Lifecycle and Dispute Protocol | engine/lifecycle.py; lifecycle tests | PARTIAL | Append-only event persistence, concurrency, retries and recovery not implemented |
| NCVES-008 | Verification Engine and Ten-Layer Model | engine/registry.py; engine/cli.py; architecture spec | PARTIAL | Only initial structural, reference, dependency and authority slices executable |
| NCVES-009 | Formal and Semantic Verification Boundaries | Architecture spec §4 and mandate boundary | SPECIFIED / NOT IMPLEMENTED | Formal models and semantic analysis require bounded acceptance criteria |
| NCVES-010 | GitHub Integration and Workflow Security | .github/workflows/ncves-bootstrap.yml; research-only workflow checks | PARTIAL | Actions run identity is checked read-only; broader workflow threat-model verification remains |
| NCVES-011 | Engineering/Verification Exchange Protocol | Architecture spec §5 | SPECIFIED / NOT IMPLEMENTED | Durable typed exchange, idempotency and partial-write recovery |
| NCVES-012 | Independent Audit Interface and Independence Model | registry.schema.json audit record; audit/NCVES_BOOTSTRAP_AUDIT_REQUEST_v0.2.md targets 620fad5c7006509e83d0dbe55a7770f472ffacd9 | READY FOR INDEPENDENT REVIEW / NOT AUDITED | Auditor review of exact target SHA remains outstanding |
| NCVES-013 | Evidence, Provenance and Freshness Model | registry.schema.json; exact binding/digest checks | PARTIAL / IMPLEMENTED_NOT_VERIFIED | Freshness recomputation and GitHub artifact-byte resolver are implemented; live artifact evidence, signed provenance and durable invalidation persistence remain unverified |
| NCVES-014 | Regression and Cross-Source Verification Design | ncves/tests/TEST_CATALOG_v0.1.json; source revision/blob binding and regression checks | PARTIAL | Generic read-only source adapter and freshness recomputation are implemented; cross-source execution remains dormant until owner selects scope |
| NCVES-015 | NCVES Self-Conformance Test Specification | TEST_CATALOG_v0.1.json; 79 deterministic test methods; public fail-closed gate | IMPLEMENTED_NOT_VERIFIED | Exact final SHA and run evidence are recorded in the remediation evidence package; independent scope review remains outstanding |
| NCVES-016 | Failure Recovery and Consistency Protocol | Architecture spec §9 | SPECIFIED / NOT IMPLEMENTED | Crash-point, interrupted-write, concurrency and replay implementation |
| NCVES-017 | Security, Permissions and Threat Model | Research workflow permissions; AD-NCVES-005 | PARTIAL | Full threat model and adversarial workflow tests |
| NCVES-018 | EAX Continuity and Archive Integration | ncves/engine/eax_archive.py; typed evidence archive_bindings; conversation-archive/bootstrap read-back | PARTIAL / IMPLEMENTED_NOT_VERIFIED | Read-only record/schema/chain verification exists; no NCVES event-store write path or EAX archive mutation is implemented |
| NCVES-019 | Implementation and Migration Roadmap | Architecture spec §10; architecture decisions | PARTIAL | Bounded milestones and dependency sequencing |
| NCVES-020 | Bootstrap Acceptance Criteria and Owner Handoff | Mandate v2.2 gates; this matrix; test catalog | PARTIAL | Complete finite evidence set and independent audit before owner review |

## Status interpretation

- **PARTIAL:** A real artifact or executable subset exists, but acceptance scope is incomplete.
- **SPECIFIED / NOT IMPLEMENTED:** The design exists; no executable implementation is claimed.
- **DEFERRED:** Explicitly outside current Phase A activity or blocked by owner selection.
- **CI VERIFIED:** The exact listed commit passed the configured CI jobs; this does not establish semantic completeness or independent audit.

## Evidence boundary

The test catalog specifies tests; execution evidence is provided by GitHub Actions and must be bound to the exact run head SHA. No individual contract has been selected, enumerated, fetched or substantively analyzed.

