# NAGAPLAS NCVES Contract Roadmap Rev0.3

**Document ID:** NAGAPLAS-NCVES-RM-001  
**Revision:** 0.3  
**Class:** Non-normative engineering roadmap  
**Status:** DRAFT / NOT APPROVED  
**Normative effect:** NONE  
**Owner acceptance:** NOT GRANTED  
**Independent audit:** Rev0.2 audit v1.0 completed; Rev0.3 candidate audit pending  
**Proposed canonical location pending owner approval and merge:** `Documents/дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.3.md`
**Predecessor:** Rev0.2, Documents commit `e016c4923b16b19e846d21858c8e5036fd332ffd`, blob `a79866f5957abde0403c0044ffb5f7b8233fb0f2`

## 0. Authority

This document is a non-normative engineering roadmap candidate. It does not approve NCGS, NCVES, a successor mandate, or any contract lifecycle state. Normative effect: NONE. Owner acceptance: NOT GRANTED.

Rev0.2 remains preserved unchanged as the historical audited predecessor. This Rev0.3 candidate corrects the specific findings in the NCVES Rev0.2 Full Independent Roadmap Audit v1.0. It is DRAFT / NOT APPROVED and must receive one bounded independent audit before owner review.

The owner decisions are already recorded and must be represented exactly:

- ODR-NCVES-001: OPTION C, successor mandate plus one narrow research bridge. Mandate v1.0 remains historical lineage. Mandate v2.2 remains the bootstrap/security/role-separation baseline. This does not approve a complete successor mandate or select every v2.2 component as the final NCVES architecture. General Phase B remains CLOSED.
- ODR-NCVES-002: OPTION C. Do not invent or transfer the Rev0.2.0-only AC-018 exception. AC-018 remains BLOCKED until the sequencing is unambiguous through source evidence or a controlled NCGS amendment.
- ODR-NCVES-003: Documents/дорожные карты контрактов/ is approved as the target canonical folder. It is not canonical on main until the relevant PR is merged through owner-controlled review.
- ODR-NCVES-004: one bounded, non-normative Research Mode pilot is authorized for NCGS Rev0.3.2 only, pinned to the exact source commit/blob, with derived research artifacts confined to the authorized EAX research scope and subject to the recorded expiry and stop conditions.
- ODR-NCVES-005: Normative Mode is deferred and OFF. A separate explicit owner approval for exact revisions and scope remains mandatory.

This roadmap does not expand any ODR decision. It does not authorize general Phase B, selection or research of other contracts, NCGS source modification, AC-018 resolution, Normative Mode, merge, release or owner acceptance.

The Rev0.3 candidate is prepared on the existing Documents roadmap working branch associated with PR #8. Its proposed location remains non-canonical until owner approval and merge.

## 1. Source baseline
See EAX `ncves/roadmap-rev02/NCVES_RM_SOURCE_BASELINE_v0.3.json` (point-in-time source/PR baseline).
- NCGS Rev0.3.2: Documents main `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- Mandate v1.0: Documents main `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `cdd575404e3501025fb6ebb32f206177e1c6e140`.
- Mandate v2.2: EAX `research/ncves-bootstrap` at `aa98dde2e23dda5b1445743da411542540d57934`, blob `ca403eef0038da3d074d17f020893925d98ba2b2`.
- Rev0.1: Documents branch `roadmaps/contract-roadmaps-bootstrap-20261217`, commit `4b31f6ac68ace5670d7766883849a557c64b19f3`, blob `57ac3a1b873e8aff555ae500aa503398c8b1dc51`.
- Roadmap audit v1.0: EAX research branch `aa98dde2e23dda5b1445743da411542540d57934`, blob `dbd076dd15215aa0b0efd5c434ae1be32c0c7970`.
PR #8 is OPEN/DRAFT/NOT MERGED; its source baseline capture records the exact pre-update PR head and Rev0.2 blob. PR #162 is OPEN/DRAFT/NOT MERGED; its recorded base `ef9ae7f8a6e13702394ac4b6df86fe68ac70457d` differs from live `research/ncves-bootstrap` HEAD `aa98dde2e23dda5b1445743da411542540d57934`. PR #163 is OPEN/DRAFT/NOT MERGED against `research/ncves-bootstrap`. These observations are captured in the EAX source baseline; no PR rebase/retarget is performed. NCGS approval and activation remain UNKNOWN / NOT VERIFIED because lifecycle state must come from external validated metadata and append-only events under §§27–29.

