# NCVES Rev0.3.3 — Final Bounded Evidence Review

**Mission ID:** NCVES-REV03-INDEPENDENT-VERIFICATION-AND-CLOSURE-002  
**Mode:** READ-ONLY / INDEPENDENT / EVIDENCE-DRIVEN  
**Execution:** FINITE / NO RESEARCH RESET / NO SUCCESSOR AUDIT LOOP  
**Review date:** 2026-12-17  
**Final verdict:** **BLOCKED**  
**Normative effect:** NONE

## 1. Executive verdict

The bounded review establishes CI #14 evidence and artifact integrity, confirms the four strict GOV failures, and confirms that the 250-row readiness matrix is an Engineering-provisional disposition rather than an Auditor verdict.

The review does not establish phase/Gate PASS, functional conformance, NCGS semantic conformance, owner acceptance, or Normative Mode activation.

- CI run #14: FAILURE, exact tested SHA ca2123afe4815ec556e1de90788b91bbe6574758.
- ZIP SHA-256 and all four member SHA-256 values: VERIFIED.
- Regression tests: 18/18 PASS.
- Strict preflight: 246 PASS / 4 FAIL; failures exactly GOV-001…GOV-004.
- Functional execution: 0/250; independent functional verification: 0/250.
- Locator identity/range/section: 17/17; semantic support: 0/17 independently verified by CI. This audit finds only partial semantic support for each claim.
- Auditor packet: 250/250 navigation excerpts; all 250 records retain source bindings.
- NCGS extraction inventory: 138 source candidates / 283 generated atoms. No candidate receives independent semantic PASS.
- DEP-01 category B is not defensible; recommend category E (owner decision required).
- 34 owner-decision evidence records remain without owner decisions.
- AC-018 remains BLOCKED / AMBIGUOUS; ODR-NCVES-002 remains BLOCKED; Normative Mode remains OFF.

## 2. Exact live baselines

| Object | Live observed identity/state |
|---|---|
| EAX repository | 2nw8m4zf5y-jpg/NAGAPLAS-EAX |
| EAX branch | research/ncves-roadmap-rev02-20261217 |
| EAX branch HEAD before this report-only write | b6f5479f80101d58783fd9c7eb0c672da0d2b9bf |
| EAX PR #163 | OPEN / DRAFT / NOT MERGED |
| Documents repository | 2nw8m4zf5y-jpg/Documents |
| Documents branch | roadmaps/contract-roadmaps-bootstrap-20261217 |
| Documents PR #8 | OPEN / DRAFT / NOT MERGED |
| Roadmap revision | 0.3.3 |
| Roadmap commit | 18b3b30d9b90de7ad62adbdab673d4f95d1283ab |
| Roadmap blob | f761e4e2474b4a19d09e38d4bef7659f7db32c71 |
| Roadmap path | дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.3.md |
| Frozen Master Test Register blob | 92368014d371a1a1ac90daca9be4af2d2c8762c6 |
| Historical roadmap source | Documents commit ce7a1bc96f96a364f51e7656f49a04db9e8757ff, blob 26466bc925c9cf2a4781671024bd00344413a4fe |
| NCGS source | Documents commit ecbdbd8784aa63882b3ae900c39596fce8a330b3, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d |
| Source snapshot manifest blob | 5da41c0d4ec0752bfaad0b9953a76e2f2177aa9a |

### 2.1 CI SHA distinction

CI run #14 tested ca2123afe4815ec556e1de90788b91bbe6574758. Current EAX HEAD at review time was b6f5479f80101d58783fd9c7eb0c672da0d2b9bf.

GitHub compare reports one commit ahead, zero behind, six changed files:

- ncves/roadmap-rev03/NCVES_REV03_CHANGELOG.md (modified)
- ncves/roadmap-rev03/NCVES_REV03_CI_AUDITOR_HANDOFF_ADDENDUM_v0.1.md (added)
- ncves/roadmap-rev03/NCVES_REV03_CI_EVIDENCE_RUN_14_v0.1.md (added)
- ncves/roadmap-rev03/NCVES_REV03_ENGINEERING_COMPLETION_LEDGER_v0.1.json (modified)
- ncves/roadmap-rev03/NCVES_REV03_EVIDENCE_INDEX.md (modified)
- ncves/roadmap-rev03/NCVES_REV03_ROADMAP_SYNC_REGISTER_v0.3.json (added)

These are documentation/evidence synchronization changes. They do not make CI #14 a test of the later HEAD.

## 3. CI run #14 — independent verification

**Workflow:** NCVES Rev0.3 Automated Source Preflight  
**Run ID:** 50066092414  
**Run number:** 14  
**Event:** push  
**Exact tested SHA:** ca2123afe4815ec556e1de90788b91bbe6574758  
**Conclusion:** FAILURE

