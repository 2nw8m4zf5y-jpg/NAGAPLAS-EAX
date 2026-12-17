# NCVES Component Specification and Traceability v0.1
**Status:** DRAFT / PROPOSED / NOT APPROVED. No controlling mandate selected.

## Rules
- Component identities are `NCVES-###@mandate-v1.0` and `NCVES-###@mandate-v2.2`, never bare numeric IDs.
- The same numeric ID across versions is not assumed to be the same component.
- The following purpose/I-O/interface mappings are proposed engineering decomposition to make the roadmap testable. They do not amend either mandate.
- Final active mapping is blocked by ODR-NCVES-001. Historical reports are not rewritten.

## NCVES-001@mandate-v1.0 — System Mission, Scope and Authority Model
- **Purpose:** Defines purpose, scope, actors and reserved decisions.
- **Inputs:** Owner mandate, scope sources, actor roles.
- **Outputs:** Mission statement, actor/action matrix, authority limits.
- **Interfaces:** Owner, Engineering, Auditor, repository and contract boundaries.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-01
- **Required Gate:** ROADMAP-GATE-02
- **Test:** `NCVES-RM-COMP-001`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-001/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-001@mandate-v2.2` — Mission, Scope, Actors and Authority. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-002@mandate-v1.0 — System Context and Component Architecture
- **Purpose:** Defines subsystem boundaries, data ownership and interfaces.
- **Inputs:** Approved scope, component list, source graph.
- **Outputs:** Context model, component/interface registry.
- **Interfaces:** All NCVES components and external actors.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-01
- **Required Gate:** ROADMAP-GATE-03
- **Test:** `NCVES-RM-COMP-002`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-002/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-002@mandate-v2.2` — System Context and Component Architecture. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-003@mandate-v1.0 — Contract Source Registry Specification
- **Purpose:** Identifies canonical and supporting sources by immutable identity.
- **Inputs:** Repository, path, ref, commit/blob, lifecycle metadata.
- **Outputs:** Source registry, source resolver, drift event.
- **Interfaces:** GitHub adapter, provenance, requirement registry.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-02
- **Required Gate:** ROADMAP-GATE-01/03
- **Test:** `NCVES-RM-COMP-003`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-003/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-003@mandate-v2.2` — Source Registry and Canonical Source Adapter. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-004@mandate-v1.0 — Typed Requirement Registry Specification
- **Purpose:** Represents atomic requirements with type, status and source lineage.
- **Inputs:** Source clauses, owner decisions, requirement taxonomy.
- **Outputs:** Requirement schema, indexes, validation rules.
- **Interfaces:** Source registry, identity lineage, traceability.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-02
- **Required Gate:** ROADMAP-GATE-03/05
- **Test:** `NCVES-RM-COMP-004`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-004/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-004@mandate-v2.2` — Typed Requirement Model and Schema Set. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-005@mandate-v1.0 — Requirement Identity and Revision Lineage
- **Purpose:** Maintains stable requirement identity across revisions and transformations.
- **Inputs:** Requirement IDs, source revisions, change records.
- **Outputs:** Lineage graph, split/merge/supersession records.
- **Interfaces:** Requirement registry and change-impact engine.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-02/08
- **Required Gate:** ROADMAP-GATE-03/04
- **Test:** `NCVES-RM-COMP-005`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-005/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-005@mandate-v2.2` — Requirement Identity and Revision Lineage. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-006@mandate-v1.0 — Dependency Graph Specification
- **Purpose:** Represents typed relations and prerequisite semantics.
- **Inputs:** Versioned requirements/contracts, relation source and owner decisions.
- **Outputs:** Typed graph, SCC report, cycle-resolution records.
- **Interfaces:** Requirement registry, authority workflow, verifier.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-03
- **Required Gate:** ROADMAP-GATE-03/06
- **Test:** `NCVES-RM-COMP-006`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-006/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-006@mandate-v2.2` — Dependency Graph and Conflict Semantics. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-007@mandate-v1.0 — Finding Lifecycle and Dispute Protocol
- **Purpose:** Tracks finding intake, dispute, disposition and immutable history.
- **Inputs:** Audit reports, findings, evidence and actor roles.
- **Outputs:** Finding state machine, dispute and disposition events.
- **Interfaces:** Audit interface, evidence store and decision workflow.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-05
- **Required Gate:** ROADMAP-GATE-09
- **Test:** `NCVES-RM-COMP-007`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-007/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-007@mandate-v2.2` — Finding Lifecycle and Dispute Protocol. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-008@mandate-v1.0 — Verification Engine Architecture
- **Purpose:** Defines verification layers and deterministic execution.
- **Inputs:** Requirements, schemas, tests, fixtures and source pins.
- **Outputs:** Verification plan, result schema, execution report.
- **Interfaces:** Oracle framework, CI and evidence store.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-07
- **Required Gate:** ROADMAP-GATE-07
- **Test:** `NCVES-RM-COMP-008`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-008/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-008@mandate-v2.2` — Verification Engine and Ten-Layer Model. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-009@mandate-v1.0 — Formal and Semantic Verification Model
- **Purpose:** Defines formal properties, semantic review boundaries and proof obligations.
- **Inputs:** Typed models, assumptions, normative source text.
- **Outputs:** Formal properties, semantic-review contract, limitations.
- **Interfaces:** Verification engine and independent oracle.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-07
- **Required Gate:** ROADMAP-GATE-07/08
- **Test:** `NCVES-RM-COMP-009`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-009/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-009@mandate-v2.2` — Formal and Semantic Verification Boundaries. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-010@mandate-v1.0 — Cross-Contract Verification Protocol
- **Purpose:** v1.0: verifies cross-contract compatibility and conflicts.
- **Inputs:** Authorized contract set, typed relations, requirements and revisions.
- **Outputs:** Cross-contract compatibility reports and conflict cases.
- **Interfaces:** Dependency graph, requirement registry and authority model.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-10
- **Required Gate:** ROADMAP-GATE-05/06
- **Test:** `NCVES-RM-COMP-010`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-010/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-010@mandate-v2.2` — GitHub Integration and Workflow Security. This is a separate identity. Its purpose is materially different from the v1.0 component with the same number; no mapping equivalence is permitted.