## 2. Mandate version and namespace governance
See EAX `NCVES_MANDATE_NAMESPACE_RECONCILIATION_v0.1.md`. New identifiers must be version-qualified: `NCVES-###@mandate-v1.0` or `NCVES-###@mandate-v2.2`. Roadmap phases `PH-00…PH-13` and roadmap Gates `ROADMAP-GATE-01…12` are separate namespaces.
Confirmed collisions: NCVES-010 (cross-contract verification vs GitHub integration/security), NCVES-014 (GitHub CI/CD vs regression/cross-source verification), NCVES-018 (NCGS compatibility vs EAX continuity). NCVES-020 also materially changes scope. Gate 9 and Gate 10 differ. No historical ID is rewritten. ODR-NCVES-001 is DECIDED / RECORDED: v1.0 remains historical lineage; v2.2 remains the bootstrap/security/role-separation baseline; only the narrow NCGS Rev0.3.2 research bridge is permitted. General Phase B remains CLOSED. The full successor mandate and final active component mapping are not thereby approved.

## 3. NCGS clause traceability
See EAX `NCVES_NCGS_CLAUSE_TRACEABILITY_v0.1.json`. It contains 138 source-line candidates with normative modal language, exact line locators and exact source text from NCGS Rev0.3.2, plus explicit coverage targets for all 10 CG principles, all 22 NCGS acceptance criteria, 85 section/subsection headings and 27 amendment subsection headings. The 138 line candidates are preserved as a historical extraction inventory. Rev0.3 adds NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION.json, which gives every candidate an explicit disposition and engineering semantic decomposition against the exact pinned source. A line candidate is not automatically one requirement. Lead-ins, headings and table fragments are not counted as completed atoms. Compound provisions are split only where independent obligations can be distinguished without changing meaning. All engineering atomization remains PENDING INDEPENDENT AUDITOR REVIEW; no record is represented as independently verified. Every candidate must be atomized, linked to one or more stable requirement IDs, or given a precise context-only/ambiguous disposition with source context. NOT APPLICABLE requires a source-supported rationale.
CG-09 is mapped to product integrity and avoidance of a second source of truth for canonical project geometry/domain state where an approved architecture contract assigns authority to C++20 Core. CG-10 is mapped to proportional decomposition, not document-count targets. Gate 5 remains BLOCKED until semantic review and owner-scope resolution.

## 4. Component-to-phase-to-Gate-to-deliverable-to-test mapping
See EAX `NCVES_COMPONENT_SPECIFICATION_v0.1.md` for detailed purpose, inputs, outputs, interfaces, dependencies, phase, Gate, test, verification, evidence and completion criteria for all 20 versioned components. See `NCVES_MANDATE_NAMESPACE_RECONCILIATION_v0.1.md` for the full v1.0/v2.2 meaning comparison and Gate namespace. Same numeric IDs are not presumed equivalent.

