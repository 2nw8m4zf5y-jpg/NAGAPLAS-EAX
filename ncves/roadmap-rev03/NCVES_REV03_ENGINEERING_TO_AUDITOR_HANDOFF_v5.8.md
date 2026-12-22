# NCVES Rev0.3 — Engineering-to-Auditor Handoff v5.8

**Status:** ENGINEERING PRE-AUDIT PIPELINE PASS ON EXACT SHA / LEVEL 4 OVERALL NOT COMPLETE  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Latest validated implementation SHA:** `1bcb769c46a1401aaa7c144b7f3511499200471d`  
**PR:** #214 OPEN / DRAFT / NOT MERGED

## 1. Latest exact-SHA validation

- Automated Source Preflight Run #429 / `50802107498`: SUCCESS.
- Required PR Validation #127 / `50802114995`: SUCCESS.
- Both were run against PR head `1bcb769c46a1401aaa7c144b7f3511499200471d`; PR merge revision `c467ccf`.

Run #429:
- Python regression 287/287 PASS.
- Registry integration 89/89 PASS.
- F-022 adversarial API 31/31 PASS.
- Preflight 250/250 PASS.
- Level-2 replay 250/250 PASS; 250/250 evidence hashes verified.
- Level-3 boundary 250/250 PASS.
- Source pins 84/84 VERIFIED.
- Fixtures 250/250 materialized, 0 invalid.

Artifact #17437948391: 829 entries, 1,872,319 bytes. Downloaded digest matches GitHub:
`af7ff9f4b33f47fbfed329181e84afe146ea4f1474646816f650cb8280ed60aa`.

## 2. DEP-01

Malformed source locators now fail closed for empty lists, non-object entries, missing/empty required fields and malformed/non-canonical 40-hex Git SHA-1 values. Four adversarial mutation variants are covered by the 287/287 regression suite.

SCC projection and complete original cyclic-edge records are engineering-reference verified at the production function-return boundary. Overall DEP-01 remains BLOCKED because Owner authority is not externally authenticated. Durable graph persistence/reload is NOT TESTED. No edge deletion, reversal, weakening or relabelling is permitted.

## 3. All 250 frozen records

- 85 `SUT_EXECUTED`.
- 17 `CONTROL_OBSERVED`.
- 148 `SOURCE_CAPTURE_ONLY`.
- 84 SUT cases await independent Auditor oracle verification.
- 17 control cases await independent Auditor oracle verification.
- 148 source-only cases remain source-capture only.
- 1 DEP-01 case remains BLOCKED.

The 250/250 preflight, Level-2 and Level-3 results are engineering pipeline results, not independent semantic verdicts. Independent semantic verdicts remain 0/250.

## 4. Decision and next phase

**Engineering pre-audit pipeline: PASS. NCVES Level 4 overall: NOT COMPLETE.**

The engineering implementation, adversarial regression and configured 250-record pre-audit pipeline are validated. The remaining work is independent Auditor-authored/reproduced semantic verification and signed lifecycle evidence for all 250 records, externally controlled trust-root and registry provisioning, and review/resolution of DEP-01 authority and persistence boundaries.

After Auditor findings, Engineering must continue the loop: investigate, remediate, add adversarial/regression coverage, rerun full exact-SHA CI, append successor evidence, and return for another independent audit. This is not an Auditor verdict, Owner acceptance, PR merge, release or deployment.

## 5. Append-only lineage note

This v5.8 handoff and Level-4 record v1.1 are monotonic successors. They preserve the Run #429 evidence and clarify the prior version-label collision without altering historical records.