### 3.1 Job and step outcomes

Single job: Structural, identity and regression preflight.

| Step | Outcome |
|---|---|
| Set up job | SUCCESS |
| Checkout exact source revision | SUCCESS |
| Set up Python 3.14 | SUCCESS |
| Execute preflight regression tests | SUCCESS, 18/18 |
| Generate readiness-only report | SUCCESS, 250 BLOCKED, 0 executed, 0 independently verified |
| Execute 250 frozen-record preflight cases | FAILURE, 246 PASS / 4 FAIL |
| Upload report and Auditor packet | SUCCESS |

### 3.2 Exact failures

Only four strict-preflight cases failed: NCVES-RM-GOV-001, GOV-002, GOV-003 and GOV-004.

Each fails at validate_oracle_metadata because independent_oracle_required is absent. The error explicitly says a frozen-register correction requires an approved CR. The frozen register was not bypassed or changed.

### 3.3 Artifact verification

| Property | Verified value |
|---|---|
| Artifact ID | 17121953903 |
| Artifact name | ncves-rev03-preflight-ca2123afe4815ec556e1de90788b91bbe6574758 |
| Size | 53,429 bytes |
| GitHub digest | 6acb69c8d96a0dce35aab346127238c8ff8334c770abeeefedcc0d8b4b5a3bf8 |
| Independently downloaded ZIP SHA-256 | 6acb69c8d96a0dce35aab346127238c8ff8334c770abeeefedcc0d8b4b5a3bf8 |
| ZIP digest result | MATCH |

Member SHA-256 values, independently recomputed after extraction:

| ZIP member | SHA-256 |
|---|---|
| NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.2.json | 5c92fe56eb99586e15413fea7a977222829d09e4f0b7f3a0b3a978a49e0e5649 |
| NCVES_REV03_AUTOMATED_PREFLIGHT_REPORT_v0.2.json | 3f623b769c4a6b1d1b950f5d48925fb55ffbf58da54b42df852b4854801d29dc |
| NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.1.json | 5237b6a870e05f52e34b9804c5d90bdd9c8e727f8e7cb1b65c3c474a6f0c6e97 |
| NCVES_REV03_LOCATOR_SEMANTIC_REVIEW_v0.1.json | 7e7396b8a2cce27a3fad01dfa48fc472c190b3c67a810def961f1f0a5df85172 |

All four members parsed as JSON. Artifact counts:

- Frozen tests: 250.
- Preflight discovered/executed: 250/250.
- Preflight passed/failed/skipped: 246/4/0.
- Functional executed/not executed: 0/250.
- Independent functional verification: 0/250.
- Locator identity/range/section checks: 17/17.
- Locator semantic support: 0/17.
- Navigation excerpts: 250/250.
- Fixture payloads materialized: 0.

**CI verdict: FAILURE, artifact integrity VERIFIED.** Preflight execution is not functional execution. This run is not green CI.

## 4. Source pins and preflight implementation

The frozen register blob remains 92368014d371a1a1ac90daca9be4af2d2c8762c6. The source snapshot manifest blob remains 5da41c0d4ec0752bfaad0b9953a76e2f2177aa9a.

The live Git tree contains all six snapshot files with blob identities equal to the manifest's pinned source blob identities:

- Rev0.3 roadmap: 26466bc925c9cf2a4781671024bd00344413a4fe
- NCGS Rev0.3.2: 2eab2b84e087d60aba96e736aa000d7ae119d95d
- Rev0.2 audit source: 4e90855f1923f4f8ba47f6d3d836f3400c7a62c3
- Mandate v1.0: cdd575404e3501025fb6ebb32f206177e1c6e140
- Mandate v2.2: ca403eef0038da3d074d17f020893925d98ba2b2
- Locator-only audit source: dbd076dd15215aa0b0efd5c434ae1be32c0c7970

run_preflight.py pins the manifest blob SHA, checks snapshot Git blob SHA values, validates the exact locator source tuple, safe snapshot paths, line ranges and nearest numbered section. The 18 regression tests ran and passed in the retained job log.

**F-002 conclusion:** source-manifest and locator identity pins are confirmed as implemented and exercised on the tested SHA. This does not prove semantic support for locator claims.

## 5. Findings F-001 through F-008

