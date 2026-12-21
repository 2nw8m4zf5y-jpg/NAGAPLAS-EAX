# NCVES Rev0.3 DEP-01 Oracle Independence Matrix v0.2

**Status:** ENGINEERING_REFERENCE_VERIFIED_AT_FUNCTION_RETURN_BOUNDARY / AUDITOR_RETEST_PENDING / LEVEL4_BLOCKED  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Candidate:** `ba5d18c079c405920a242b22c1a7cc75abaf8127`  
**Manifest:** `NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.99.json` / blob `aedb50edc352c67e3b832a1eef1a2c5aa41a16c5`  
**CI:** Run #417 / `50790721505` / Job `156739999096`  
**Artifact:** `17433880007` / SHA-256 `84ef79d5d0c0cc84c748b7916a920890cf7cb8bdf45b51901d62fbaa02f9f66d`

## 1. Corrected execution scope

DEP-01 is explicitly bound to `GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS`. The production SUT boundary returns SCC/cyclic-edge projections and the complete original cyclic-edge records carried in each graph edge. The adapter exposes the returned raw records, normalized original records, observed edge IDs and a canonical read-back preservation flag.

This is a transient production function-return boundary claim. It is **not** a durable persistence claim.

## 2. SUT and reference-oracle observations

- SUT SCC projection: `[["A","B"]]`.
- SUT cyclic edge IDs: `NCVES-DEP-01-EDGE-A-TO-B`, `NCVES-DEP-01-EDGE-B-TO-A`.
- Complete original edge records: exact canonical read-back matches both frozen fixture records.
- `original_edges_verified=true`; `observed_edge_ids_verified=true`.
- Engineering reference oracle graph verdict: `PASS`.
- Overall DEP-01 decision: `BLOCKED`, because owner authority is not externally authenticated.
- Oracle type: Engineering reference oracle, algorithmically distinct from production Tarjan; it is not the Independent Auditor.

## 3. Adversarial and regression coverage

The final exact-SHA run passed:
- 285/285 Python regression tests.
- 89/89 registry integration tests.
- 31/31 F-022 adversarial API tests.
- 120/120 deterministic differential graph cases.
- Empty graph and parallel cyclic-edge record preservation.
- 1,500-node acyclic chain and 1,500-node cycle without recursion-limit failure.
- Malformed raw-edge input rejection.
- Tampered original-record detection.
- 250/250 automated preflight, 250/250 Level-2 replay and 250/250 Level-3 boundary checks.
- 83/83 exact source pins (26 implementation, 17 regression, 40 execution configuration).

## 4. Exact artifact evidence

The 829-entry CI artifact was downloaded and rehashed. Its computed SHA-256 matches GitHub's artifact digest exactly. The report contains 250/250 case-evidence hash matches and 250/250 fixture hash matches. Eight top-level report hashes were recomputed and recorded in `NCVES_REV03_CI_EVIDENCE_RECORD_RUN417_v0.1.json`.

## 5. Independence and common-mode limits

1. SUT and Engineering reference oracle consume the same frozen source-pinned fixture.
2. The reference oracle uses pairwise graph reachability rather than production Tarjan.
3. Original records are verified at the production function-return boundary; persistence is not exercised.
4. The owner decision record is Git-blob-pinned, but no external cryptographic trust root authenticates its author.
5. The Independent Auditor has not yet authored or executed the 250 independent semantic verdicts.

## 6. 250-case classification

The frozen register contains 250 test records, not 250 distinct SUT functions:
- 85 `SUT_EXECUTED`.
- 17 `CONTROL_OBSERVED`.
- 148 `SOURCE_CAPTURE_ONLY`.

All 250 records passed the automated preflight, Level-2 replay and Level-3 boundary checks. Functional summary remains 84 executed/pending independent oracle, 17 control/pending oracle, 148 source-only, and 1 DEP-01 blocked. Functional pass count is 0 and functional failure count is 0. Independent semantic acceptance remains 0/250; locator semantic support remains 0/17.

## 7. Remaining blockers

- Production trust root: `BLOCKED_NO_VERIFIABLE_TRUST_ROOT`.
- External evidence registry / monotonic checkpoint: not provisioned.
- Owner authority authentication: not verified.
- Independent Auditor verdicts: 0/250.
- Owner acceptance: not granted.
- F-023: partial; Code Owner Review disabled, no CODEOWNERS file, strict checks false, no negative main enforcement test.
- AUD-016-F-001: Documents PR #12 remains open/draft/unmerged; main readback still points to an earlier report.

**Conclusion:** DEP-01's original cyclic-edge record preservation is now engineering-verified at the transient SUT return boundary on the exact candidate SHA. The overall DEP-01 decision and NCVES Level 4 remain BLOCKED. Independent Auditor retest is required; Engineering does not self-certify it.
