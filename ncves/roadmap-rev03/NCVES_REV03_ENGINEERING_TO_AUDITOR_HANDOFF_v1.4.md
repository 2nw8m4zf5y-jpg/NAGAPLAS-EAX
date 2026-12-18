# NCVES Rev0.3.3 — Engineering-to-Auditor Handoff v1.4

Mission: NCVES-REV033-POST-AUDIT-REMEDIATION-001
Status: ENGINEERING REMEDIATION AND EVIDENCE INTEGRITY VERIFIED / INDEPENDENT AUDIT REQUIRED
Role boundary: ENGINEERING HANDOFF ONLY. This document issues no Auditor verdict.

## 1. Exact repository and source identities

### EAX

- Repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
- Branch: `research/ncves-roadmap-rev02-20261217`
- Reviewed branch HEAD at handoff preparation: `22377294938a37b314f151674843d20e4c0c72b4`
- Exact implementation SHA tested by CI #66: `1efd9b2f16b018897499b025e88eceeeb4c83be0`
- PR #163: OPEN / DRAFT / NOT MERGED
- A five-commit comparison from the tested implementation SHA to the reviewed branch HEAD contains documentation/evidence additions only; no implementation or test source files changed.

### Documents

- Repository: 2nw8m4zf5y-jpg/Documents
- Branch: `roadmaps/contract-roadmaps-bootstrap-20261217`
- PR #8: OPEN / DRAFT / NOT MERGED
- Roadmap path: `дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.3.md`
- Roadmap blob at handoff preparation: `2e35988e5a38b5519cf593f2404dcc3d35fe77f4`
- Candidate revision: Rev0.3.3 engineering synchronization addendum; DRAFT / NOT APPROVED / NON-NORMATIVE.
- Current synchronized sections before this handoff: §§22.11–22.13.

### Immutable source boundaries

- Canonical NCGS Rev0.3.2 source blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- Frozen NCVES Master Test Register Rev0.3.2 blob: `d741c5604ab8c32c03fa821eda8a22b6624bafe9`.
- Neither source is modified by this handoff.

## 2. Workstream 1 — local DEP remediation

Current Engineering implementation:
- AUD-DEP-01: edge-level metadata validator hardened.
- AUD-DEP-02: DEP-03 provenance binds original directions, relation/class/strictness, mapped edge and exact owner-decision identity/blob; fourteen corruption variants rejected.
- AUD-DEP-03: DEP-02 A0 -> B -> A1 staged execution with persisted read-back; all 19 scenarios evaluated against their expected safe-state outcomes.

Exact tested implementation SHA: `1efd9b2f16b018897499b025e88eceeeb4c83be0`.

CI #66:
- Run ID `50256663272`, SUCCESS.
- Regression: 57/57 PASS.
- Registry integration: 80/80 PASS.
- Structural/source-identity preflight: 250/250 PASS.
- Artifact ID `17207674085`.
- Artifact ZIP SHA-256: `263e328c6354c5df020e88603373ada0a5d0978da19673c4ebb7acd06ad388d3`.

The 19 DEP-02 stage-scenario decisions are 1 PASS, 6 BLOCKED and 12 FAIL as expected scenario outputs. The BLOCKED/FAIL negative cases are expected fail-closed decisions, not failed CI tests.

Engineering-side artifact recheck:
- ZIP SHA-256 independently recalculated in the Engineering session and matched GitHub metadata.
- 250/250 evidence hashes, fixture IDs, fixture raw hashes, payload hashes and evidence/fixture source revisions matched.
- 0 missing members or mismatches.
- 250/250 evidence records have `oracle_result = null`.

**Auditor obligation:** independently reproduce and challenge the three fixes on the exact implementation SHA. Engineering does not close its own findings.

## 3. Workstream 2 — all 250 frozen cases

Run #66 generated 250 source-grounded SUT observations. The artifact integrity recheck confirms the 250 evidence and fixture records are present and internally hash-consistent.

Case-family inventory:
- NCGS obligation candidates: 138.
- Acceptance criteria: 22 (including cases whose current owner-decision boundary is intentionally BLOCKED).
- Component comparisons: 20.
- Adversarial locators: 17.
- Phase cases: 14.
- Gate cases: 12.
- Finding lifecycle cases: 10.
- CG principle cases: 10.
- Governance cases: 4.
- Dependency cases: 3.
- Total: 250.

Current result:
- SUT observations: 250/250 EXECUTED_PENDING_INDEPENDENT_ORACLE.
- Functional PASS: 0.
- Functional FAIL: 0.
- Independent verification: 0/250.
- All 250 evidence records have `oracle_result = null`; execution-adapter manifest v0.7 does not register independent oracle bindings.