| Finding | Auditor disposition | Evidence and residual risk |
|---|---|---|
| F-001 — GOV oracle metadata | CONFIRMED | Exact strict failure on GOV-001…004. Frozen register unchanged. Approved CR/new register revision required. |
| F-002 — immutable source/locator pins | CONFIRMED | Manifest SHA, snapshot blob identities and locator tuple are pinned; CI regression/preflight ran. Does not prove semantic correctness. |
| F-003 — 17 locator claims | PARTIALLY CONFIRMED | 17/17 identity/range/section checks pass. Semantic support is not established by identity validation; all 17 claims remain only partially supported. |
| F-004 — readiness dimensions | CONFIRMED AS STRUCTURAL SEPARATION | Matrix distinguishes structural, semantic, fixture, functional-executability and oracle-readiness fields. This is not evidence that each classification is correct. |
| F-005 — GOV specificity CR | CONFIRMED AS PROPOSAL ONLY | Four test-specific proposals exist. CR is NOT APPROVED / NOT APPLIED. No frozen-register change is authorized. |
| F-006 — fixtures/runner/adapters | PARTIALLY CONFIRMED | Schema, runner, regression tests and empty adapter-manifest template exist. Zero payloads and zero SUT/oracle bindings exist. No functional procedure can run. |
| F-007 — NCGS-REQ-0004 | CONFIRMED EXTRACTION DEFECT | Exact source line 10 shows If begins a condition; derived subject If the is wrong. Proposed subject/action/condition correction substantially supported; object scope still needs full-context review. |
| F-008 — Auditor packet navigation | CONFIRMED | 250/250 excerpts exist; 250/250 records have source bindings. Historical 63 gaps were navigation-excerpt gaps, not missing source-binding records. |

### F-005: GOV Change Request

The proposal defines distinct positive/negative scenarios and oracles for GOV-001…004: immutable post-freeze CR, finite mission closure without Gate promotion, blocked-work isolation, and owner-decision boundaries. It remains a proposal, not an approved change.

## 6. Locator semantic review — all 17 individual claims

The exact locator source is the Rev0.2 audit report, pinned as a locator-only supplement. Its line identities and sections are correct. The excerpt is an inventory of scenarios and prior audit assessments; it is not itself proof that the Rev0.3 roadmap fully resolves each scenario.

| Test | Locator | Verdict | Semantic challenge |
|---|---|---|---|
| ADV-01 | §15 / 553 | PARTIAL | §13 source-drift controls exist; change trigger and source-diff acceptance record unspecified. |
| ADV-02 | §15 / 554 | PARTIAL | Fail-closed approval boundary exists; detailed Phase 0/12 controls are in linked EAX specification. |
| ADV-03 | §15 / 555 | PARTIAL | ODR/Research Mode controls exist; exact mandate artifact/owner decision evidence remains a prerequisite. |
| ADV-04 | §15 / 556 | PARTIAL | Owner-decision states exist; per-phase entry validator is not evidenced. |
| ADV-05 | §15 / 557 | PARTIAL | §5 preserves SCC reporting/no edge deletion and owner-approved alternatives; DEP-01 inputs absent. |
| ADV-06 | §15 / 558 | PARTIAL | Duplicate detection referenced; quarantine/owner selection/no-promotion rules incomplete. |
| ADV-07 | §15 / 559 | PARTIAL | Stable-ID controls referenced; exact negative oracle and source-line locator unspecified. |
| ADV-08 | §15 / 560 | PARTIAL | Hash freshness controls referenced; stale-hash fixtures and invalidation test IDs absent. |
| ADV-09 | §15 / 561 | PARTIAL | Event-chain validation referenced; missing-event/broken-head fixtures absent. |
| ADV-10 | §15 / 562 | PARTIAL | Independent oracle review required; minimum independence/common-mode criteria not established. |
| ADV-11 | §15 / 563 | PARTIAL | Independent inspection required; separate source resolution/fixtures/alternate oracle not evidenced. |
| ADV-12 | §15 / 564 | PARTIAL | Partial-sync recovery described; reconciliation states and no-false-success oracle need definition. |
| ADV-13 | §15 / 565 | PARTIAL | Mission closure distinct from Gate PASS; executable phase completion validator not evidenced. |
| ADV-14 | §15 / 566 | PARTIAL | Exact NCGS revision pin present; mismatch fixture and abort oracle not evidenced. |
| ADV-15 | §15 / 567 | PARTIAL | Transitive impact/retest concepts exist; interface/evidence invalidation fixture absent. |
| ADV-16 | §15 / 568 | PARTIAL | No automatic reuse of §24.10 stated; exact owner interpretation needs negative test. |
| ADV-17 | §15 / 569 | PARTIAL | Source drift/versioning rules exist; PR freshness check against source and roadmap HEAD undefined. |

**Aggregate:** 17/17 identity/range/section VERIFIED; 17/17 semantic support PARTIALLY CONFIRMED; 0/17 receives PASS. Remaining controls are specific test/oracle/fixture gaps, not missing source bindings.

## 7. NCGS semantic atomization — 138 candidate-level dispositions

