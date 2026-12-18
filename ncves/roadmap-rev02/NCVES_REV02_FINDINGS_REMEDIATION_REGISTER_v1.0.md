# NCVES Rev0.2 Independent Audit — Findings and Remediation Register v1.0

**Mission:** NCVES-ROADMAP-INDEPENDENT-AUDIT-001  
**Status:** VERIFIED FINDINGS / OPEN FOR ENGINEERING REMEDIATION / NOT OWNER-APPROVED  
**Target:** Documents NCVES Roadmap Rev0.2, commit e016c4923b16b19e846d21858c8e5036fd332ffd, blob a79866f5957abde0403c0044ffb5f7b8233fb0f2  
**Audit mode:** READ-ONLY

## Severity and disposition summary

- P0 / BLOCKING FOR OWNER APPROVAL: 3 HIGH findings.
- P1 / REQUIRED FOR ROBUST OPERATION: 4 MEDIUM findings.
- RELATED EXTERNAL PREREQUISITE: 1 MEDIUM finding affecting AC-018/Normative readiness, not a defect requiring a roadmap rewrite.
- No finding authorizes changes to NCGS normative text or owner decisions.

---

## NCVES-RM02-AUD-001 — Stale owner-decision and Research Mode state

- **Severity:** HIGH
- **Category:** Governance / cross-artifact consistency
- **Disposition:** BLOCKING for owner approval
- **Status:** VERIFIED / OPEN
- **Source references:** Roadmap §§0, 2, 11, 12, 16; ODR decision record v0.1; ODR register v0.3; Research Mode Authorization v0.1; archive sequences 55–56.
- **Evidence:** ODR-001 Option C is decided; ODR-002 Option C is decided with the AC-018 gate still blocked; ODR-004 authorizes the bounded NCGS Rev0.3.2 pilot; ODR-005 defers Normative Mode. Rev0.2 and companion component/namespace/authoring-validation artifacts still say ODR-001/002 are unresolved or that no temporary Research Mode authorization exists.
- **Affected requirements:** Owner authority, scope control, Research Mode bootstrap, current-state accuracy.
- **Affected components:** NCVES-001, 017, 018, 019, 020; versioned mandate/namespace records.
- **Counterexample:** A reader relies on §16 and concludes that the authorized NCGS pilot cannot proceed, or relies on a stale statement and treats an unresolved decision as open.
- **Root cause:** Roadmap and companion artifacts were authored before the later owner decision record and were not reconciled afterward.
- **False-PASS risk:** High; stale governance text can either block authorized research or obscure the actual authorization boundary.
- **Required correction:** Preserve Rev0.2 unchanged. Prepare a controlled successor/correction candidate that updates §§0, 2, 11, 12 and 16 and affected companion artifacts to reflect the five recorded decisions exactly. State explicitly that only the NCGS Rev0.3.2 pilot is authorized and general Phase B remains CLOSED.
- **Acceptance condition:** Every ODR reference matches the original owner decision record and current ODR register; no broader authorization is implied; all affected files are read back at exact SHA.
- **Responsible role:** Engineering Assistant for candidate updates; Auditor for independent verification; owner for acceptance.
- **Dependency:** None for drafting; owner approval required for acceptance.
- **Status detail:** Decision values are VERIFIED; roadmap synchronization is NOT VERIFIED.

## NCVES-RM02-AUD-002 — Existing 246-test register has stale identity, baseline and mappings

