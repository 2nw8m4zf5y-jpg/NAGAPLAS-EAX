# NCVES Rev0.3 — Engineering-to-Auditor Handoff v5.9

**Status:** ENGINEERING PRE-AUDIT PIPELINE PASS ON EXACT SHA / LEVEL 4 OVERALL NOT COMPLETE  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Latest validated implementation SHA:** `8579fb219aa1b6b366deb6fe49f1f84717da0c6a`  
**PR:** #214 OPEN / DRAFT / NOT MERGED

## 1. Latest exact-SHA validation

- Automated Source Preflight Run #434 / `50804750197`: SUCCESS.
- Required PR Validation #132 / `50804763254`: SUCCESS.
- Both were run against `8579fb219aa1b6b366deb6fe49f1f84717da0c6a`.
- Python regression 289/289 PASS; registry integration 89/89 PASS; preflight 250/250 PASS; Level-2 250/250 PASS; Level-3 250/250 PASS; source pins 84/84 VERIFIED.
- Artifact #17439591070: 829 entries, 1,872,791 bytes. GitHub and downloaded ZIP SHA-256 match: `854e41ca431b1b9b42ddef5f9154f86587d97a30719602053a2a1d03cf8b697f`.
- Run #433 failure is preserved. Its two failing assertions exposed stale v3.2 manifest references in regression tests; successor commit updated those references and exact blob pins before Run #434.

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

The v3.3 successor additionally validates that the delegated `decision` field is an object before field access and rejects missing or malformed decision identity/actor fields. Adversarial regressions are included in the 289/289 Python suite. This closes the newly found uncontrolled exception path only; it does not authenticate Owner authority.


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

This v5.9 handoff and Level-4 record v1.2 are monotonic successors. They preserve the Run #434 evidence and the failed Run #433 diagnostic without rewriting earlier records.


This v5.8 handoff and Level-4 record v1.1 are monotonic successors. They preserve the Run #429 evidence and clarify the prior version-label collision without altering historical records.
