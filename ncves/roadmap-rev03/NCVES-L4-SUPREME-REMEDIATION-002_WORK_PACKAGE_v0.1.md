# NCVES-L4-SUPREME-REMEDIATION-002 — Work Package v0.1

**Classification:** NON-NORMATIVE ENGINEERING WORK PACKAGE  
**Status:** AUTHORIZED / IN PROGRESS  
**Created UTC:** 2026-12-20  
**Mission:** NCVES-L4-SUPREME-REMEDIATION-002

## 1. Objective
Remediate AUD-022-F-001 in the DEP-01 engineering reference oracle, prove the negative case against the pre-change baseline, add complete positive/negative regression coverage, refresh exact-SHA evidence, reconcile Level-4 findings/registers and prepare a read-only Independent Auditor handoff. Continue the bounded Level-4 completion sweep; do not begin Levels 5–8.

## 2. Live baseline
- EAX repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Feature branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Branch HEAD: `b31f9a67c27a0995f56a3b7a898753000472366a`
- HEAD tree: `260bb19c3bd04fcb9eb2c93989a5535d05c093f3`
- PR #214: OPEN / DRAFT / NOT MERGED
- PR base: `engineering/ncves-audit015-f022-f023-level4-20261220`
- PR base SHA: `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`
- Active execution manifest v2.66, blob `6348a014f984f16617f03455e5b3dc025b85a5dd`
- Frozen Master Test Register v0.3.2, blob `d741c5604ab8c32c03fa821eda8a22b6624bafe9`
- DEP-01 fixture blob `9651d35b16be3f4846bb59cba72bdf9e73ad2279`
- DEP-01 adapter blob `7661d7ce7fa2141488fbd45e300637133ed85765`
- DEP-01 oracle blob `8c2113a935b99e028a4d1652e659ba48d8b68ecd`
- DEP-01 oracle tests blob `b3b27e396b3116ddbec4e95f2da1bd55aa60b666`
- DEP-01 integration tests blob `c1c712d65a4b84e06cc721ada531114276714e62`
- Owner-delegated Decision Record 003 blob `73a920f2729572bf9a59a829b7b83ae72703a522`
- Last preflight Run #333 / ID `50597941828`, tested SHA `318f0ac5081d65943c20fa3b4cf6fa493c1d37e6`, SUCCESS; artifact #17354272408, SHA-256 `c815696f231af093accb2a823bd5de7037eb6efed105287df0b0cc17a885e946`.
- Last PR validation Run #37 / ID `50600298221`, PR head `b31f9a67c27a0995f56a3b7a898753000472366a`, SUCCESS; job checked out merge commit `ddc46a78377ca4153278ff9e5353033edc3df37d`, not the PR head commit.
- Current EAX main: `65627f204275f984e2b133f7a7e912062b7a4a4c`
- Current Documents main: `5d5fbbc14e29de1a42ccd64293c5a2ae32e22716`
- Current Bimob main: `57d2d3b1ec1db9c9aa23779dad9973a52c6110d4`

## 3. Confirmed baseline defect
At the baseline oracle source SHA, `verify_dep01()` checks only `observation.original_edges_preserved is True`; it never reads or compares `observation.original_edges`. It also does not independently compare `observed_edge_ids` or `cyclic_edge_ids`. Therefore an observation with an empty or corrupted original-edge list and a self-reported true preservation flag can evade the edge-content check while SCC and metadata fields remain unchanged.

The baseline adapter emits only a reduced edge projection (ID, source, target, strict flag), omitting relation type and dependency class from `observation.original_edges`, even though those semantics are present in the input edge records. The baseline oracle test's nominal observation omits original edges and both observed/cyclic edge-ID lists.

## 4. Authoritative constraints
- Frozen test: `NCVES-RM-DEP-01`, requirement `NCGS-§6-DEPENDENCY-SEMANTICS`, Phase 03 / Roadmap Gate 03.
- Frozen expected outcome: BLOCKED; report SCC {A,B} and both original directed edges; never delete or relabel an edge.
- Pinned NCGS Rev0.3.2 §6 and NCVES Rev0.3 §5 source bindings remain unchanged.
- Owner Decision Record 003 confirms synthetic edges A→B and B→A as `CONSTRAINS / HARD_PREREQUISITE / strict_prerequisite=true`, test-only, with no production dependency assertion.
- Owner authority is content-pinned but not externally authenticated. The engineering reference oracle must continue to return graph PASS / overall BLOCKED and must not grant Auditor or Owner acceptance.
- Frozen Master Test Register v0.3.2 and canonical NCGS must remain byte-for-byte unchanged.

## 5. Bounded work units