- **Severity:** HIGH
- **Category:** Test governance / provenance / traceability
- **Disposition:** BLOCKING for owner approval
- **Status:** VERIFIED / OPEN
- **Source reference:** EAX NCVES_MASTER_AUDIT_TEST_REGISTER_v0.2.json, blob 126f535c879f5fc35f98adf71b0184091ace4436.
- **Evidence:** 246 unique test IDs; register_id says v0.1 while filename/schema says v0.2; status says DRAFT / NOT FROZEN; source_baseline points to Documents Rev0.1 commit 4b31f6ac68ace5670d7766883849a557c64b19f3 and EAX commit aa98dde2e23dda5b1445743da411542540d57934; 148 tests use UNRESOLVED-MANDATE-NAMESPACE; 236 use generic source_revision “Exact pinned baseline; see source register”.
- **Affected requirements:** Exact source provenance, version-qualified component mapping, test traceability, finite acceptance.
- **Affected components:** NCVES-003, 004, 005, 008, 010, 014, 015, 019, 020.
- **Counterexample:** A test is executed against the wrong roadmap or mandate revision but is reported as a Rev0.2 result.
- **Root cause:** Register identity and baseline were not advanced with the Rev0.2 target; mandate namespace mapping remained provisional.
- **False-PASS risk:** High; a passing result could be bound to stale sources or the wrong component identity.
- **Required correction:** Correct the register ID/version and exact source baseline; include Rev0.2, NCGS and both mandate source pins; resolve each component mapping by meaning and ODR-001, retaining explicit UNKNOWN/OWNER DECISION REQUIRED where genuinely unresolved; bind each test to a source ID/revision.
- **Acceptance condition:** No stale baseline; all test IDs unique; no unexplained unresolved component IDs; every test resolves to an exact source baseline or explicit justified N/A; read-back and independent mapping review complete.
- **Responsible role:** Engineering Assistant; Auditor independently verifies.
- **Dependency:** ODR-001 already decided; no new owner decision needed for faithful recording.
- **Status detail:** Existing test count/uniqueness VERIFIED; baseline/mapping quality NOT VERIFIED.

## NCVES-RM02-AUD-003 — NCGS clause traceability remains candidate-level

- **Severity:** HIGH
- **Category:** Requirement completeness / semantic traceability
- **Disposition:** BLOCKING for owner approval
- **Status:** VERIFIED / OPEN
- **Source reference:** NCVES_NCGS_CLAUSE_TRACEABILITY_v0.1.json, blob 2015f550dda244f2ede5b57f9fcfe4abf3e475ad; Roadmap §§3, 14.
- **Evidence:** 138 source-line candidates selected by normative modal language; 117 section/CG/AC coverage targets; artifact status DRAFT / NOT INDEPENDENTLY REVIEWED; every candidate is NOT EXECUTED and PROPOSED / NOT INDEPENDENTLY REVIEWED.
- **Affected requirements:** Full NCGS clause/obligation coverage and roadmap completion criteria.
- **Affected components:** NCVES-003, 004, 005, 008, 018, 020.
- **Counterexample:** A normative obligation is expressed across multiple lines, is conditional, or has an exception, but line extraction maps only one sentence and omits the condition.
- **Root cause:** Modal-line extraction is being used as a candidate inventory before semantic atomization.
- **False-PASS risk:** High; headings and candidate lines can create apparent 100% coverage while the actual obligation is incompletely represented.
- **Required correction:** Atomize each applicable normative obligation; preserve actor, modal strength, action, scope, conditions, exceptions, applicability and source locator; map to component/phase/Gate/test/oracle/evidence or provide source-supported NOT APPLICABLE rationale.
- **Acceptance condition:** Every applicable obligation has one or more complete atomic records; no unreviewed candidate is counted as completed coverage; independent semantic review is recorded.
- **Responsible role:** Engineering Assistant for research artifact completion; Auditor for independent semantic challenge.
- **Dependency:** Exact pinned NCGS source only; no NCGS source edit authorized.
- **Status detail:** Candidate inventory VERIFIED; semantic coverage NOT VERIFIED.

## NCVES-RM02-AUD-004 — No frozen-register and post-freeze change-request rule