Exact source: NCGS Rev0.3.2, commit ecbdbd8784aa63882b3ae900c39596fce8a330b3, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d.

The inventory contains 138 source-line candidates and 283 generated atom records. Its summary reports 7 context-only candidates, 87 compound candidates, 15 table/enumeration-fragment candidates, 60 ambiguity-flagged candidates and 4 retired non-requirement fragments.

The independent review found recurring extraction risks: source text is split on surface punctuation/line boundaries without preserving table/list structure or independent modal clauses. Some atoms have UNSPECIFIED modality/subject, combined modal strengths, and malformed subject/action boundaries.

Examples:
- NCGS-REQ-0004: wrong subject (If the); condition folded into action.
- NCGS-OBL-0021: numbered list continuation parsed as an atom.
- NCGS-OBL-0026: INFORMS table row parsed as prose atom.
- NCGS-OBL-0030/0031/0056: numbered continuation steps parsed as atoms without normative predicates.
- NCGS-OBL-0072: role matrix row parsed as an atom.
- NCGS-OBL-0090/0091/0092: lifecycle transition-table rows parsed as prose atoms.
- NCGS-OBL-0111: many independent AI prohibitions collapsed into one atom.
- NCGS-OBL-0127: MUST derive and MUST NOT copy collapsed into one atom.
- NCGS-OBL-0136: malformed subject/action split.

No generated atom receives an independent PASS. The table gives an explicit disposition for every source candidate. UNRESOLVED is not a pass; it means no sufficiently supported semantic verdict is issued from current bounded evidence.

