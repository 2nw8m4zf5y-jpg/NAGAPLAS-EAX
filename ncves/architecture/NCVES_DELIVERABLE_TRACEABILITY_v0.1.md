# NCVES Deliverable Traceability v0.1

**Status:** RESEARCH INVENTORY / NOT APPROVED  
**Scope:** Phase A system bootstrap only. This matrix maps the twenty logical deliverables in mandate v2.2 to real artifacts and honest implementation states. No placeholder files are created for unfinished items.

| ID | Logical deliverable | Current artifact / evidence | State | Remaining work |
|---|---|---|---|---|
| NCVES-001 | Mission, scope, actors and authority | NCVES_BOOTSTRAP_ARCHITECTURE_v0.1.md; NCVES_BOOTSTRAP_REQUIREMENTS_v0.1.json | PARTIAL | Complete role lifecycle and owner-gate verification |
| NCVES-002 | System context and component architecture | NCVES_BOOTSTRAP_ARCHITECTURE_v0.1.md | PARTIAL | Formalize interfaces, data ownership and failure contracts |
| NCVES-003 | Source registry and canonical source adapter | registry.schema.json; engine/registry.py | PARTIAL / IMPLEMENTED_NOT_VERIFIED | Generic read-only adapter not implemented; no contract files inspected |
| NCVES-004 | Typed requirement registry | registry.schema.json; bootstrap requirements register | PARTIAL | Persisted registry service and migration policy not implemented |
| NCVES-005 | Requirement identity and revision lineage | registry.schema.json; source revision/blob binding checks | PARTIAL | Split/merge/supersession matching and lineage migration not implemented |
| NCVES-006 | Dependency graph and conflict semantics | engine/registry.py; cycle-policy tests | PARTIAL | Full typed-edge semantics, conflict solver and exhaustive graph analysis remain |
| NCVES-007 | Finding lifecycle and dispute protocol | engine/lifecycle.py; lifecycle tests | PARTIAL | Append-only event persistence, concurrency, retries and recovery not implemented |
| NCVES-008 | Verification engine and ten-layer model | engine/registry.py; engine/cli.py; architecture spec | PARTIAL | Only initial structural, reference, dependency and authority slices executable |
| NCVES-009 | Formal and semantic verification boundaries | Architecture spec §4 and mandate boundary | SPECIFIED / NOT IMPLEMENTED | Formal models and semantic analysis require bounded acceptance criteria |
| NCVES-010 | GitHub Integration and Workflow Security | .github/workflows/ncves-bootstrap.yml; research-only workflow checks | PARTIAL | Actions run identity is checked read-only; broader workflow threat-model verification remains |
| NCVES-011 | Engineering/verification exchange protocol | Architecture spec §5 | SPECIFIED / NOT IMPLEMENTED | Durable typed exchange, idempotency and partial-write recovery |
| NCVES-012 | Independent audit interface and independence model | registry.schema.json audit record; audit/NCVES_BOOTSTRAP_AUDIT_REQUEST_v0.2.md targets 620fad5c7006509e83d0dbe55a7770f472ffacd9 | READY FOR INDEPENDENT REVIEW / NOT AUDITED | Auditor review of exact target SHA remains outstanding |
| NCVES-013 | Evidence, provenance and freshness model | registry.schema.json; exact binding/digest checks | PARTIAL / IMPLEMENTED_NOT_VERIFIED | Dependency-aware freshness engine, signed provenance and persistence |
| NCVES-014 | Regression and Cross-Source Verification Design | ncves/tests/TEST_CATALOG_v0.1.json; source revision/blob binding and regression checks | PARTIAL | Generic source adapter, dependency-aware freshness invalidation and cross-source execution remain incomplete |
| NCVES-015 | NCVES self-conformance test specification | TEST_CATALOG_v0.1.json; 31 deterministic tests; run 49825613577 at 620fad5c7006509e83d0dbe55a7770f472ffacd9, 31/31 PASS | CI VERIFIED FOR EXACT RECORDED SHAs | Freeze finite acceptance suite only after independent scope review |
| NCVES-016 | Failure recovery and consistency protocol | Architecture spec §9 | SPECIFIED / NOT IMPLEMENTED | Crash-point, interrupted-write, concurrency and replay implementation |
| NCVES-017 | Security, permissions and threat model | Research workflow permissions; AD-NCVES-005 | PARTIAL | Full threat model and adversarial workflow tests |
| NCVES-018 | EAX Continuity and Archive Integration | ncves/engine/eax_archive.py; typed evidence archive_bindings; conversation-archive/bootstrap read-back | PARTIAL / IMPLEMENTED_NOT_VERIFIED | Read-only record/schema/chain verification exists; no NCVES event-store write path or EAX archive mutation is implemented |
| NCVES-019 | Implementation and migration roadmap | Architecture spec §10; architecture decisions | PARTIAL | Bounded milestones and dependency sequencing |
| NCVES-020 | Bootstrap acceptance criteria and owner handoff | Mandate v2.2 gates; this matrix; test catalog | PARTIAL | Complete finite evidence set and independent audit before owner review |

## Status interpretation

- **PARTIAL:** A real artifact or executable subset exists, but acceptance scope is incomplete.
- **SPECIFIED / NOT IMPLEMENTED:** The design exists; no executable implementation is claimed.
- **DEFERRED:** Explicitly outside current Phase A activity or blocked by owner selection.
- **CI VERIFIED:** The exact listed commit passed the configured CI jobs; this does not establish semantic completeness or independent audit.

## Evidence boundary

The test catalog specifies tests; execution evidence is provided by GitHub Actions and must be bound to the exact run head SHA. No individual contract has been selected, enumerated, fetched or substantively analyzed.

