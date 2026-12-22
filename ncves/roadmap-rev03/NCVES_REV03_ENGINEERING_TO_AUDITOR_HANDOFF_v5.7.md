# NCVES Rev0.3 — Engineering-to-Auditor Handoff v5.7

**Status:** ENGINEERING PRE-AUDIT PIPELINE PASS ON EXACT SHA / LEVEL 4 OVERALL NOT COMPLETE  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Exact validated SHA:** `1bcb769c46a1401aaa7c144b7f3511499200471d`  
**PR:** #214 OPEN / DRAFT / NOT MERGED

## 1. Latest exact-SHA engineering validation

Both required workflows passed on the same PR head SHA `1bcb769c46a1401aaa7c144b7f3511499200471d`:

- NCVES Rev0.3 Automated Source Preflight Run #429 / `50802107498`: SUCCESS.
- NCVES Required PR Validation #127 / `50802114995`: SUCCESS; PR merge revision `c467ccf`.

Run #429 results:
- Python regression: 287/287 PASS.
- Registry integration: 89/89 PASS.
- F-022 adversarial API: 31/31 PASS.
- Frozen-register preflight: 250/250 PASS.
- Level-2 replay: 250/250 PASS; 250/250 evidence hashes verified.
- Level-3 boundary: 250/250 PASS.
- Source pins: 84/84 VERIFIED.
- Fixtures: 250/250 materialized, 0 invalid.
- Auditor review packet: 250 records, 0 missing navigation excerpts.

The artifact #17437948391 contains 829 entries and 1,872,319 bytes. Its downloaded ZIP digest was independently recomputed and matches GitHub:
`af7ff9f4b33f47fbfed329181e84afe146ea4f1474646816f650cb8280ed60aa`.

## 2. DEP-01

Malformed source locators now fail closed for empty lists, non-object entries, missing/empty required fields and malformed/non-canonical 40-hex Git SHA-1 values. Four adversarial mutation variants are covered. The updated 287-test regression suite passes.

The graph result remains narrowly scoped:
- SCC projection and both complete original cyclic-edge records verified at the production function-return boundary.
- Engineering reference graph verdict: PASS.
- Overall DEP-01 decision: BLOCKED because Owner authority is not externally authenticated.
- Durable graph persistence/reload: NOT TESTED.
- No edge deletion, reversal, weakening or relabelling.

## 3. Frozen 250-case disposition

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

## 4. Engineering decision

**Engineering pre-audit pipeline: PASS on exact SHA. NCVES Level 4 overall: NOT COMPLETE.**

The Engineering-side implementation, adversarial regressions and configured pre-audit pipeline are validated on Run #429 and Required PR Validation #127. Remaining Level-4 work requires independent Auditor-authored/reproduced semantic oracles and signed lifecycle evidence for all 250 records, externally controlled trust-root and registry provisioning, and resolution/review of DEP-01 authority and persistence boundaries.

After Auditor findings are returned, Engineering continues the same loop: investigate, remediate, add adversarial/regression coverage, rerun exact-SHA CI, append successor evidence, and return for another independent audit. This handoff is not an Auditor verdict, Owner acceptance, PR merge, release or deployment.