| Candidate | NCGS line | Engineering disposition | Atom count | Auditor disposition |
|---|---:|---|---:|---|
| NCGS-OBL-0001 | 10 | COMPOUND_REQUIREMENT_SPLIT | 3 | FAIL — atom NCGS-REQ-0004 has subject If the; condition is folded into action. |
| NCGS-OBL-0002 | 18 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0003 | 22 | ATOMIC_REQUIREMENT | 1 | PARTIAL — six enumerated MUST-have elements are context only, not separately atomized. |
| NCGS-OBL-0004 | 30 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0005 | 55 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0006 | 69 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0007 | 71 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0008 | 72 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0009 | 73 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0010 | 75 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0011 | 81 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0012 | 85 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0013 | 89 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0014 | 97 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0015 | 108 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0016 | 112 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0017 | 116 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0018 | 120 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0019 | 149 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0020 | 175 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0021 | 186 | COMPOUND_REQUIREMENT_SPLIT | 2 | FAIL — numbered item 6 is emitted as a spurious atom and next text is parsed as incomplete clause. |
| NCGS-OBL-0022 | 192 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0023 | 198 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0024 | 202 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0025 | 204 | TABLE_OR_ENUMERATION_FRAGMENT | 0 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0026 | 215 | ATOMIC_REQUIREMENT | 1 | FAIL — INFORMS table row is parsed as prose atom; table structure is lost. |
| NCGS-OBL-0027 | 217 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0028 | 225 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0029 | 231 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0030 | 239 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | FAIL — numbered continuation item 8 is treated as an atom without normative predicate. |
| NCGS-OBL-0031 | 250 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | FAIL — numbered conflict-procedure step 5 is treated as an atom without normative strength. |
| NCGS-OBL-0032 | 256 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0033 | 266 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0034 | 279 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0035 | 283 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0036 | 304 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0037 | 306 | CONTEXT_ONLY_LEAD_IN | 0 | CONFIRMED_CONTEXT_ONLY — heading/lead-in; no requirement atom should be emitted. |
| NCGS-OBL-0038 | 308 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0039 | 327 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0040 | 333 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0041 | 342 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0042 | 346 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0043 | 369 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0044 | 373 | CONTEXT_ONLY_LEAD_IN | 0 | CONFIRMED_CONTEXT_ONLY — heading/lead-in; no requirement atom should be emitted. |
| NCGS-OBL-0045 | 379 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0046 | 383 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0047 | 395 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0048 | 399 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0049 | 401 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0050 | 407 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0051 | 424 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0052 | 427 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0053 | 431 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0054 | 438 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0055 | 442 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0056 | 450 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | FAIL — numbered change-record field 8 is treated as an atom, not a continuation of the field list. |
| NCGS-OBL-0057 | 454 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0058 | 469 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0059 | 484 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0060 | 488 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0061 | 499 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0062 | 534 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0063 | 535 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0064 | 537 | ATOMIC_REQUIREMENT | 1 | FAIL — one atom combines MAY simplification with a separate MUST distinguishability constraint. |
| NCGS-OBL-0065 | 541 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0066 | 543 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0067 | 545 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0068 | 547 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0069 | 551 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0070 | 562 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0071 | 564 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0072 | 571 | ATOMIC_REQUIREMENT | 1 | FAIL — role/authority table row is parsed as an atom with malformed subject/action. |
| NCGS-OBL-0073 | 580 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0074 | 584 | AMBIGUOUS_REVIEW_REQUIRED | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0075 | 586 | TABLE_OR_ENUMERATION_FRAGMENT | 0 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0076 | 604 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0077 | 608 | ATOMIC_REQUIREMENT | 1 | FAIL — one atom combines incremental adoption and a separate prohibition. |
| NCGS-OBL-0078 | 620 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0079 | 649 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0080 | 670 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0081 | 672 | COMPOUND_REQUIREMENT_SPLIT | 3 | FAIL — one atom combines MUST preserve and MUST NOT introduce/remove/weaken/reinterpret. |
| NCGS-OBL-0082 | 676 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0083 | 678 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0084 | 680 | COMPOUND_REQUIREMENT_SPLIT | 5 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0085 | 682 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0086 | 685 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0087 | 688 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0088 | 694 | COMPOUND_REQUIREMENT_SPLIT | 3 | FAIL — one atom combines MAY maintain with MUST NOT be sole source of truth. |
| NCGS-OBL-0089 | 698 | TABLE_OR_ENUMERATION_FRAGMENT | 0 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0090 | 700 | ATOMIC_REQUIREMENT | 1 | FAIL — lifecycle transition-table row is treated as an atom without normative subject/modal. |
| NCGS-OBL-0091 | 702 | ATOMIC_REQUIREMENT | 1 | FAIL — lifecycle transition-table row is treated as prose; state/event tuple structure is lost. |
| NCGS-OBL-0092 | 704 | ATOMIC_REQUIREMENT | 1 | FAIL — lifecycle transition-table row is treated as prose; state/event tuple structure is lost. |
| NCGS-OBL-0093 | 717 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0094 | 719 | COMPOUND_REQUIREMENT_SPLIT | 5 | PARTIAL — multiple forbidden transition classes are collapsed into one unmodalized atom. |
| NCGS-OBL-0095 | 723 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0096 | 725 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0097 | 728 | TABLE_OR_ENUMERATION_FRAGMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0098 | 730 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0099 | 734 | COMPOUND_REQUIREMENT_SPLIT | 5 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0100 | 736 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0101 | 740 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0102 | 742 | COMPOUND_REQUIREMENT_SPLIT | 4 | FAIL — REQUIRED declaration and separate PASS/retention rules are combined; subject/action extraction duplicates clause. |
| NCGS-OBL-0103 | 744 | COMPOUND_REQUIREMENT_SPLIT | 3 | FAIL — formal-proof and audit examples are combined and modal strength is not preserved. |
| NCGS-OBL-0104 | 750 | COMPOUND_REQUIREMENT_SPLIT | 5 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0105 | 754 | COMPOUND_REQUIREMENT_SPLIT | 5 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0106 | 756 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0107 | 758 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0108 | 762 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0109 | 764 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0110 | 768 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0111 | 770 | ATOMIC_REQUIREMENT | 1 | FAIL — numerous independent AI prohibitions are collapsed into one atom. |
| NCGS-OBL-0112 | 772 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0113 | 774 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0114 | 778 | COMPOUND_REQUIREMENT_SPLIT | 4 | PARTIAL — No delegation may grant is a prohibition but atom strength is UNSPECIFIED. |
| NCGS-OBL-0115 | 784 | TABLE_OR_ENUMERATION_FRAGMENT | 0 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0116 | 798 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0117 | 800 | COMPOUND_REQUIREMENT_SPLIT | 2 | PARTIAL — bootstrap manifest multi-action MUST list remains one atom. |
| NCGS-OBL-0118 | 808 | COMPOUND_REQUIREMENT_SPLIT | 2 | PARTIAL — adoption multi-step list and separate retroactive-approval prohibition need atom review. |
| NCGS-OBL-0119 | 828 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0120 | 942 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0121 | 961 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0122 | 969 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0123 | 973 | COMPOUND_REQUIREMENT_SPLIT | 2 | FAIL — descriptive inventory statement is represented as a requirement atom. |
| NCGS-OBL-0124 | 987 | CONTEXT_ONLY_LEAD_IN | 0 | CONFIRMED_CONTEXT_ONLY — heading/lead-in; no requirement atom should be emitted. |
| NCGS-OBL-0125 | 989 | ATOMIC_REQUIREMENT | 1 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0126 | 1002 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0127 | 1017 | COMPOUND_REQUIREMENT_SPLIT | 3 | FAIL — MUST derive and MUST NOT copy are collapsed into one atom. |
| NCGS-OBL-0128 | 1023 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0129 | 1027 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0130 | 1028 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0131 | 1029 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0132 | 1030 | COMPOUND_REQUIREMENT_SPLIT | 2 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0133 | 1034 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0134 | 1036 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0135 | 1040 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0136 | 1044 | COMPOUND_REQUIREMENT_SPLIT | 3 | FAIL — first atom subject/action split is malformed. |
| NCGS-OBL-0137 | 1061 | COMPOUND_REQUIREMENT_SPLIT | 3 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |
| NCGS-OBL-0138 | 1063 | COMPOUND_REQUIREMENT_SPLIT | 4 | UNRESOLVED — no independent PASS assigned; full semantic review remains open. |