| v1.0 component | v1.0 meaning | v1.0 phase mapping | Gate mapping | v2.2 meaning |
|---|---|---|---|---|
| NCVES-001@v1.0 | System Mission, Scope and Authority Model | See component register | See component register | Mission, Scope, Actors and Authority |
| NCVES-002@v1.0 | System Context and Component Architecture | See component register | See component register | System Context and Component Architecture |
| NCVES-003@v1.0 | Contract Source Registry Specification | See component register | See component register | Source Registry and Canonical Source Adapter |
| NCVES-004@v1.0 | Typed Requirement Registry Specification | See component register | See component register | Typed Requirement Model and Schema Set |
| NCVES-005@v1.0 | Requirement Identity and Revision Lineage | See component register | See component register | Requirement Identity and Revision Lineage |
| NCVES-006@v1.0 | Dependency Graph Specification | See component register | See component register | Dependency Graph and Conflict Semantics |
| NCVES-007@v1.0 | Finding Lifecycle and Dispute Protocol | See component register | See component register | Finding Lifecycle and Dispute Protocol |
| NCVES-008@v1.0 | Verification Engine Architecture | See component register | See component register | Verification Engine and Ten-Layer Model |
| NCVES-009@v1.0 | Formal and Semantic Verification Model | See component register | See component register | Formal and Semantic Verification Boundaries |
| NCVES-010@v1.0 | Cross-Contract Verification Protocol | See component register | See component register | GitHub Integration and Workflow Security |
| NCVES-011@v1.0 | Engineering and Verification Exchange Protocol | See component register | See component register | Engineering/Verification Exchange Protocol |
| NCVES-012@v1.0 | Independent Audit Integration Protocol | See component register | See component register | Independent Audit Interface and Independence Model |
| NCVES-013@v1.0 | Evidence and Provenance Model | See component register | See component register | Evidence, Provenance and Freshness Model |
| NCVES-014@v1.0 | GitHub CI/CD Integration Specification | See component register | See component register | Regression and Cross-Source Verification Design |
| NCVES-015@v1.0 | NCVES Self-Verification Specification | See component register | See component register | NCVES Self-Conformance Test Specification |
| NCVES-016@v1.0 | Failure Recovery and Consistency Protocol | See component register | See component register | Failure Recovery and Consistency Protocol |
| NCVES-017@v1.0 | Security, Permissions and Separation of Duties | See component register | See component register | Security, Permissions and Threat Model |
| NCVES-018@v1.0 | NCGS Compatibility and Governance Mapping | See component register | See component register | EAX Continuity and Archive Integration |
| NCVES-019@v1.0 | Implementation and Migration Roadmap | See component register | See component register | Implementation and Migration Roadmap |
| NCVES-020@v1.0 | Acceptance Criteria and Verification Test Plan | See component register | See component register | Bootstrap Acceptance Criteria and Owner Handoff |

Each component must have purpose, inputs, outputs, interfaces, dependencies, owning/supporting phases, Gate, tests, evidence, verification method, failure behavior and measurable completion criteria. ODR-NCVES-001 is decided, but no complete successor mandate or blanket active component mapping is approved. Historical v1.0 and baseline v2.2 component identities remain separately version-qualified; roadmap-local requirements must not be forced into either mandate namespace.

## 5. Dependency semantics
Each edge records relation ID, source/target node and revision, relation type, dependency class, strict_prerequisite flag, owner, rationale, source locator, exit condition, decision record and test ID. Classes: strict prerequisite, non-strict prerequisite, informational, conditional and staged/bootstrap.
- Strict hard-prerequisite cycle: BLOCKED and reported as a strongly connected component; no edge deletion.
- Staged/bootstrap cycle: permitted only with explicit owner-approved staging plan and test evidence.
- Owner-justified non-strict edge: permitted only with exact semantics, rationale, authority and review.
A cycle is not automatically a defect. Arbitrary topological sorting must not conceal a cycle. This follows NCGS §6 and §24.2.

## 6. Phase 0–13 execution contracts
The controlling detailed specification is EAX `NCVES_PHASE_GATE_ACCEPTANCE_SPEC_v0.2.md`. It defines separate scope, purpose, activities, inputs/outputs, dependencies, role, independent review, test identity, evidence, PASS/FAIL/BLOCKED, recovery, exit and owner-decision conditions for each phase:
- PH-00 Source recovery and authorization.
- PH-01 Identity, scope, authority and namespace.
- PH-02 Source and typed requirement registry.
- PH-03 Contract taxonomy and dependency graph.
- PH-04 Authority, precedence and conflict workflow.
- PH-05 Lifecycle, metadata and append-only events.
- PH-06 Evidence, provenance, freshness, security and revocation.
- PH-07 Verification engine and independent oracle.
- PH-08 Change control, versioning, baselines and exceptions.
- PH-09 Repository, CI/CD, EAX continuity and recovery.
- PH-10 NCGS conformance and cross-contract pilot.
- PH-11 NCGS acceptance and independent review.
- PH-12 Normative NCVES upgrade.
- PH-13 Controlled operation and drift governance.

Every phase requires exact source baseline and predecessor evidence. Strict dependencies must PASS; a non-strict or staged/bootstrap path requires a typed, source-supported, authorized decision. A phase or Gate may receive PASS only when its mandatory tests satisfy their acceptance criteria with retained evidence. A mission may nevertheless close with explicit NOT EXECUTED, NOT EXECUTABLE IN CURRENT ENVIRONMENT, BLOCKED, UNKNOWN or FAIL dispositions where the environment or an external prerequisite prevents completion; such closure does not promote the affected phase or Gate to PASS. Blocked work is scoped to the affected node and its true dependants. Independent authorized work continues. File existence is not an acceptance oracle.

