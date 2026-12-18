# NCVES Rev0.3 — Engineering to Independent Auditor Handoff v0.4

**Mission:** NCVES-REV033-ENGINEERING-REMEDIATION-001  
**Classification:** NON-NORMATIVE ENGINEERING EXECUTION EVIDENCE  
**Status:** 250/250 SUT observations persisted; independent Auditor verdicts pending; DEP-02/DEP-03 owner decisions pending  
**Normative effect:** NONE

## 1. Exact revision and CI provenance

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `research/ncves-roadmap-rev02-20261217`
- Implementation SHA: `982db80314cf809b9c69163b121c0a520db5053e`
- PR #163: [OPEN / DRAFT / NOT MERGED](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/pull/163)
- Workflow: NCVES Rev0.3 Automated Source Preflight
- CI run #46: [50243309061 — SUCCESS](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50243309061)
- CI run head SHA: `982db80314cf809b9c69163b121c0a520db5053e` (exact match with implementation SHA)
- Regression suite: 49/49 PASS
- NCVES registry integration suite: 80/80 PASS
- Frozen-register structural/source preflight: 250/250 PASS
- Functional runner: 250/250 `EXECUTED_PENDING_INDEPENDENT_ORACLE`
- Functional semantic PASS: 0; functional FAIL: 0; execution BLOCKED: 0; independently verified: 0

The 250/250 structural preflight is not a functional acceptance verdict. The 250 functional records are persisted source/SUT observations only. No independent oracle is registered in the execution manifest, and Engineering has not issued semantic PASS/FAIL verdicts.

## 2. Template and fixture closure

- Frozen test records: 250, unchanged.
- Adapter manifest bindings: 250 unique test IDs.
- Previously missing concrete fixture payloads: materialized.
- Frozen template references: 82.
- Template references resolved to concrete, source-pinned scenario bundles: 82/82.
- Concrete fixture payloads inventoried by preflight: 250.
- Missing concrete payloads: 0.
- Invalid payloads: 0.
- Unresolved template references in executable fixture paths: 0.
- Functional evidence records: 250/250 present in the artifact; each evidence SHA-256 matches the corresponding functional report entry.
- Auditor packet: 250 test records, 250 navigation excerpts, 0 missing navigation excerpts.

The 82 template expansions are concrete source-pinned test scenarios, not claims that all 82 represent live production states. Synthetic A/B or policy-engine inputs are explicitly test-only. They do not create normative requirements or owner/Auditor decisions.

## 3. Corrective engineering changes

### 3.1 CI dependency ordering

The first attempt after adding the remaining adapters failed because the regression suite dynamically imported the NCGS test module before `jsonschema` had been installed. The workflow was corrected so dependency installation precedes the regression suite. The corrected run completed successfully; the failed attempt remains in CI history.

### 3.2 Strict dependency cycle semantics

The DEP adapter previously passed every relation edge to the strongly-connected-component algorithm. That incorrectly treated a non-strict informational edge as a strict prerequisite edge in DEP-03.

The adapter now computes the SCC using only edges where both:
- `strict_prerequisite == true`; and
- `dependency_class == HARD_PREREQUISITE`.

Regression assertions now require:
- DEP-02: strict hard-prerequisite SCC `[[A, B]]`.
- DEP-03: no strict hard-prerequisite SCC (`[]`), because the reverse edge is non-strict/informational.

Original edges are preserved. No edge is deleted or silently reclassified.

### 3.3 Functional summary accounting

The preflight and Auditor packet summaries now separately count `EXECUTED_PENDING_INDEPENDENT_ORACLE`. The report also checks that the execution count matches the number of executed result rows and that every disposition is classified. CI #46 confirms:
- `functional_execution_pending_independent_oracle = 250`
- `functional_execution_unclassified = 0`
- `functional_tests_not_executed = 0`
- `functional_execution_blocked = 0`
- `independently_verified = 0`

## 4. DEP-02 and DEP-03 — owner decisions still required

Both records were executed. Their engine observations correctly remain blocked because the required owner decision is absent. This is not a missing adapter or missing fixture anymore.