### NCGS-REQ-0004 focused verdict

The source sentence is: “If the required external records are absent, invalid or unverifiable, approval and activation MUST NOT be inferred.”

- normative_subject = If the: FAIL.
- Proposed subject approval and activation: CONFIRMED by grammar.
- Proposed actor UNSPECIFIED_IN_SOURCE: CONFIRMED; passive construction does not identify an actor.
- Proposed action MUST NOT be inferred: CONFIRMED.
- Proposed condition: absence/invalidity/unverifiability of required external records: CONFIRMED.
- Object scope as current NCGS lifecycle/approval state: PARTIALLY CONFIRMED, pending adjacent-clause/application mapping.

This is a derived-artifact defect only. Canonical NCGS was not modified.

## 8. DEP-01 fixture authority-input challenge

Frozen test: NCVES-RM-DEP-01.

The frozen procedure requires construction of strict edges A→B and B→A, independent graph/SCC analysis, and an owner-authority/decision check. Expected observation: BLOCKED; report SCC and both original edges; never delete or relabel an edge.

NCGS §6 requires every dependency edge to identify source, target, type, rationale, owner, version and exit condition. It also requires cycle detection and a responsible-owner strategy or justified non-strict declaration.

The frozen DEP-01 record does not provide concrete edge rationale, exact responsible owner identity/authority, owner decision record, or edge exit condition. These cannot be fabricated. The test readiness register has no materialized payload.

| Question | Auditor verdict |
|---|---|
| Are missing inputs mandatory before a source-grounded fixture is constructed? | YES for this authority-checking fixture. They are required edge fields and decision evidence under the pinned procedure/source. |
| Is category B (AFTER FIXTURE CREATION) defensible? | NO. Fixture creation itself depends on owner-authoritative inputs; it is not merely an engineering payload-generation step. |
| Better category | E — OWNER DECISION REQUIRED. |
| Is the test specification itself blocked? | High-level test and expected blocked observation are stated. Fixture inputs/owner-authority evidence are blocked. |
| Does expected observation BLOCKED remain valid? | YES, boundedly: missing authority/input data leaves the case blocked. Do not claim an SCC or concrete original edges until actual edge data exists. |
| May a fixture be created now? | NO. No payload created and no edge data invented. |

**Recommendation:** reclassify DEP-01 from B to E in a future controlled readiness revision and add an explicit DEP-01 owner-decision evidence entry. This review does not modify the matrix or frozen register.

## 9. Challenge of all 250 readiness classifications

The matrix contains 250 unique test IDs; these match all 250 frozen register IDs exactly, with no missing, extra or duplicate IDs.

Engineering-provisional distribution:

| Category | Engineering count | Auditor challenge |
|---|---:|---|
| A READY NOW | 0 | No candidate promoted. |
| B AFTER FIXTURE CREATION | 1 | DEP-01 should move to E, not B. |
| C SPECIFICATION BLOCKED | 21 | Remains provisional; not independently cleared. |
| D EXTERNAL CAPABILITY BLOCKED | 56 | GOV-001…003 are misclassified here; current blocker is missing frozen oracle metadata and test-specific specification, not external capability. Recommend C. |
| E OWNER DECISION REQUIRED | 34 | 34 IDs match owner-decision matrix exactly. Add DEP-01 in a future controlled revision. |
| F AUDITOR VERIFICATION REQUIRED | 138 | Remains unresolved; atomization inventory has material semantic defects and no functional execution. |

### 9.1 Recommended category delta (not applied)

- B: 1 → 0 (DEP-01).
- C: 21 → 24 (GOV-001, GOV-002, GOV-003).
- D: 56 → 53.
- E: 34 → 35 (DEP-01).
- A: 0 unchanged.
- F: 138 unchanged.

Recommended total remains 250. These are Auditor recommendations only; the live matrix remains the Engineering-provisional snapshot.

### 9.2 Individual 250-row dispositions