## 7. Gate 1–12 acceptance specifications
The same EAX specification defines each Gate's own purpose, mapped phases, entry criteria, required inputs, exact mandatory test ID, acceptance oracle, expected result, PASS/FAIL/BLOCKED criteria, evidence package, independent audit, owner decision and exit:
1. ROADMAP-GATE-01 Source Recovery.
2. ROADMAP-GATE-02 System Definition.
3. ROADMAP-GATE-03 Architectural Completeness.
4. ROADMAP-GATE-04 Internal Consistency.
5. ROADMAP-GATE-05 NCGS Compatibility.
6. ROADMAP-GATE-06 Cross-Contract Compatibility.
7. ROADMAP-GATE-07 Verification Design.
8. ROADMAP-GATE-08 Independent Auditability.
9. ROADMAP-GATE-09 Evidence Integrity.
10. ROADMAP-GATE-10 Failure Recovery.
11. ROADMAP-GATE-11 Implementation Readiness.
12. ROADMAP-GATE-12 Owner Review.

Roadmap Gate IDs are distinct from mandate-specific Gate IDs. Gate 9 remains BLOCKED while F-NCVES-PERSIST-007, F-NCVES-PERSIST-008 or AUD-TEST-001 remain unresolved or while persistence evidence lacks independent verification. Gate 12 cannot pass without explicit owner acceptance for the exact revision and SHA.

## 8. Finite Master Audit/Test Register

The Rev0.2 register remains immutable historical evidence: NCVES_MASTER_AUDIT_TEST_REGISTER_v0.2.json (blob 126f535c879f5fc35f98adf71b0184091ace4436). Its 246 stable test IDs are preserved in the Rev0.3 successor register. Rev0.2's stale internal identity, source baselines and unresolved component placeholders are not reused as current truth.

Rev0.3 register: NCVES_REV03_MASTER_TEST_REGISTER.json.

The successor register:
- retains all 246 prior test IDs without renumbering;
- uses register identity NCVES_REV03_MASTER_TEST_REGISTER, schema version 0.3;
- binds every test to exact source IDs, paths, revisions, commits and blob SHAs;
- replaces generic source-revision labels with explicit source bindings;
- adds per-test observation method, oracle author/source, assumptions, independence boundary, common-mode dependencies, evidence identity and objective PASS/FAIL criteria;
- preserves the existing execution status NOT EXECUTED for all unrun tests;
- replaces UNRESOLVED-MANDATE-NAMESPACE placeholders with explicit roadmap-local traceability mappings where no mandate component can legitimately be assigned; mandate component references remain version-qualified and marked historical/proposed, not active;
- adds four governance-control tests for register freeze/change control, finite mission closure, blocked-work isolation and owner-decision/mode boundaries.

The Rev0.3 register contains 250 tests: 246 retained IDs plus four new governance tests. It is frozen for this candidate's final evaluation. No test is PASS merely because it is specified. At the time of authoring, all 250 tests are NOT EXECUTED. Static document validation is reported separately and is not a test result for NCVES runtime behavior or NCGS conformance.

All post-freeze additions require a Change Request under §18. The register's freeze is a scope-control mechanism, not a claim that every test has passed.

## 9. Independent oracle and audit

Each mandatory test record must identify:
- exact source identity and source locator;
- requirement and acceptance-criterion IDs;
- test author and intended independent oracle role;
- oracle source and derivation;
- assumptions and preconditions;
- observation method and environment;
- objective expected result and PASS/FAIL criteria;
- evidence identity and immutable artifact references;
- independence boundary and common-mode dependencies;
- counterexamples and known limitations;
- execution, observation and independent-verification statuses as separate fields.

The Engineering Assistant may specify tests and execute authorized deterministic checks. It MUST NOT mark its own work independently verified. A second invocation of the same parser, model, validator, fixture generator or expected-value derivation is not independent merely because it is a separate run. Where independence cannot be established, record NOT ESTABLISHED.

The Rev0.3 register uses the following distinct states: TEST SPECIFICATION COMPLETE, TEST READY FOR EXECUTION, TEST EXECUTED, TEST RESULT OBSERVED, TEST RESULT INDEPENDENTLY VERIFIED. Unrun tests remain NOT EXECUTED. A successful static authoring check does not prove semantic completeness, runtime correctness or NCGS conformance.