## NCVES-011@mandate-v1.0 — Engineering and Verification Exchange Protocol
- **Purpose:** Exchanges typed requests, findings, decisions and evidence.
- **Inputs:** Engineering/Auditor message schema and event identity.
- **Outputs:** Exchange schema, idempotency/recovery protocol.
- **Interfaces:** Audit integration, lifecycle and evidence.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-09
- **Required Gate:** ROADMAP-GATE-08/09/10
- **Test:** `NCVES-RM-COMP-011`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-011/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-011@mandate-v2.2` — Engineering/Verification Exchange Protocol. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-012@mandate-v1.0 — Independent Audit Integration Protocol
- **Purpose:** Enables Auditor to independently retrieve, challenge and report.
- **Inputs:** Immutable source/evidence references and read-only access.
- **Outputs:** Audit request/response, challenge and finding package.
- **Interfaces:** Evidence store, test register and role separation.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-07
- **Required Gate:** ROADMAP-GATE-08
- **Test:** `NCVES-RM-COMP-012`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-012/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-012@mandate-v2.2` — Independent Audit Interface and Independence Model. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-013@mandate-v1.0 — Evidence and Provenance Model
- **Purpose:** Binds every claim to exact sources, actors, artifacts and freshness.
- **Inputs:** Source pins, test execution, raw outputs and decisions.
- **Outputs:** Evidence schema, digest record, freshness/revocation status.
- **Interfaces:** Source registry, lifecycle, CI and audit.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-06
- **Required Gate:** ROADMAP-GATE-09
- **Test:** `NCVES-RM-COMP-013`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-013/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-013@mandate-v2.2` — Evidence, Provenance and Freshness Model. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-014@mandate-v1.0 — GitHub CI/CD Integration Specification
- **Purpose:** v1.0: specifies reproducible least-privilege CI/CD integration.
- **Inputs:** Repository layout, workflows, branch and permission rules.
- **Outputs:** Workflow contract, run identity and artifact provenance.
- **Interfaces:** Verification engine, evidence store, EAX and repository adapters.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-09
- **Required Gate:** ROADMAP-GATE-09/10
- **Test:** `NCVES-RM-COMP-014`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-014/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-014@mandate-v2.2` — Regression and Cross-Source Verification Design. This is a separate identity. Its purpose is materially different from the v1.0 component with the same number; no mapping equivalence is permitted.

