# NCVES Rev0.3 — Engineering-to-Auditor Handoff v5.6

**Status:** ENGINEERING PRE-AUDIT PIPELINE PASS ON EXACT SHA / LEVEL 4 OVERALL NOT COMPLETE  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Exact validated SHA:** `75b8cc6c2a1f118e8be167e5d36d065f856af531`  
**PR:** #214 OPEN / DRAFT / NOT MERGED

## 1. Exact-SHA engineering validation

Both required workflows passed on the same PR head SHA `75b8cc6c2a1f118e8be167e5d36d065f856af531`:

- NCVES Rev0.3 Automated Source Preflight Run #427 / `50801590315`: SUCCESS.
- NCVES Required PR Validation #125 / `50801599860`: SUCCESS; PR merge revision `6014c68`.

Run #427 results:
- Python regression: 287/287 PASS.
- Registry integration: 89/89 PASS.
- F-022 adversarial API: 31/31 PASS.
- Frozen-register preflight: 250/250 PASS.
- Level-2 replay: 250/250 PASS; 250/250 evidence hashes verified.
- Level-3 boundary: 250/250 PASS.
- Source pins: 84/84 VERIFIED.
- Fixtures: 250/250 materialized, 0 invalid.
- Auditor review packet: 250 records, 0 missing navigation excerpts.

## 2. DEP-01 source-locator hardening

A concrete defect was fixed: malformed `source_locator` entries could reach dictionary indexing and raise an uncontrolled `KeyError`. The adapter now fails closed for empty/missing locator arrays, non-object entries, missing/empty required locator fields, and malformed/non-canonical 40-hex Git SHA-1 values.

Four adversarial mutation variants were added. The updated regression suite passed 287/287. Active manifest v3.2 binds the changed adapter, tests and workflow to exact Git blob identities.

DEP-01 remains deliberately bounded:
- SCC projection and both complete original cyclic-edge records are verified at the production function-return boundary.
- Engineering reference graph verdict: PASS.
- Overall DEP-01 decision: BLOCKED because Owner authority is not externally authenticated.
- Durable graph persistence/reload is NOT TESTED.
- No edge deletion, reversal, weakening or relabelling is permitted.

## 3. Frozen 250-record disposition

Execution classes remain:
- 85 `SUT_EXECUTED`.
- 17 `CONTROL_OBSERVED`.
- 148 `SOURCE_CAPTURE_ONLY`.

Functional disposition:
- 84 SUT-executed cases await independent Auditor oracle verification.
- 17 control-observed cases await independent Auditor oracle verification.
- 148 source-capture-only cases have source/fixture evidence, not SUT functional execution.
- 1 DEP-01 case remains BLOCKED at the overall authority decision.

The 250/250 preflight, Level-2 and Level-3 results are engineering pipeline results, not 250 independent semantic verdicts. Independent semantic verdicts remain 0/250.

## 4. Artifact integrity

Artifact #17436574714 contains 829 entries and 1,872,286 bytes. The downloaded ZIP was independently rehashed; computed SHA-256 exactly matches GitHub's digest:

`b212de4bde378ccfdea65756291b45adb607b8bb7d41ea442e0cf53567365070`.

Evidence record:
`ncves/roadmap-rev03/records/NCVES_REV03_CI_EVIDENCE_RECORD_RUN427_v0.1.json`.

## 5. Engineering decision

**Engineering pre-audit pipeline: PASS on exact SHA. NCVES Level 4 overall: NOT COMPLETE.**

The Engineering-side changes and configured pre-audit gates are validated. Remaining Level-4 work requires independently authored/reproduced semantic oracles and signed lifecycle evidence for all 250 records, separately controlled trust-root and external-registry provisioning, and resolution/review of DEP-01's authority and persistence boundaries.

After the Auditor returns findings, Engineering resumes the same loop: investigate each finding, remediate, add adversarial/regression coverage, rerun exact-SHA CI, append successor evidence, and return for another independent audit. This handoff is not an Auditor verdict, Owner acceptance, PR merge, release or deployment.