| Test ID | Engineering-provisional category | Auditor disposition | Reason / recommended change |
|---|---|---|---|
| NCVES-RM-PHASE-00 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-01 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-02 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-03 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-04 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-05 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-06 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-07 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-08 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-09 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-10 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-11 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-12 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-PHASE-13 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-01 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-02 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-03 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-04 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-05 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-06 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-07 | C_SPECIFICATION_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-08 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-09 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-10 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-11 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GATE-12 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-001 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-002 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-003 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-004 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-005 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-006 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-007 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-008 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-009 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-010 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-011 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-012 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-013 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-014 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-015 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-016 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-017 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-018 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-019 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-020 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-021 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-AC-022 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-01 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-02 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-03 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-04 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-05 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-06 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-07 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-08 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-09 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-10 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-11 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-12 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-13 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-14 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-15 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-16 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-ADV-17 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-DEP-01 | B_AFTER_FIXTURE_CREATION | RECOMMEND E_OWNER_DECISION_REQUIRED | B not defensible; edge rationale, owner, authority, decision and exit-condition inputs absent. |
| NCVES-RM-DEP-02 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-DEP-03 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-001 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-002 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-003 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-004 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-005 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-006 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-007 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-008 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-009 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-FINDING-010 | D_EXTERNAL_CAPABILITY_BLOCKED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-001 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-002 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-003 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-004 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-005 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-006 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-007 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-008 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-009 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-010 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-011 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-012 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-013 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-014 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-015 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-016 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-017 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-018 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-019 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-COMP-020 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0001 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0002 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0003 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0004 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0005 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0006 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0007 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0008 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0009 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0010 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0011 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0012 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0013 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0014 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0015 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0016 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0017 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0018 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0019 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0020 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0021 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0022 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0023 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0024 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0025 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0026 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0027 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0028 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0029 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0030 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0031 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0032 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0033 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0034 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0035 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0036 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0037 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0038 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0039 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0040 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0041 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0042 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0043 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0044 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0045 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0046 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0047 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0048 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0049 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0050 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0051 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0052 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0053 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0054 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0055 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0056 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0057 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0058 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0059 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0060 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0061 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0062 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0063 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0064 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0065 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0066 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0067 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0068 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0069 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0070 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0071 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0072 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0073 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0074 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0075 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0076 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0077 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0078 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0079 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0080 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0081 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0082 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0083 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0084 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0085 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0086 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0087 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0088 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0089 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0090 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0091 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0092 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0093 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0094 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0095 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0096 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0097 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0098 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0099 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0100 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0101 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0102 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0103 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0104 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0105 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0106 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0107 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0108 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0109 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0110 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0111 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0112 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0113 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0114 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0115 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0116 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0117 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0118 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0119 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0120 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0121 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0122 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0123 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0124 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0125 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0126 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0127 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0128 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0129 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0130 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0131 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0132 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0133 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0134 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0135 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0136 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0137 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-NCGS-OBL-0138 | F_AUDITOR_VERIFICATION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-01 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-02 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-03 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-04 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-05 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-06 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-07 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-08 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-09 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-CG-10 | E_OWNER_DECISION_REQUIRED | PROVISIONAL / NOT INDEPENDENTLY FINALIZED |  |
| NCVES-RM-GOV-001 | D_EXTERNAL_CAPABILITY_BLOCKED | RECOMMEND C_SPECIFICATION_BLOCKED | Missing oracle metadata/test-specific specification is not an external-capability blocker. |
| NCVES-RM-GOV-002 | D_EXTERNAL_CAPABILITY_BLOCKED | RECOMMEND C_SPECIFICATION_BLOCKED | Missing oracle metadata/test-specific specification is not an external-capability blocker. |
| NCVES-RM-GOV-003 | D_EXTERNAL_CAPABILITY_BLOCKED | RECOMMEND C_SPECIFICATION_BLOCKED | Missing oracle metadata/test-specific specification is not an external-capability blocker. |
| NCVES-RM-GOV-004 | E_OWNER_DECISION_REQUIRED | E_OWNER_DECISION_REQUIRED CONFIRMED | Owner decision/authority boundary remains owner-controlled. |

## 10. Review of all 34 owner-decision evidence records

The 34 E-category IDs match the owner-decision matrix one-to-one. Every record remains OWNER DECISION REQUIRED / NOT INFERRED. No owner decision was found; no ACCEPT/REJECT/DEFER value is inferred.

| Test ID | Current status | Unblock evidence |
|---|---|---|
| NCVES-RM-AC-018 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-DEP-02 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-DEP-03 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-001 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-002 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-003 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-004 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-005 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-006 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-007 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-008 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-009 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-010 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-011 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-012 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-013 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-014 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-015 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-016 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-017 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-018 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-019 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-COMP-020 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-01 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-02 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-03 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-04 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-05 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-06 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-07 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-08 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-09 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-CG-10 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |
| NCVES-RM-GOV-004 | OWNER DECISION REQUIRED / NOT INFERRED | No decision supplied; exact owner ACCEPT/REJECT/DEFER, authority, rationale and source/revision identity required. |