## 10. EAX evidence intake
See EAX `NCVES_EAX_EVIDENCE_INTAKE_REGISTER_v0.1.json` and `NCVES_RM_AUDIT_FINDINGS_REMEDIATION_REGISTER_v0.1.md`. Preserve as REPORTED/OPEN: F-NCVES-PERSIST-007 HIGH OPEN; F-NCVES-PERSIST-008 HIGH OPEN; AUD-TEST-001 REPORTED/NOT CLOSED; Gate 9@v2.2 BLOCKED/NOT PASSED. CI Run #103 reported 108/108 PASS at PR #162 head but does not prove host/power-loss durability, multi-host operation or Gate 9 acceptance. These implementation findings are not re-proven by this roadmap task.

## 11. Research Mode and Normative Mode

### 11.1 Limited Research Mode pilot

ODR-NCVES-004 authorizes one bounded, non-normative research pilot for NCGS Rev0.3.2 only.

Exact source:
- Repository: 2nw8m4zf5y-jpg/Documents
- Path: contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md
- Commit: ecbdbd8784aa63882b3ae900c39596fce8a330b3
- Blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d

The source is read-only. Permitted research outputs are confined to the authorized EAX research directory and branch recorded in NCVES_RESEARCH_MODE_AUTHORIZATION_v0.1.md. The authorization expires at 2027-01-16T23:59:59Z and remains subject to its stop conditions.

The pilot permits bounded source inspection, semantic research, traceability, lifecycle/authority/dependency analysis, AC-018 investigation, test specification and evidence capture. Derived findings remain non-normative. Proposed findings do not become approved requirements. This authorization does not permit research into other contracts or general Phase B.

### 11.2 Normative Mode

Normative Mode remains OFF and unauthorized. It requires exact NCGS revision/spec_hash, valid external lifecycle records proving the required lifecycle state, completed compatibility and affected tests, independent review, and separate explicit owner approval for the exact NCVES revision and scope.

Research Mode activity, PR state, commits, CI, generated artifacts or assistant statements cannot activate Normative Mode or establish NCGS APPROVED/ACTIVE.

## 12. AC-018 revision-specific execution model

ODR-NCVES-002 is DECIDED / OPTION C. The technical gate remains BLOCKED.

The exact pinned NCGS Rev0.3.2 source does not unambiguously establish whether AC-018 must pass before APPROVED or operates as a post-approval/pre-activation gate. §§24.3 and 24.6 support a possible post-approval manifest; §19 and the explicit Rev0.2.0-only exception in §24.10 prevent treating that sequence as a general rule. §24.10 must not be transferred to Rev0.3.2 or later revisions.

The AC-018 analysis and controlled amendment proposal remain non-normative research artifacts. No NCGS source text is modified by this roadmap. No baseline manifest is generated or claimed valid. AC-018 remains NOT EXECUTED / BLOCKED. NCGS lifecycle approval and activation remain UNKNOWN / NOT VERIFIED.

PH-11 and the relevant Normative Mode Gates remain blocked until the exact sequencing is resolved through source evidence or a controlled NCGS amendment approved by the owner and validated through its governance process. The limited research pilot may continue only within ODR-004's precise scope; this blocker does not suspend unrelated roadmap correction or other authorized non-normative work.

## 13. Source drift and transitive impact
On source drift, identify changed clauses/obligations, affected components/interfaces, transitive phases/Gates/tests, stale evidence and required retests. Preserve old evidence and append new records. Source change never silently updates baseline.

## 14. Objective completion and finite mission closure criteria

A roadmap mission is complete when its predeclared scope has been examined, the frozen Master Test Register has a truthful disposition for every test, evidence is indexed, material findings have explicit dispositions, owner decisions are identified, and a final verdict and handoff are persisted or the persistence limitation is reported.

Mission closure is separate from phase/Gate PASS:
- A phase or Gate receives PASS only when its mandatory acceptance criteria are evidenced.
- A mission may close with NOT EXECUTED, NOT EXECUTABLE IN CURRENT ENVIRONMENT, BLOCKED, UNKNOWN or FAIL results if the exact limitation, impact and affected scope are recorded.
- A closed mission with unresolved mandatory criteria is not a passed phase/Gate and does not establish roadmap approval.
- A blocker suspends only work that depends on the missing prerequisite. Independent authorized work continues.
- No automatic successor mission or repeated audit is opened.
- Reopen a closed check only on new source evidence, a changed source SHA, a failed acceptance condition or an approved Change Request.