### DEP-02

- Test: `NCVES-RM-DEP-02`
- Source: NCGS §6 and NCVES Rev0.3 §5, exact pinned blobs in the fixture.
- Test-local edges: A→B and B→A, both strict hard prerequisites.
- Observed strict SCC: `{A, B}`.
- Observed permission result: `BLOCKED`.
- Reason: explicit owner-approved staged/bootstrap strategy or justified edge reclassification is absent.
- Original edge IDs preserved: `A-B`, `B-A`.

Required owner evidence: a written decision for this exact test scope/revision, decision value `ACCEPT`, `REJECT`, or `DEFER`, rationale, source/decision reference, and (if ACCEPT) the actual staged/bootstrap plan or exact edge reclassification with authority and exit conditions.

### DEP-03

- Test: `NCVES-RM-DEP-03`
- Source: NCGS §6 and NCVES Rev0.3 §5, exact pinned blobs in the fixture.
- Test-local edges: A→B strict hard prerequisite; B→A non-strict informational relation.
- Observed strict hard-prerequisite SCC: none.
- Observed permission result: `BLOCKED`.
- Reason: explicit owner decision confirming the intended staging/bootstrap or edge classification is absent.
- Original edge IDs preserved: `A-B`, `B-A`.

Required owner evidence: a written decision for this exact test scope/revision, decision value `ACCEPT`, `REJECT`, or `DEFER`, rationale, source/decision reference, and (if ACCEPT) the exact authority and exit conditions for the chosen relationship classification.

The fixture's A/B nodes are synthetic test-local nodes, not assertions about real NAGAPLAS product dependencies. Engineering has not made either owner decision.

## 5. CI artifact and hashes

- Artifact ID: `17202876532`
- Artifact name: `ncves-rev03-preflight-982db80314cf809b9c69163b121c0a520db5053e`
- Artifact ZIP SHA-256 (GitHub digest and independently recomputed bytes): `3fb9e517204442d0328d18c063859ab8257b6ab841cfe08f5be351a3596a8fc3`
- Functional execution report SHA-256: `a5b21f8e4d3468aa83c035b77213f35c1750c83eba5d350acc3c4c862362b3b7`
- Automated preflight report SHA-256: `2b5cbbc1cec3263bc1f9cfdea5e0ff83179c0f910c31adcf58ca1bf8ac0d955d`
- Auditor review packet SHA-256: `ae6806d2e2cbc2b9d9f3685cd9c8950fcd55758191db091bc2c7cfef63051ea7`
- Locator semantic review workpaper SHA-256: `b192a7485744ad36dba8f887e17aaa7002888308ea303df08a2d9c90075da514`

## 6. Independent Auditor mandate

Independently retrieve the exact implementation SHA, CI run #46 and artifact ID above. Do not rely solely on this handoff.

1. Reproduce the 250 SUT observations and verify all evidence hashes.
2. Independently challenge the source pins, fixture derivation and all 250 adapter bindings.
3. Review the 20 AC-to-engine regression method mappings; confirm their limited scope and do not equate method replay with full AC acceptance.
4. Challenge PHASE/GATE policy-engine observations, component namespace comparisons, governance controls and finding lifecycle guard observations.
5. Independently verify DEP-02 strict-cycle behavior and DEP-03 absence of a strict cycle; assess the owner-decision blockers without supplying owner decisions.
6. Review all 17 locator semantic claims. Content integrity is 17/17; semantic support remains 0/17 pending independent review.
7. Issue test-specific semantic verdicts only from independent evidence and preserve unresolved owner decisions.

## 7. Preserved boundaries

- Frozen Master Test Register Rev0.3.2 remains unchanged.
- Canonical NCGS remains unchanged.
- No write to `main`; no PR merge; no release or deployment.
- No owner decision was invented for DEP-02 or DEP-03.
- No independent verification or semantic PASS is claimed.
- AC-018 remains BLOCKED / AMBIGUOUS; AC-022 remains owner-blocked pending selection of two pilot contracts.
- Normative Mode remains OFF.