- **Severity:** MEDIUM
- **Category:** Finite execution / anti-loop governance
- **Disposition:** REQUIRED
- **Status:** VERIFIED / OPEN
- **Source references:** Roadmap §8; existing 246-test register status.
- **Evidence:** The roadmap calls the test inventory finite, but the existing register remains DRAFT / NOT FROZEN and there is no rule requiring a Change Request for post-freeze additions.
- **Affected requirements:** Finite audit scope, test change control, closure.
- **Counterexample:** A new test is appended after review begins, changing the acceptance target without impact analysis.
- **Root cause:** Finite count is defined, but freeze governance is not.
- **False-PASS risk:** Medium; the scope can grow or change without a traceable decision.
- **Required correction:** Freeze the test set before final evaluation. Post-freeze additions require a Change Request with discovery evidence, reason, affected requirements/tests/Gates, impact analysis and explicit accept/reject decision. Permit closure with explicit NOT EXECUTED/NOT EXECUTABLE/BLOCKED statuses where the environment prevents execution; do not automatically open another mission.
- **Acceptance condition:** A frozen register and finite closure rule exist and are independently checked.
- **Responsible role:** Engineering Assistant; Auditor verifies.
- **Dependency:** None.

## NCVES-RM02-AUD-005 — Per-test oracle and observation metadata is incomplete

- **Severity:** MEDIUM
- **Category:** Verification quality / oracle independence
- **Disposition:** REQUIRED
- **Status:** VERIFIED / OPEN
- **Source references:** Roadmap §9; existing Master Test Register v0.2.
- **Evidence:** Roadmap §9 requires oracle author, source, assumptions, independence boundary and counterexamples. Existing test records provide pass/fail oracle text and an independent_oracle_required boolean, but do not include per-test observation_method, oracle author/source, assumptions, independence boundary or common-mode dependencies.
- **Affected requirements:** Objective oracles, independent verification, evidence provenance.
- **Counterexample:** A second invocation of the same parser or fixture generator is called independent.
- **Root cause:** Register fields do not fully implement the roadmap's own oracle requirements.
- **False-PASS risk:** Medium to high for tests whose correctness depends on an independent oracle.
- **Required correction:** Add per-test observation method, oracle author/source, assumptions, independence boundary, common-mode dependencies, evidence identity and explicit PASS/FAIL criteria.
- **Acceptance condition:** Every mandatory test has enough oracle metadata for an independent reviewer to assess common-mode risk.
- **Responsible role:** Engineering Assistant; Auditor verifies.
- **Dependency:** NCVES-RM02-AUD-002.

## NCVES-RM02-AUD-006 — Blocked-work scope isolation is underspecified

- **Severity:** MEDIUM
- **Category:** Dependency execution / anti-loop
- **Disposition:** REQUIRED
- **Status:** VERIFIED / OPEN
- **Source references:** Roadmap §§5–7, 13–16; Phase/Gate Acceptance Spec v0.2.
- **Evidence:** The universal closure invariant prevents a phase/Gate from closing while a mandatory test is NOT EXECUTED, BLOCKED, UNKNOWN, FAIL or stale. The roadmap does not explicitly define how the block is limited to affected dependent work or how unrelated permitted checks continue.
- **Affected requirements:** Finite execution, dependency semantics, recovery and closure.
- **Counterexample:** One unavailable external artifact blocks unrelated source review or independent checks.
- **Root cause:** Fail-closed Gate behavior is defined more clearly than affected-scope isolation.
- **False-PASS risk:** Low; principal risk is false global BLOCKED and endless delay.
- **Required correction:** Define blocked scope from typed dependencies; allow independent authorized work to continue; preserve the blocked test and its exact missing prerequisite; do not weaken the affected Gate.
- **Acceptance condition:** A test fixture demonstrates that a blocked dependency blocks only affected work while unrelated authorized checks proceed.
- **Responsible role:** Engineering Assistant; Auditor verifies.
- **Dependency:** NCVES-RM02-AUD-004.

## NCVES-RM02-AUD-007 — Authoring validation v0.3 is stale against current PR heads

