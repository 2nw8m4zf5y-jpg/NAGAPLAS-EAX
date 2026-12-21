# NCVES Rev0.3 — Engineering-to-Auditor Handoff v5.7

**Status:** ENGINEERING PRE-AUDIT PIPELINE PASS ON EXACT SHA / LATEST DOCUMENTATION SUCCESSOR REVALIDATION PENDING / LEVEL4 NOT COMPLETE  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Latest previously validated code SHA:** `649c2fdd5cea2dc6ac48f4a91a8aa09ad693e1df`  
**PR:** #214 OPEN / DRAFT / NOT MERGED

## 1. Latest full engineering validation

Run #428 / `50801978660` and Required PR Validation #126 / `50801986089` both passed on exact SHA `649c2fdd5cea2dc6ac48f4a91a8aa09ad693e1df`.

- Python regression: 287/287 PASS.
- Registry integration: 89/89 PASS.
- F-022 adversarial API: PASS.
- DEP-01 malformed source-locator adversarial test: PASS.
- All-250 Independent Auditor authority/fail-closed regression: PASS.
- Preflight: 250/250 PASS.
- Level-2 replay: 250/250 PASS.
- Level-3 boundary: 250/250 PASS.
- Source pins: 84/84 VERIFIED.
- Fixtures: 250/250 materialized.
- Case evidence hashes: 250/250 VERIFIED.

## 2. Artifact integrity

Artifact #17438840165 contains 829 entries. Downloaded ZIP SHA-256 was recomputed and matches GitHub's digest exactly:

`0af12097f77f38ba9f0dc2eb7af3e8828b10f03739be30a0d0d59d0e17395a3a`.

Evidence record:
`ncves/roadmap-rev03/records/NCVES_REV03_CI_EVIDENCE_RECORD_RUN428_v0.1.json`.

## 3. DEP-01 hardening and remaining boundary

The adapter rejects malformed source locators: empty/missing arrays, non-object entries, missing/empty source/repository/path/commit/blob fields, and non-canonical 40-hex Git SHA-1 values. Four adversarial mutation variants pass.

SCC projection and complete original cyclic-edge records are engineering-reference verified at the production function-return boundary. Durable persistence/reload is NOT TESTED. External Owner authority is not authenticated. DEP-01 overall remains BLOCKED.

## 4. All 250 frozen records

Execution classes:
- 85 `SUT_EXECUTED`.
- 17 `CONTROL_OBSERVED`.
- 148 `SOURCE_CAPTURE_ONLY`.

All 250 require an Independent Auditor-authored oracle. The new all-250 authority test verifies this and the fail-closed behavior. Independent semantic verdicts remain 0/250; Owner acceptance remains 0.

The 250/250 preflight, Level-2 and Level-3 results are engineering pipeline results, not independent semantic acceptance.

## 5. Engineering decision

Engineering's configured pre-audit pipeline passes on Run #428. NCVES Level 4 overall remains NOT COMPLETE.

The next stage is the Independent Auditor's full 250-case semantic verification, with separately provisioned production trust root and external evidence registry. After Auditor findings, Engineering will remediate each confirmed issue, add adversarial/regression coverage, rerun full exact-SHA CI, append successor evidence, and return for another independent audit cycle.

No PR merge, protected/default branch write, release, deployment, Owner acceptance or production trust provisioning is claimed.