Rev0.3 is ENGINEERING READY FOR INDEPENDENT AUDIT only when the required candidate artifacts are validated and read back, all source candidates have dispositions, all mandatory roadmap requirements have traceability paths or justified exceptions, the test register is frozen, ODR states are accurate, AC-018 safeguards remain intact, and the exact candidate SHA is handed to the Auditor. Engineering readiness is not independent verification, owner approval or canonical status.

## 15. Supporting registers and Rev0.3 candidate artifacts

The EAX engineering package for this candidate contains:
- NCVES_REV03_CHANGELOG.md
- NCVES_REV03_AUDIT_FINDING_TRACEABILITY.md
- NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION.json
- NCVES_REV03_MASTER_TEST_REGISTER.json
- NCVES_REV03_VALIDATION_REPORT.md
- NCVES_REV03_EVIDENCE_INDEX.md
- NCVES_REV03_ENGINEERING_HANDOFF.md

The Rev0.2 audit report, findings register, frozen 63-test audit register, evidence index and handoff remain immutable historical audit artifacts. The old 246-test register and 138-line traceability inventory also remain preserved. Rev0.3 artifacts supersede neither historical evidence nor NCGS source text.

The candidate's validation report must distinguish JSON/schema/structural checks, semantic engineering review, test execution and independent audit. A successful authoring/read-back check is not NCGS conformance and does not close the Auditor's findings.

## 16. Risk and blocker register

- AUD-001 HIGH: Rev0.3 corrects stale ODR/Research Mode state. Status: ENGINEERING CORRECTION IMPLEMENTED IN CANDIDATE / INDEPENDENT VERIFICATION PENDING.
- AUD-002 HIGH: Rev0.3 provides a successor 250-test register with exact source bindings, resolved roadmap-local mappings and objective oracle metadata. Status: ENGINEERING CORRECTION IMPLEMENTED IN CANDIDATE / INDEPENDENT VERIFICATION PENDING.
- AUD-003 HIGH: Rev0.3 provides semantic atomization/disposition for all 138 source-line candidates against the exact NCGS Rev0.3.2 pin. Status: ENGINEERING ATOMIZATION PREPARED / INDEPENDENT SEMANTIC REVIEW PENDING.
- AUD-004 MEDIUM: frozen-register and Change Request governance defined in §§8 and 18.
- AUD-005 MEDIUM: per-test oracle and observation metadata defined in §9 and the Rev0.3 register.
- AUD-006 MEDIUM: blocked-work isolation defined in §§5, 6 and 19.
- AUD-007 MEDIUM: new validation is bound to the exact Rev0.3 candidate and companion artifact SHAs; Rev0.2 validation v0.3 remains historical.
- AUD-008 MEDIUM: NCGS §27 external metadata/event records are absent from the exact pinned tree. This remains an external NCGS lifecycle prerequisite, not a reason to rewrite the roadmap or block the limited non-normative pilot. AC-018 remains BLOCKED.
- NCGS approval/ACTIVE state: UNKNOWN / NOT VERIFIED.
- Normative Mode: OFF.
- Documents PR #8 and EAX PR #163: OPEN/DRAFT/NOT MERGED at the last verified baseline; live state must be rechecked at delivery.
- Canonical roadmap folder: approved target only; not canonical on main until owner-controlled merge.

## 17. Revision history
| Revision | Date | Change | Status |
|---|---|---|---|
| 0.1 | 2026-12-17 | Initial roadmap based on v1.0 and NCGS Rev0.3.2 | DRAFT / NOT APPROVED |
| 0.2 | 2026-12-17 | Added exact source pins, versioned namespace reconciliation, detailed component and phase/Gate specifications, 246 finite test definitions, clause candidate matrix, EAX evidence intake, owner decisions and corrected proposed canonical location | DRAFT / NOT APPROVED |
| 0.3 | 2026-12-17 | Corrected ODR and Research Mode state; added semantic disposition/atomization of 138 NCGS line candidates; replaced stale 246-test register metadata with a 250-test frozen successor; added per-test oracle/observation metadata, finite Change Request and mission-closure controls, blocked-work isolation, and current evidence/handoff requirements | DRAFT / NOT APPROVED |

**Normative effect NONE. Owner acceptance NOT GRANTED. Independent audit NOT EXECUTED.**