**Auditor obligation:** independently retrieve the frozen register and exact source revisions; construct or identify a genuinely independent oracle for each case; reproduce the behavior and evaluate each frozen acceptance condition; issue one evidence-bound verdict per case. Do not treat adapter execution, fixture expectations, existing regression assertions or the navigation packet as the independent oracle.

## 4. Workstream 3 — 17 locator semantic claims

Current Engineering evidence:
- Locator content integrity: 17/17.
- Semantic support verified by the generated workpaper: 0/17.
- Semantic verdicts pending: 17/17.
- The primary prior audit distribution remains preserved: 2 supported, 13 partially supported, 1 unsupported and 1 source mismatch. The current Engineering crosswalk does not overwrite that audit distribution.

**Auditor obligation:** issue an individual semantic verdict for ADV-01…ADV-17 against the exact locator source, frozen scenario, source trigger, current candidate clause and governing roadmap text. For each, record exact source support, semantic sufficiency, mismatch/ambiguity, disposition and evidence.

ADV-01 remains a source/scenario mismatch: the frozen scenario says “NCVES changes during active NCVES research”, while the pinned source trigger says “NCGS changes during active NCVES research”. The formal Change Request and successor-register candidate remain DRAFT / NOT APPROVED / NOT FROZEN / PENDING OWNER DECISION. Do not rewrite the frozen Rev0.3.2 register or silently treat the mismatch as resolved.

## 5. NCGS 138-candidate / 283-atom semantic review

Engineering source-anchor recalculation:
- Canonical NCGS source blob equals the EAX snapshot blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- Candidate source-line matches: 138/138.
- Context-line matches: 1,739/1,739.
- Atom source pin/revision/line identity checks: 283/283.
- Atom excerpt text matches after documented normalization: 282/283.
- 103/283 atoms have normative strength UNSPECIFIED.
- 64/283 atoms are ambiguity-flagged.
- NCGS-REQ-0039 is the list marker “6.”, not a separately established obligation.
- NCGS-REQ-0040 describes a contract-family level and has UNSPECIFIED normative strength.

**Auditor obligation:** review all 138 candidates and 283 atoms for normative strength, atomicity, actor/action, conditions, exceptions, applicability, context and source support. Specifically disposition NCGS-REQ-0039 and NCGS-REQ-0040. Do not amend canonical NCGS.

## 6. Additional required review dimensions

- 10 CG principles and their applicability/source mappings.
- 20 versioned component comparisons and the ODR-NCVES-001 boundary.
- 20 AC-to-engine test method mappings; the broader AC inventory contains 22 cases, including reserved blocked boundaries.
- 14 phase and 12 Gate scenarios, without treating synthetic policy-engine outputs as phase/Gate acceptance.
- 10 finding lifecycle cases and 4 governance cases.
- DEP-02/DEP-03 graph semantics, provenance and stage guards.
- Oracle independence, source independence, evidence freshness, persistence/read-back and cross-repository synchronization.

## 7. Owner-reserved blockers and authority limits

- ADV-01 change request: owner decision pending.
- AC-018: remains BLOCKED / AMBIGUOUS under ODR-NCVES-002.
- AC-022: ODR-NCVES-004 authorizes only the NCGS Rev0.3.2 pilot; a second contract is not selected. Do not infer the required owner scope decision.
- General Phase B remains CLOSED.
- Normative Mode remains OFF under ODR-NCVES-005.
- PR #163 and Documents PR #8 remain OPEN / DRAFT / NOT MERGED.
- No canonical NCGS edit, frozen-register edit, production dependency assertion, merge, release or owner acceptance is authorized by this handoff.

## 8. Required Auditor deliverables and finite closeout

1. Exact source/commit/blob and artifact provenance confirmation.
2. Independent verdict for AUD-DEP-01, AUD-DEP-02 and AUD-DEP-03 on the exact implementation SHA.
3. A 250-row case matrix with independent oracle identity, procedure, expected/actual result, evidence reference and per-case verdict.
4. Seventeen individual locator semantic verdicts.
5. A 138-candidate / 283-atom semantic review matrix, including explicit NCGS-REQ-0039 and NCGS-REQ-0040 dispositions.
6. Separate verdicts for the 10 CG principles, 20 component comparisons, 20 AC method mappings, 14 phase cases, 12 Gate cases, 10 finding cases and 4 governance cases.
7. Exact unresolved owner decisions, source mismatches, failures and blockers.
8. A finite overall verdict that distinguishes VERIFIED, NOT VERIFIED, BLOCKED, FAILED and owner-reserved items. Do not issue overall NCVES PASS while any mandatory gate remains unresolved.

Engineering execution, green CI, artifact integrity and source-anchor equality do not constitute independent semantic acceptance. The Auditor must remain a separate role and must inspect the exact current source revisions before issuing verdicts.

