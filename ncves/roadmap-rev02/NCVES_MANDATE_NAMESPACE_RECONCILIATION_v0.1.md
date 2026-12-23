# NCVES Mandate Namespace Reconciliation v0.1
**Status:** DRAFT / PROPOSED / NOT APPROVED. No controlling mandate is selected.

## Source pins
- v1.0: Documents/Prompts/002_NCVES.md, commit ecbdbd8784aa63882b3ae900c39596fce8a330b3, blob cdd575404e3501025fb6ebb32f206177e1c6e140.
- v2.2: NAGAPLAS-EAX/ncves/NCVES_Architecture_Mandate_v2.2.md, commit aa98dde2e23dda5b1445743da411542540d57934, blob ca403eef0038da3d074d17f020893925d98ba2b2.

## Namespace policy
Use `NCVES-###@mandate-v1.0` and `NCVES-###@mandate-v2.2` as distinct identities. Roadmap phases use `PH-00…PH-13`; roadmap Gates use `ROADMAP-GATE-01…12`. Historical IDs are not rewritten. A mapping requires source mandate, old meaning, new meaning, owner decision, affected artifacts/tests/evidence and independent verification.

## Full 20-component comparison
| Numeric ID | Mandate v1.0 | Mandate v2.2 | Disposition |
| NCVES-001 | System Mission, Scope and Authority Model | Mission, Scope, Actors and Authority | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-002 | System Context and Component Architecture | System Context and Component Architecture | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-003 | Contract Source Registry Specification | Source Registry and Canonical Source Adapter | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-004 | Typed Requirement Registry Specification | Typed Requirement Model and Schema Set | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-005 | Requirement Identity and Revision Lineage | Requirement Identity and Revision Lineage | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-006 | Dependency Graph Specification | Dependency Graph and Conflict Semantics | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-007 | Finding Lifecycle and Dispute Protocol | Finding Lifecycle and Dispute Protocol | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-008 | Verification Engine Architecture | Verification Engine and Ten-Layer Model | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-009 | Formal and Semantic Verification Model | Formal and Semantic Verification Boundaries | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-010 | Cross-Contract Verification Protocol | GitHub Integration and Workflow Security | CONFIRMED SEMANTIC COLLISION |
| NCVES-011 | Engineering and Verification Exchange Protocol | Engineering/Verification Exchange Protocol | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-012 | Independent Audit Integration Protocol | Independent Audit Interface and Independence Model | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-013 | Evidence and Provenance Model | Evidence, Provenance and Freshness Model | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-014 | GitHub CI/CD Integration Specification | Regression and Cross-Source Verification Design | CONFIRMED SEMANTIC COLLISION |
| NCVES-015 | NCVES Self-Verification Specification | NCVES Self-Conformance Test Specification | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-016 | Failure Recovery and Consistency Protocol | Failure Recovery and Consistency Protocol | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-017 | Security, Permissions and Separation of Duties | Security, Permissions and Threat Model | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-018 | NCGS Compatibility and Governance Mapping | EAX Continuity and Archive Integration | CONFIRMED SEMANTIC COLLISION |
| NCVES-019 | Implementation and Migration Roadmap | Implementation and Migration Roadmap | RELATED, NOT ASSUMED EQUIVALENT |
| NCVES-020 | Acceptance Criteria and Verification Test Plan | Bootstrap Acceptance Criteria and Owner Handoff | MATERIAL SCOPE CHANGE |

Confirmed collisions:
- NCVES-010: Cross-Contract Verification Protocol vs GitHub Integration and Workflow Security.
- NCVES-014: GitHub CI/CD Integration Specification vs Regression and Cross-Source Verification Design.
- NCVES-018: NCGS Compatibility and Governance Mapping vs EAX Continuity and Archive Integration.
- NCVES-020: general Acceptance Criteria and Verification Test Plan vs bootstrap-specific Acceptance Criteria and Owner Handoff.

## Gate comparison
| Gate | v1.0 | v2.2 | Disposition |
|---|---|---|---|
| GATE-01 | Source Recovery | Context and Repository Recovery | SEMANTICALLY DIFFERENT |
| GATE-02 | System Definition | System Scope and Authority | SEMANTICALLY DIFFERENT |
| GATE-03 | Architectural Completeness | Architectural Completeness | RELATED |
| GATE-04 | Internal Consistency | Data Model and Schema Quality | SEMANTICALLY DIFFERENT |
| GATE-05 | NCGS Compatibility | Internal Consistency | SEMANTICALLY DIFFERENT |
| GATE-06 | Cross-Contract Compatibility | GitHub and Security Design | SEMANTICALLY DIFFERENT |
| GATE-07 | Verification Design | Verification Design | RELATED |
| GATE-08 | Independent Auditability | Independent Auditability | RELATED |
| GATE-09 | Evidence Integrity | Evidence and EAX Integrity | SEMANTICALLY DIFFERENT |
| GATE-10 | Failure Recovery | Self-Conformance | SEMANTICALLY DIFFERENT |
| GATE-11 | Implementation Readiness | Bootstrap Delivery Readiness | SEMANTICALLY DIFFERENT |
| GATE-12 | Owner Review | Owner Review | RELATED |

## Phase and authority incompatibility
v1.0 provides a research-first path including NCGS compatibility and cross-contract verification. v2.2 Phase A is a bounded bootstrap and defers choosing or substantively analyzing individual contract contents until bootstrap acceptance and explicit owner selection. These sequences are incompatible as active instructions. Neither is silently promoted or superseded.

## Owner decision package: ODR-NCVES-001
Question: Which mandate governs this roadmap and whether NCGS content research may precede v2.2 Phase A acceptance?
- A: v1.0 controls the NCGS research-first roadmap. Benefit: aligns to original NCGS completion goal. Risk: v1.0 may lack v2.2 bootstrap hardening.
- B: v2.2 controls Phase A only, followed by separately approved Phase B. Benefit: preserves Phase-A restrictions. Risk: Phase A cannot analyze individual contract contents.
- C: owner approves a successor mandate with explicit merge and migration. Benefit: one coherent system. Risk: requires full normative review and independent verification.
Recommendation for consideration: C; B is the conservative interim boundary. This is not a decision.
**Status: OWNER DECISION REQUIRED.**