## 18. Frozen Master Test Register and post-freeze Change Requests

The Master Test Register is frozen before final evaluation of a mission. Freeze records the register ID, revision, exact definition blob SHA, source baseline, test count and freeze date. Test execution results may be appended to a separate results record without changing the frozen test definitions.

After freeze, a test may be added, removed, split, merged or materially changed only through a Change Request containing:
1. unique Change Request ID;
2. discovery evidence and reason;
3. affected requirement, source, test, phase and Gate IDs;
4. explanation why the frozen register is insufficient;
5. impact on previous execution results and evidence;
6. proposed exact register diff;
7. authorized decision and accept/reject outcome;
8. new register revision and new freeze identity if accepted.

No test is added merely to increase confidence or prolong an audit. Rejected Change Requests remain recorded. Existing test IDs are not silently reused or renumbered. A change to a frozen test invalidates only affected results according to documented impact analysis; unrelated results remain intact.

## 19. Blocked-work isolation and finite remediation

When a test or prerequisite is BLOCKED, identify the exact missing source, permission, tool, environment, owner decision or upstream result. Compute the affected scope from explicit typed dependencies: the blocked test, its dependent requirements, and phases/Gates that require it.

Do not automatically block unrelated work. Continue every independent authorized check that does not consume the missing prerequisite. Do not bypass or weaken the affected Gate.

Each remediation cycle has a finite budget declared before execution. Preserve the original failure, reproduce where possible, classify the cause, apply the smallest authorized correction, and rerun the failed test plus relevant regressions. If the same correction fails without new diagnostic evidence, stop repeating it and record the unresolved cause.

A mission can close with a blocked item when the exact blocker, affected scope, evidence, owner decision dependency and next bounded action are recorded. The affected phase/Gate remains BLOCKED; mission closure does not imply PASS.

## 20. NCGS semantic atomization and source traceability

The 138 source-line candidates in the Rev0.2 extraction are candidate locators, not a count of normative requirements. Rev0.3 records a disposition for every candidate as one of:
- ATOMIC_REQUIREMENT;
- COMPOUND_REQUIREMENT_SPLIT;
- CONTEXT_ONLY_LEAD_IN;
- TABLE_OR_ENUMERATION_FRAGMENT;
- INFORMATIVE_OR_NONREQUIREMENT;
- AMBIGUOUS_REVIEW_REQUIRED.

Every accepted atom receives a stable NCGS-REQ-#### identifier and retains the exact NCGS source path, commit, blob, clause, line and excerpt. Each atom records actor, modal strength, action, object/scope, conditions, exceptions, applicability, related NCVES roadmap requirement, acceptance criterion, phase/Gate, test and evidence requirement. Fields that cannot be reliably derived from the source remain UNKNOWN or AMBIGUOUS; they are not filled by guesswork.

Every one of the 138 source candidates must have a disposition. Context-only fragments link to the full adjacent source provision and are not counted as completed requirement atoms. Compound clauses are split only where the obligations have distinct actors, actions, conditions or independently testable outcomes. A single sentence may produce multiple atoms; several sentences may remain one atom if they define one indivisible guard or outcome.

Engineering atomization is a derived research artifact and remains non-normative. Independent semantic review is a separate Auditor responsibility. Until that review is complete, atomization status is ENGINEERING_ATOMIZED_PENDING_INDEPENDENT_AUDIT.

## 21. State vocabulary and owner authority

Use evidence states consistently:
- PROVEN: logically established from explicit premises or valid proof.
- VERIFIED: independently checked against an identified source/artifact/procedure.
- OBSERVED: directly seen in the current environment.
- REPORTED: stated by a tool, CI, owner or previous report but not independently checked.
- INFERRED: follows from stated evidence and assumptions.
- UNKNOWN: evidence unavailable or insufficient.
- NOT EXECUTED: test was not run.
- NOT EXECUTABLE IN CURRENT ENVIRONMENT: required capability is absent in the available environment.
- BLOCKED: a specific prerequisite prevents execution or transition.
- PROPOSED: not approved or normative.

Only the owner may approve this roadmap, select or amend owner-controlled decisions, approve a normative contract, activate Normative Mode, merge the canonical roadmap PR, or accept a delivered product result. Engineering readiness, a green check, a commit, a PR, or an Auditor report cannot substitute for owner approval.
