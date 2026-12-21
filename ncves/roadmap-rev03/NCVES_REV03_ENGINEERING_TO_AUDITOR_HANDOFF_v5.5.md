# NCVES Rev0.3 — Engineering-to-Auditor Handoff v5.5

**Status:** DEP-01 LOCATOR HARDENING + 250-CASE ENGINEERING PIPELINE PASS / LATEST-HEAD CI REVALIDATION PENDING / LEVEL4 NOT COMPLETE  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Previous exact validated SHA:** `cf9bb4420295c3bd78ac2beb09b3881e217d1353`  
**PR:** #214 OPEN / DRAFT / NOT MERGED

## 1. DEP-01 source-locator hardening

The SUT adapter now rejects:
- empty/missing `source_locator` lists;
- non-object locator entries;
- missing/empty source, repository, path, commit SHA or blob SHA;
- non-lowercase or non-40-hex Git SHA-1 values.

Adversarial tests cover empty list, null entry, missing required fields and malformed commit digest. The malformed-locator regression passed.

## 2. Full engineering run #425

Run #425 / `50801399746` / exact SHA `cf9bb4420295c3bd78ac2beb09b3881e217d1353`: SUCCESS.
Required PR Validation #123 / `50801407449` / same exact SHA: SUCCESS.

- Python regression: 287/287 PASS.
- Registry integration: 89/89 PASS.
- F-022 adversarial API: PASS.
- DEP-01 source-locator adversarial test: PASS.
- All-250 Independent Auditor authority/fail-closed test: PASS.
- Preflight: 250/250 PASS.
- Level-2 replay: 250/250 PASS.
- Level-3 boundary: 250/250 PASS.
- Source pins: 84/84 VERIFIED.
- Fixtures: 250/250 materialized, no invalid payloads.
- Case evidence hashes: 250/250 VERIFIED.

Artifact #17436663480 contains 829 entries. Downloaded and recomputed SHA-256:
`992b6ec41fb9d13f5e60cac770af06a5aaec706a4bd61c4902df6cbdafaaee22`, exactly matching GitHub's digest.

## 3. Frozen 250-case disposition

- 85 `SUT_EXECUTED`.
- 17 `CONTROL_OBSERVED`.
- 148 `SOURCE_CAPTURE_ONLY`.
- 84 SUT cases remain pending independent oracle.
- 17 control cases remain pending oracle.
- 148 source-only cases remain source-capture only.
- 1 DEP-01 remains BLOCKED.

All 250 records require Independent Auditor oracle authorship. The new authority test confirms this and verifies fail-closed behavior with zero Auditor/Owner lifecycle counters. Independent semantic verdicts remain 0/250.

## 4. Remaining Level-4 blockers

1. Revalidate the latest branch head after the manifest-v3.2 lineage correction.
2. Independent Auditor's full 250-case semantic review.
3. Separately provisioned production trust root and external evidence registry.
4. DEP-01 durable persistence/reload and external Owner-authority verification.
5. Auditor findings must be remediated, followed by another full exact-SHA engineering run and another independent audit.

**Decision:** Engineering has passed the configured full 250-case pipeline on Run #425. Overall NCVES Level 4 is still NOT COMPLETE. This handoff is not an Auditor verdict or Owner acceptance.