## NCVES-015@mandate-v1.0 — NCVES Self-Verification Specification
- **Purpose:** Defines finite self-tests for schemas, lifecycle, authority, graph and evidence.
- **Inputs:** NCVES models, test fixtures and independent oracles.
- **Outputs:** Self-conformance suite and reports.
- **Interfaces:** Verification engine, registry, lifecycle and CI.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-07/09
- **Required Gate:** ROADMAP-GATE-07/10
- **Test:** `NCVES-RM-COMP-015`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-015/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-015@mandate-v2.2` — NCVES Self-Conformance Test Specification. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-016@mandate-v1.0 — Failure Recovery and Consistency Protocol
- **Purpose:** Specifies atomicity, retry, crash recovery, backup/restore and consistency.
- **Inputs:** Persistence model, event store, sync and deployment assumptions.
- **Outputs:** Recovery state machine, failure matrix and evidence.
- **Interfaces:** Lifecycle, evidence, CI and EAX continuity.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-09
- **Required Gate:** ROADMAP-GATE-09/10
- **Test:** `NCVES-RM-COMP-016`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-016/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-016@mandate-v2.2` — Failure Recovery and Consistency Protocol. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-017@mandate-v1.0 — Security, Permissions and Separation of Duties
- **Purpose:** Defines least privilege, threat boundaries and separation of duties.
- **Inputs:** Actors, repository boundaries and workflow threat model.
- **Outputs:** Threat model, permission matrix and negative tests.
- **Interfaces:** Authority, GitHub integration and audit interface.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-04/06/09
- **Required Gate:** ROADMAP-GATE-02/04/09
- **Test:** `NCVES-RM-COMP-017`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-017/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-017@mandate-v2.2` — Security, Permissions and Threat Model. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-018@mandate-v1.0 — NCGS Compatibility and Governance Mapping
- **Purpose:** v1.0: maps NCGS duties, clauses, CG principles and AC to NCVES controls.
- **Inputs:** Exact NCGS source, clause matrix and selected mandate namespace.
- **Outputs:** Clause-to-component matrix, AC verification and compatibility report.
- **Interfaces:** Requirement registry, evidence model, verifier and owner decisions.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-10/11/12
- **Required Gate:** ROADMAP-GATE-05/11/12
- **Test:** `NCVES-RM-COMP-018`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-018/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-018@mandate-v2.2` — EAX Continuity and Archive Integration. This is a separate identity. Its purpose is materially different from the v1.0 component with the same number; no mapping equivalence is permitted.

## NCVES-019@mandate-v1.0 — Implementation and Migration Roadmap
- **Purpose:** Sequences implementation, migration, dependencies, acceptance and handoff.
- **Inputs:** Approved mandate, component registry and risk register.
- **Outputs:** Implementation phases, migration plan and exit criteria.
- **Interfaces:** All component specs, phases, Gates and test register.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-11
- **Required Gate:** ROADMAP-GATE-11
- **Test:** `NCVES-RM-COMP-019`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-019/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-019@mandate-v2.2` — Implementation and Migration Roadmap. This is a separate identity. Detailed compatibility of definitions and interfaces remains subject to clause-level review.

## NCVES-020@mandate-v1.0 — Acceptance Criteria and Verification Test Plan
- **Purpose:** v1.0: defines acceptance requirements and finite test/oracle packages.
- **Inputs:** NCGS ACs, component requirements, counterexamples and decisions.
- **Outputs:** Master test register, fixtures, oracle plans and acceptance package.
- **Interfaces:** All components, phase/Gate contracts and independent audit.
- **Dependencies:** Explicit source/requirement identity, authority and evidence links. No strict edge is inferred from this proposed mapping.
- **Owning/supporting phase:** PH-07/11/12
- **Required Gate:** ROADMAP-GATE-07/11/12
- **Test:** `NCVES-RM-COMP-020`
- **Verification:** Independent interface and traceability review; positive/negative fixture; exact source and output SHA; read-back.
- **Evidence:** `evidence/COMP-020/` with fixture, raw output, result and reviewer.
- **Completion:** Purpose, I/O, interfaces, dependency edges and linked phase/Gate/test records resolve within this versioned namespace; mandatory tests executed and pass; no blocking finding.

**v2.2 counterpart:** `NCVES-020@mandate-v2.2` — Bootstrap Acceptance Criteria and Owner Handoff. This is a separate identity. Its scope is bootstrap-specific, unlike the general v1.0 acceptance/test plan.

## Confirmed collision register
| Numeric ID | v1.0 meaning | v2.2 meaning | Required handling |
|---|---|---|---|
| 010 | Cross-Contract Verification Protocol | GitHub Integration and Workflow Security | Separate namespaces; no equivalence |
| 014 | GitHub CI/CD Integration Specification | Regression and Cross-Source Verification Design | Separate namespaces; no equivalence |
| 018 | NCGS Compatibility and Governance Mapping | EAX Continuity and Archive Integration | Separate namespaces; no equivalence |
| 020 | General acceptance and verification test plan | Bootstrap acceptance and owner handoff | Scope change; preserve both |

## Completion limits
All 20 v1.0 and 20 v2.2 identities are enumerated. The detailed v1.0 mapping above is a proposed work decomposition; the v2.2 counterpart titles are pinned to mandate v2.2. Final component selection, migration and any active implementation require ODR-NCVES-001. Component tests remain NOT EXECUTED.