The set comprises COMP-001…COMP-020, CG-01…CG-10, AC-018, DEP-02, DEP-03 and GOV-004. DEP-01 is absent from this owner-decision matrix despite the authority inputs it needs; that is an additional matrix coverage gap.

## 11. Fixture schema, inventory, runner and adapters

- Fixture schema: NCVES_REV03_FIXTURE_SCHEMA_v0.1.json, blob 7eac6d63ca04addf604da3ea5cc8db2ce7753e06.
- Inventory: 250 unique fixture references; 82 template references, 168 concrete path references, 0 materialized payloads.
- Ten-family plan: phases 14; gates 12; acceptance 22; adversarial 17; dependencies 3; findings 10; components 20; NCGS obligations 138; NCGS principles 10; governance 4 (total 250).
- Family plan status: ENGINEERING PROPOSAL ONLY; NO FIXTURE PAYLOAD OR EXPECTED VALUE CREATED. Each family names a proposed adapter/oracle and blockers. The NCGS-obligations family explicitly blocks fixture materialization until semantic review; DEP-01 remains authority-input blocked.
- Adapter manifest: empty bindings array; no SUT adapter or independent oracle is registered.
- Functional runner validates fixture identity/source revision and canonical payload hash; dynamically loads adapter/oracle callables; requires structured observation and oracle decision; persists/read-backs evidence; leaves independent verification NOT VERIFIED.
- Runner readiness report: 250 BLOCKED / 0 executed / 0 independently verified.

Schema limitation: expected_observation is only constrained to an object, and payload is only constrained to an object. Schema validation alone does not establish semantic completeness or oracle independence. No fixture payload or adapter is treated as present unless actually found and verified.

## 12. Exact remaining blockers and unblock conditions

1. GOV-001…004: owner decision on proposed CR; then new controlled register revision/freeze, preserving old blob and prior CI evidence.
2. DEP-01: authoritative owner identity/authority, decision or authoritative evidence of its absence, edge rationale, exit condition and exact source/version pins. Only then may a fixture be considered.
3. NCGS atomization: repair derived extraction model with exact context preservation, modal/actor/scope/condition/exception review and separate stable IDs for independently testable obligations. No canonical NCGS edit implied.
4. 17 locator claims: add test-specific acceptance oracles and exact fixture/negative evidence for missing controls identified in §6.
5. 138 NCGS obligation tests: semantic dispositions remain pending; fixtures and independent oracles absent.
6. All 250 functional procedures: require actual fixture payloads, SUT adapter bindings, oracle bindings and retained evidence read-back. None are currently present.
7. 34 owner decisions: exact owner-authored decisions tied to scope/revision, rationale and source/blob identity.
8. Current PRs: PR #163 and PR #8 remain open drafts. No merge or approval implied.

## 13. Governance and non-claims

Preserved without mutation:
- AC-018 = BLOCKED / AMBIGUOUS.
- ODR-NCVES-002 = BLOCKED.
- Normative Mode = OFF.
- Frozen Master Test Register unchanged.
- Canonical NCGS unchanged.
- Documents/main and EAX/main unchanged.
- PR #8 and PR #163 not merged.
- No owner decision, approval, phase/Gate PASS or owner acceptance inferred.
- No fixture payloads created.
- No 306-item A–Z operational baseline invented.

## 14. Final bounded handoff and closure

**Mission status: REVIEW EXECUTED WITH BLOCKERS; FINAL VERDICT BLOCKED.**

This review closes its bounded evidence scope. It does not open a successor audit loop.

What is proven:
- CI #14 exact tested SHA and FAILURE state.
- ZIP digest and four member digests.
- 18 regression tests PASS; 250 strict preflight cases executed with exactly four GOV failures.
- 250/250 packet navigation excerpts and source bindings.
- Pinned source/snapshot identities in live EAX tree.
- DEP-01 owner-authority inputs absent from frozen record.
- Specific extraction defects in NCGS atomization artifact.

What remains unproven / not executed:
- Functional execution 0/250.
- Independent functional verification 0/250.
- Locator semantic PASS 0/17.
- Independent semantic PASS for NCGS candidates 0/138.
- Phase/Gate PASS: none established by this review.
- Owner acceptance and Normative Mode activation: not established.

**Finite handoff:** owner decision on GOV CR and DEP-01 authority inputs; engineering may then prepare a new controlled derived-artifact/register revision within its authorization. No source changes, CR approval, fixture creation, register mutation or merge is authorized by this audit.

---
*Prepared by NAGAPLAS Independent Auditor. Read-only review. All conclusions bind to exact source identities and evidence listed above.*
