# NAGAPLAS Independent Auditor Handoff v3.9
## NCVES Level 4 — AUD-022-F-001 / DEP-01 and F-023

**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Engineering branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Tested source SHA:** `fb3a558af03ed4d80b0bc3c6aad95df48b82ea10`  
**Tree SHA:** `f542b0630c80cccca29cfe0cd872ce0e9dbcff9e`  
**Manifest:** `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.77.json` revision 2.77, blob `62051d335bedc0269bc328a73fe54548b0ce8b5e`  
**PR #214:** OPEN / DRAFT / NOT MERGED; head `fb3a558af03ed4d80b0bc3c6aad95df48b82ea10`; base `engineering/ncves-audit015-f022-f023-level4-20261220` at `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.

## Auditor authority requested

Read-only independent retest of the engineering correction against the exact SHA above. Do not implement the finding in the Auditor role. Do not infer acceptance from Engineering CI.

## DEP-01 source-level correction

The prior adapter echoed fixture records into `observation.original_edges` and derived observed IDs from the same fixture. This did not prove that the production SUT preserved original records.

The corrected adapter:
- invokes the production dependency graph path;
- records the returned SCC and cyclic-edge projections;
- does not publish fixture records as observed original records;
- explicitly reports `original_edge_preservation_status=NOT_VERIFIED`.

The inspected SUT API exposes SCC/cyclic-edge projections, not complete original edge records or a persisted record containing all original metadata. Whether another product path exists remains UNKNOWN.

The frozen fixture was not changed. Its expected original-edge fields remain in place. The functional runner and independent Level-2 replay exclude only the unobservable original-record fields from SUT-output comparison and require explicit NOT_VERIFIED status.

## Independent verification target

Please independently determine:
1. whether the actual SUT invocation and output path are correctly identified;
2. whether the adapter reports only genuine SUT output;
3. whether the graph oracle is independent of the production SCC implementation;
4. whether the adversarial tests challenge the true observation boundary;
5. whether the explicit NOT_VERIFIED classification is correct and fail-closed;
6. whether any product-level persisted record can establish complete original-edge preservation;
7. whether the engineering evidence is correctly bound to the exact SHA and artifact.

Do not close AUD-022-F-001 merely because graph-output tests pass. Original-record preservation remains NOT VERIFIED.

## Adversarial regression matrix

Tests exercise direction reversal, source/target mutation, relation-type mutation, dependency-class mutation, strictness mutation, edge-ID substitution, unknown insertion, duplicate insertion, missing input, missing cyclic output, cyclic-ID substitution, fabricated original-edge claims, malformed graph, owner-decision blob mismatch and metadata-pass/graph-semantic disagreement.

## Exact engineering evidence

- Preflight Run #351: `50731086392`, job `156544900094`, SUCCESS.
- Required PR validation #64: `50731091303`, job `156544915724`, SUCCESS.
- PR merge-ref SHA: `5058337897313dd28f4d1b2c4562a89760ac7784`.
- Python regression: 263/263.
- Registry integration: 89/89.
- F-022 adversarial API: 31/31.
- Preflight: 250/250.
- Level-2 replay: 250/250.
- Level-3 boundary: 250/250.
- Source pins: 82/82.
- Artifact #17408311743, 1,868,661 bytes, 829 entries.
- GitHub and recomputed ZIP SHA-256: `3de26b558c7f66c4ff408cd9f2aeeddd5cb703fd88e378e2b0dc1609f714a838`.
- Report hashes: 5/5.
- Case evidence hashes: 250/250.
- Fixture hashes: 250/250.
- F-022 evidence hashes: 31/31.
- DEP-01 case evidence SHA-256: `9fe44cb0bfd11aa8f83d71ebe68358666270d383b4e8e57b96a58f135bae0ead`.

## F-023 live readback

Ruleset #30025420 is active. Required status check `NCVES required PR validation` (integration 15368), one approval, stale-approval dismissal, Last Push Approval, review-thread resolution, deletion protection and non-fast-forward protection are enabled. No bypass actors. Code Owner Review is disabled.

PR #214 targets an engineering branch, not main. The PR validation run is not proof of effective merge protection on main. F-023 remains PARTIAL / NOT CLOSED.

## Residual blockers

- Original-edge record preservation: NOT VERIFIED.
- Independent semantic acceptance: 0/250.
- Locator semantic support: 0/17.
- Independent Auditor verdict: NOT EXECUTED.
- Production Auditor trust root: NOT PROVISIONED.
- External Auditor-controlled WORM registry: NOT PROVISIONED.
- Owner acceptance: NOT GRANTED.
- A–Z baseline: unavailable; no state transitions made.

**Requested Auditor verdict:** independently classify the graph correction, original-record observability boundary, evidence provenance and remaining blockers. Preserve all prior evidence append-only.
