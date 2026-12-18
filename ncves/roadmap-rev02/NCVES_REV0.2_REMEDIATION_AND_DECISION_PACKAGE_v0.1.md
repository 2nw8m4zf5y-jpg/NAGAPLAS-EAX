# NCVES Rev0.2 Remediation, Namespace and Owner Decision Package v0.1

**Status:** DRAFT / NOT APPROVED / NOT INDEPENDENTLY VERIFIED

## Ten roadmap audit findings
| ID | Severity | Finding | Rev0.2 disposition | Status |
|---|---|---|---|---|
| NCVES-RM-AUD-001 | HIGH | Phase/Gate contracts lack objective entry/exit oracles | Added phase/Gate contracts with entry, outputs, tests, PASS/FAIL/BLOCKED, recovery and exit. | IMPLEMENTED_NOT_VERIFIED |
| NCVES-RM-AUD-002 | HIGH | NCGS matrix not clause-/obligation-complete | Added 138 source-line candidates; semantic atomization and mapping adjudication remain open. | PARTIALLY REMEDIATED / NOT INDEPENDENTLY VERIFIED |
| NCVES-RM-AUD-003 | HIGH | Mandate v1.0/v2.2 identifier and scope collision | Separated versioned namespaces, 20 components and 12 Gates; no controlling mandate selected. | OWNER DECISION REQUIRED |
| NCVES-RM-AUD-004 | MEDIUM | Dependency cycles omit non-strict prerequisite alternative | Added typed dependency classes and three mandatory cycle scenarios. | IMPLEMENTED_NOT_VERIFIED |
| NCVES-RM-AUD-005 | MEDIUM | Source baseline omits immutable commit pins | Added exact source pins; unavailable retrieval timestamps are not invented. | IMPLEMENTED_NOT_VERIFIED |
| NCVES-RM-AUD-006 | MEDIUM | EAX blockers not bound into roadmap baseline | Added exact EAX reports, findings, Gate 9 and catalog statuses; prior findings remain REPORTED. | IMPLEMENTED_NOT_VERIFIED |
| NCVES-RM-AUD-007 | MEDIUM | Component-to-phase deliverable lists inconsistent | Added versioned identity and phase/Gate/test mapping skeleton; detailed per-component I/O/interface/dependency specifications remain outstanding. | PARTIALLY REMEDIATED / NOT INDEPENDENTLY VERIFIED |
| NCVES-RM-AUD-008 | MEDIUM | Gate/AC evidence lacks test IDs and oracles | Added finite 246-test register. | IMPLEMENTED_NOT_VERIFIED |
| NCVES-RM-AUD-009 | MEDIUM | Canonical-home wording exceeds current authority | Changed wording to proposed location pending owner approval and merge. | IMPLEMENTED_NOT_VERIFIED |
| NCVES-RM-AUD-010 | MEDIUM | AC-018 later-revision path underspecified | Added revision-specific decision branch; §24.10 exception not reused; sequence remains owner-decision blocked if ambiguous. | OWNER DECISION REQUIRED |

No finding closes from a text edit alone. HIGH findings require exact-SHA independent verification. Findings 003 and 010 remain owner-decision blocked.

## Mandate namespaces
v1.0 blob: cdd575404e3501025fb6ebb32f206177e1c6e140. v2.2 blob: ca403eef0038da3d074d17f020893925d98ba2b2. Both PROPOSED / NOT APPROVED.

