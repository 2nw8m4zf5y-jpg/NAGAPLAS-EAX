# NCVES Rev0.3 — Engineering-to-Auditor Handoff v5.2

**Status:** ROOT CAUSE IDENTIFIED / PIN SUCCESSOR CREATED / FULL EXACT-SHA CI PENDING / LEVEL4 NOT COMPLETE  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Parent SHA:** `cbb451f45517d3d2ddf1e54412a8beb520e3034d`  
**PR:** #214 OPEN / DRAFT / NOT MERGED

## 1. Failed successor run retained

Preflight Run #420 (`50800268000`) on `cbb451f45517d3d2ddf1e54412a8beb520e3034d` executed 286 regression tests:
- 284 passed, including the new all-250 Auditor-authority test.
- 2 failed because existing regression tests hardcoded manifest v2.99 and its former workflow blob SHA.
- The failure was not suppressed or reclassified. Full preflight stopped before the 250-case execution stages.

## 2. Root-cause correction

Created manifest v3.1, a successor to v3.0, with updated exact pins for:
- `test_fixture_authority.py`;
- `test_functional_runner.py`;
- `.github/workflows/ncves-rev03-preflight.yml`;
- the new `test_level4_250_case_authority_gate.py` remains pinned.

Updated tests now use manifest v3.1 and expect 84 total source pins. The workflow references v3.1 and includes it in the push path filter.

## 3. All-250 authority test

The new regression checks all 250 frozen register entries:
- 250 unique case IDs;
- 250 require an independent oracle;
- 250 name the Independent Auditor as oracle author;
- no trust root/registry means fail-closed lifecycle status;
- all Auditor counters and Owner acceptance remain zero.

This is not 250 semantic verdicts. It protects the independence boundary.

## 4. Next validation

A new exact-SHA full preflight and Required PR Validation are pending on the successor commit. If either fails, preserve the run, fix the root cause, and repeat. Do not send an acceptance claim to the Auditor until engineering gates pass.

NCVES Level 4 remains NOT COMPLETE. Independent Auditor semantic review, external trust provisioning, DEP-01 durable persistence/authority verification, and separate Owner acceptance remain outstanding.