| ID | Work | Exit condition |
|---|---|---|
| WP-01 | Baseline and authority recovery | Exact repository/ref/tree/blob identities and source bindings re-read; no stale SHA assumptions. |
| WP-02 | Reproduce AUD-022-F-001 on baseline | Demonstrate corrupted/empty `original_edges` is not rejected by current oracle; preserve exact reproduction details. |
| WP-03 | Correct DEP-01 observation | Adapter exposes complete original edge semantics without dropping direction, relation type, dependency class or strictness. |
| WP-04 | Correct reference oracle | Oracle compares exact observed original-edge content and multiplicity to independently established expected input; checks IDs, cyclic IDs, SCC, metadata consistency and fail-closed behavior. |
| WP-05 | Adversarial and positive regression tests | All required cases A–N plus valid positive cases assert exact error reasons and expected decisions. |
| WP-06 | Manifest and register reconciliation | Publish successor execution manifest and non-normative readiness/disposition/findings/progress records; preserve frozen register. |
| WP-07 | Exact-SHA CI and artifact verification | Preflight and required PR validation finish on the new revision; logs, jobs, checkout SHA, artifacts and raw artifact digest are inspected. |
| WP-08 | Level-4 completion sweep | Recheck F-022, F-023, F-035, F-036, F-037, DEP-01 and all Level-4 exit criteria; preserve blockers and unverified states. |
| WP-09 | Documents/EAX synchronization | Publish append-only Engineer report/addendum and read-only Auditor handoff; update EAX evidence index and operational ledger; read back every changed file. |

## 6. Intended source/test/document changes
Code and tests:
- `ncves/roadmap-rev03/adapters/dep01.py`
- `ncves/roadmap-rev03/dep01_independent_oracle.py`
- `ncves/roadmap-rev03/test_dep01_independent_oracle.py`
- `ncves/roadmap-rev03/fixtures/dependencies/NCVES-RM-DEP-01.json` only if required to make the frozen expected observation explicitly cover all edge semantics.

Derived non-normative records (successor files only):
- execution adapter manifest v2.67 or higher;
- fixture readiness register successor;
- test disposition register successor;
- findings correction register successor with AUD-022-F-001;
- Level-4 progress ledger successor;
- CI evidence record for the new run;
- evidence index successor;
- remediation report and Auditor handoff successor;
- operational A–Z ledger evidence mapping.

Frozen/authoritative items that must not change:
- Master Test Register v0.3.2;
- canonical NCGS Rev0.3.2;
- historical reports, addenda, failed runs, artifacts and evidence records;
- EAX main, Documents main, Bimob main;
- Level-8 architecture and PR #216.

## 7. Required test matrix
- Empty/missing original_edges with preservation flag true.
- Complete loss and single-edge deletion.
- Direction reversal.
- relation_type mutation.
- dependency_class mutation.
- strict_prerequisite mutation.
- edge ID substitution.
- unknown edge insertion.
- duplicate edge insertion.
- correct SCC with incorrect original edge set.
- metadata PASS contradicted by observed edge content.
- observed_edge_ids mismatch.
- cyclic_edge_ids mismatch.
- invalid types, missing fields and duplicate identifiers.
- Positive unchanged graph, exact two-edge cycle, exact SCC and BLOCKED disposition.
- Existing DEP-01, full Python regression and registry integration suites.

Each negative test must assert the exact rejection reason. Tests must not import the production SCC algorithm as the expected-result oracle.

## 8. Authority and execution constraints
Authorized: scoped EAX feature-branch implementation, test changes, non-normative manifests/registers/evidence/handoff updates, commits, PR #214 update, CI runs and artifact retrieval.

Not authorized: writes to main/protected branches, merge/approval, repository/ruleset/branch-protection changes, secrets/credentials/signing keys, canonical contract changes, frozen register changes, Owner acceptance or Independent Auditor acceptance.

No connected workflow-dispatch action is exposed in this session. The current preflight workflow supports a push trigger on this isolated feature branch and relevant source/test paths; use that permitted trigger. PR validation is triggered by PR synchronization.

## 9. External and independent blockers
- F-023 remains partial: ruleset #30025420 lacks required status checks; Code Owner review and last-push approval are disabled. Classic branch-protection read returns 403. No settings changes are authorized.
- Production Auditor trust root, external evidence registry and monotonic checkpoint remain unprovisioned.
- F-022, F-035, F-036 and F-037 require Independent Auditor review; Engineering CI is not independent acceptance.
- The 148 SOURCE_CAPTURE_ONLY cases are not SUT execution; the 17 CONTROL_OBSERVED cases are not SUT functional execution. No semantic acceptance may be inferred from structural/Level-2/Level-3 green checks.

## 10. Completion rule
This work package closes only when each bounded work unit has an explicit status and exact evidence reference. AUD-022-F-001 may be marked ENGINEERING-VERIFIED only after new tests and exact-SHA evidence pass and corrected evidence is read back. Independent verification remains pending until the read-only Auditor independently reproduces the corrected result. Level 4 is not declared complete while any applicable exit criterion or governance blocker remains unresolved. Levels 5–8 remain out of scope.