| v1.0 ID and meaning | v2.2 ID and meaning |
|---|---|
| NCVES-001@v1.0 — System Mission, Scope and Authority Model | NCVES-001@v2.2 — Mission, Scope, Actors and Authority |
| NCVES-002@v1.0 — System Context and Component Architecture | NCVES-002@v2.2 — System Context and Component Architecture |
| NCVES-003@v1.0 — Contract Source Registry Specification | NCVES-003@v2.2 — Source Registry and Canonical Source Adapter |
| NCVES-004@v1.0 — Typed Requirement Registry Specification | NCVES-004@v2.2 — Typed Requirement Model and Schema Set |
| NCVES-005@v1.0 — Requirement Identity and Revision Lineage | NCVES-005@v2.2 — Requirement Identity and Revision Lineage |
| NCVES-006@v1.0 — Dependency Graph Specification | NCVES-006@v2.2 — Dependency Graph and Conflict Semantics |
| NCVES-007@v1.0 — Finding Lifecycle and Dispute Protocol | NCVES-007@v2.2 — Finding Lifecycle and Dispute Protocol |
| NCVES-008@v1.0 — Verification Engine Architecture | NCVES-008@v2.2 — Verification Engine and Ten-Layer Model |
| NCVES-009@v1.0 — Formal and Semantic Verification Model | NCVES-009@v2.2 — Formal and Semantic Verification Boundaries |
| NCVES-010@v1.0 — Cross-Contract Verification Protocol | NCVES-010@v2.2 — GitHub Integration and Workflow Security |
| NCVES-011@v1.0 — Engineering and Verification Exchange Protocol | NCVES-011@v2.2 — Engineering/Verification Exchange Protocol |
| NCVES-012@v1.0 — Independent Audit Integration Protocol | NCVES-012@v2.2 — Independent Audit Interface and Independence Model |
| NCVES-013@v1.0 — Evidence and Provenance Model | NCVES-013@v2.2 — Evidence, Provenance and Freshness Model |
| NCVES-014@v1.0 — GitHub CI/CD Integration Specification | NCVES-014@v2.2 — Regression and Cross-Source Verification Design |
| NCVES-015@v1.0 — NCVES Self-Verification Specification | NCVES-015@v2.2 — NCVES Self-Conformance Test Specification |
| NCVES-016@v1.0 — Failure Recovery and Consistency Protocol | NCVES-016@v2.2 — Failure Recovery and Consistency Protocol |
| NCVES-017@v1.0 — Security, Permissions and Separation of Duties | NCVES-017@v2.2 — Security, Permissions and Threat Model |
| NCVES-018@v1.0 — NCGS Compatibility and Governance Mapping | NCVES-018@v2.2 — EAX Continuity and Archive Integration |
| NCVES-019@v1.0 — Implementation and Migration Roadmap | NCVES-019@v2.2 — Implementation and Migration Roadmap |
| NCVES-020@v1.0 — Acceptance Criteria and Verification Test Plan | NCVES-020@v2.2 — Bootstrap Acceptance Criteria and Owner Handoff |

Confirmed collisions: NCVES-010, NCVES-014, NCVES-018. NCVES-020 materially changes scope. Gate 9 differs (Evidence Integrity vs Evidence and EAX Integrity); Gate 10 differs (Failure Recovery vs Self-Conformance). Historical IDs remain unchanged; new refs must be version-qualified.

v1.0 proposes bounded Research Mode before normative upgrade. v2.2 Phase A prohibits choosing/substantively analyzing individual contracts; Phase B starts only after bootstrap acceptance and explicit owner selection. These operating sequences conflict. The present correction task authorizes roadmap preparation only, not Research Mode activation or Phase B.

## Owner decisions
- ODR-NCVES-001: select v1.0, v2.2, or approve a successor mandate. OWNER DECISION REQUIRED.
- ODR-NCVES-002: establish AC-018 sequence for NCGS Rev0.3.2+ or amend NCGS. Do not reuse §24.10's one-time Rev0.2.0 exception. OWNER DECISION REQUIRED.
- ODR-NCVES-003: accept the proposed roadmap folder only through owner approval and merge of PR #8. PENDING OWNER.
- ODR-NCVES-004: separately authorize any bounded Research Mode, including scope, branch limits, permissions, expiry and revocation. NOT AUTHORIZED.

## EAX blockers
F-NCVES-PERSIST-007 HIGH/OPEN/REPORTED; F-NCVES-PERSIST-008 HIGH/OPEN/REPORTED; AUD-TEST-001 REPORTED/NOT CLOSED; Gate 9@v2.2 BLOCKED/NOT PASSED. Prior reports remain historical evidence and are not re-proven by this roadmap task.