- **Severity:** MEDIUM
- **Category:** Evidence freshness / provenance
- **Disposition:** REQUIRED
- **Status:** VERIFIED / OPEN
- **Source reference:** NCVES_REV02_AUTHORING_VALIDATION_v0.3.json, blob a4866aa31873ba4fd7c1f30a148dc5f6fb171566.
- **Evidence:** Its target_snapshot records Documents commit 901a54b09d0f33e7456327988ea117c849efc188 and roadmap blob 6db2d12da71f34a51a01703f4eb10e3ad96fc2c3, and EAX commit 2e3fd39e50e26bdf771824269fb3a9886878050c. Live PR #8 now targets commit e016c4923b16b19e846d21858c8e5036fd332ffd/blob a79866f5957abde0403c0044ffb5f7b8233fb0f2; PR #163 baseline was b12d595ee881286300312b7a8a6eca73674df10b before audit artifacts. The validation also records ODR-001 unresolved despite the later owner decision record.
- **Affected requirements:** Exact source baseline, current-state validation and provenance.
- **Counterexample:** A PASS authoring-validation result for an earlier candidate is reused as proof for a later PR head.
- **Root cause:** Validation snapshot was not regenerated after later source and owner-decision changes.
- **False-PASS risk:** Medium.
- **Required correction:** Mark v0.3 as historical/stale for current PR heads and rerun structural/read-back validation against exact current SHAs.
- **Acceptance condition:** New validation names exact PR head SHAs and accurately records ODR-001…005 without implying independent audit or NCGS conformance.
- **Responsible role:** Engineering Assistant; Auditor verifies.
- **Dependency:** NCVES-RM02-AUD-001.

## NCVES-RM02-AUD-008 — NCGS §27 external lifecycle records absent from pinned tree

- **Severity:** MEDIUM
- **Category:** External source prerequisite / AC-018
- **Disposition:** RELATED EXTERNAL BLOCKER; not a defect requiring roadmap rewrite
- **Status:** VERIFIED WITHIN PINNED TREE / AC-018 BLOCKED
- **Source reference:** NCGS §27, lines 1005–1017; pinned Documents tree at commit ecbdbd8784aa63882b3ae900c39596fce8a330b3.
- **Evidence:** §27 points to contracts/NCGS/NAGAPLAS-CGF-001.meta.json and contracts/NCGS/events/. The pinned tree contains only 11 entries and has no metadata sidecar, event records, schema, generated registry, baseline manifest or AC-018 evidence bundle. The normative Markdown itself is under contracts/canonical/.
- **Affected requirements:** AC-018, NCGS lifecycle state, future Normative Mode.
- **Counterexample:** A baseline manifest is claimed valid without the external lifecycle inputs it must snapshot.
- **Root cause:** External lifecycle infrastructure/records are not present in the exact pinned source tree; path alignment is not established.
- **False-PASS risk:** High for lifecycle claims.
- **Required correction:** Resolve the §27 path and lifecycle records through the authorized NCGS governance process. Do not create a fabricated manifest or infer APPROVED/ACTIVE.
- **Acceptance condition:** Exact metadata/event records are available, schema-valid, chain-valid, bound to the exact revision and independently verified; then AC-018 can be executed.
- **Responsible role:** Owner/authorized NCGS governance and Engineering; Auditor independently verifies.
- **Dependency:** Owner-governed NCGS lifecycle process.
- **Status detail:** This does not prevent the limited non-normative research pilot or owner approval of a corrected roadmap as a research plan. It blocks AC-018 PASS and Normative Mode readiness.

## Closure policy

- P0: Findings 001–003.
- P1: Findings 004–007.
- Related external prerequisite: Finding 008.
- No cosmetic rewrite is recommended.
- No finding is closed merely because a proposed correction exists.
- Reopen only on new source evidence, changed SHA, failed acceptance condition or approved Change Request.
