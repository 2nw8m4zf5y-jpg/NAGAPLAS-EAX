# NAGAPLAS NCVES Rev0.3 — Engineering-to-Independent-Auditor Handoff v4.8

**Handoff status:** READY_FOR_AUDITOR / ENGINEERING_250_CASE_PIPELINE_VERIFIED / LEVEL4_NOT_COMPLETE  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Created UTC:** 2026-12-21T12:07:00Z  
**Engineering repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Engineering branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Exact code candidate tested:** `842ac34c948d5508be8cb57b5b3736eb6eba0ce9`  
**Active manifest:** `NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.99.json` / blob `aedb50c9d1c24c2b43e3b15b1ec02dd94f8c3dd1`  
**Frozen register:** `NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json` / blob `d741c5604ab8c32c03fa821eda8a22b6624bafe9`  
**CI Run #418:** `50796503521` / Job `156759632498` / SUCCESS on exact SHA `842ac34c948d5508be8cb57b5b3736eb6eba0ce9`  
**Required PR Validation #112:** `50796513182` / Job `156759663056` / SUCCESS on exact PR head `842ac34c948d5508be8cb57b5b3736eb6eba0ce9`  
**EAX PR #214:** OPEN / DRAFT / NOT MERGED

## 1. Handoff purpose and authority

Engineering has completed the bounded 250-case automated preflight, Level-2 replay, Level-3 boundary checks, exact source-pin checks, regression suites and artifact provenance checks on the exact candidate SHA above. This handoff requests the Independent Auditor's separate, read-only verification.

Engineering does **not** issue or impersonate any Independent Auditor verdict. No independent semantic acceptance is claimed. The Independent Auditor remains the authority for the 250 independent verdicts.

The request to wait until Level 4 is fully complete before handing off is incompatible with the current governing contract: all 250 independent semantic verdicts are assigned to the Independent Auditor and are themselves a Level-4 exit requirement. The correct sequence is Engineering evidence completion → Auditor independent verification → Level-4 closure decision. This package is therefore ready for the Auditor, but Level 4 is not marked complete.

## 2. Final exact-SHA engineering results

| Gate | Result |
|---|---:|
| Python regression | 285/285 PASS |
| Registry integration | 89/89 PASS |
| F-022 adversarial API | 31/31 PASS |
| Automated preflight | 250/250 PASS |
| Level-2 replay | 250/250 PASS |
| Level-3 oracle boundary | 250/250 PASS |
| Source pins | 83/83 VERIFIED |
| Case-evidence hashes | 250/250 VERIFIED |
| Fixture hashes | 250/250 VERIFIED |
| Artifact ZIP entries | 829 |
| Artifact SHA-256 | Verified from downloaded bytes against GitHub digest |

The exact artifact is `ncves-rev03-preflight-842ac34c948d5508be8cb57b5b3736eb6eba0ce9`, artifact ID `17434608971`, size 1,872,634 bytes, SHA-256 `228f2c0cc003601c26b0398a6427053a3198414d023dc14ba7e2f6b944f5a540`. All eight top-level report files were independently hashed and recorded in `NCVES_REV03_CI_EVIDENCE_RECORD_RUN418_v0.1.json`.

Four failed intermediate preflight attempts (#413–#416) were preserved in `NCVES_REV03_CI_FAILURE_ATTEMPT_LEDGER_v0.5.json`. Each failure was corrected in the next successor manifest. Run #418 is the fresh successful v2.99 candidate on the exact SHA recorded above. No failed attempt was deleted or rewritten.

## 3. Correct interpretation of the 250-case register

The frozen register contains 250 test records, not 250 distinct SUT functions:

- 85 `SUT_EXECUTED`.
- 17 `CONTROL_OBSERVED`.
- 148 `SOURCE_CAPTURE_ONLY`.

All 250 records passed the automated preflight, Level-2 replay and Level-3 boundary checks. The functional execution summary is 84 SUT cases executed/pending independent oracle, 1 DEP-01 case blocked, 17 control cases pending oracle, and 148 source-only cases. Functional pass count is 0 and functional failure count is 0. Independent semantic acceptance is 0/250; locator semantic support is 0/17.

Do not convert a Level-2/Level-3 technical PASS into a semantic or owner acceptance. Do not describe the 250 records as 250 fully executed product functions.

## 4. DEP-01 correction

The execution scope is now `GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS`. The production SUT boundary returns SCC/cyclic-edge projections and complete original cyclic-edge records. The adapter exposes the original raw records, normalized records, observed edge IDs and canonical read-back preservation flag.

On the final candidate:
- SCC projection: `[["A","B"]]`.
- Both cyclic edge IDs are returned.
- Complete original records match the frozen fixture exactly.
- `original_edges_verified=true`.
- `observed_edge_ids_verified=true`.
- Engineering reference graph verdict: PASS.
- Overall DEP-01 decision: BLOCKED because owner authority is not externally authenticated.

Adversarial coverage includes empty graphs, parallel cyclic-edge records, malformed raw input rejection, tampered original-record rejection, a 1,500-node acyclic chain and 1,500-node cycle. The production Tarjan traversal is iterative, avoiding recursion-depth failure.

**Boundary limitation:** original records are verified at the transient production function-return boundary. Durable persistence, reload and long-term storage integrity were not tested. Do not claim them.

## 5. Required independent Auditor work

The Auditor must re-fetch and independently verify the exact candidate and evidence, not rely on this handoff's summary.

1. Re-fetch candidate SHA `842ac34c948d5508be8cb57b5b3736eb6eba0ce9`, manifest v2.99 and frozen register v0.3.2. Verify all source-pin and artifact identities.
2. Independently inspect all 250 test records and preserve their three execution classes (85 SUT, 17 control, 148 source-only).
3. Author and execute independent semantic oracles for the assigned 250 records. For non-SUT records, assess the source/control evidence honestly; do not fabricate SUT execution.
4. Re-challenge DEP-01 original-edge record preservation, including record tampering, dropped/reversed/duplicate/parallel edges, malformed input, empty graph and large graph behavior.
5. Verify the exact artifact SHA-256 and the 250 case-evidence / fixture hash results.
6. Issue explicit per-case verdicts and append-only finding updates. Keep independent verdict count at 0 until each verdict is actually authored, executed and evidence-bound.
7. Preserve the BLOCKED result if the production trust root or owner-authority authentication remains unavailable. Do not create or infer a signing key.

## 6. Open findings and blockers

- **AUD-016-F-001:** remains OPEN until Documents PR #12 is merged by the owner and exact main-branch INDEX/LATEST read-back proves the current report is canonical. The Documents PR base is stale relative to live main; no rebase or merge was performed.
- **AUD-016-F-002:** engineering correction is CI-verified on the exact candidate; independent Auditor verdict pending.
- **AUD-022-F-001:** complete original cyclic-edge records are now engineering-verified at the production function-return boundary; independent Auditor retest pending. Durable persistence is outside the current claim.
- **F-023:** PARTIAL. Required status check and Last Push Approval are enabled; Code Owner Review remains disabled; no CODEOWNERS file was found; strict checks remain false; no negative main-enforcement test was executed. No repository settings were changed.
- **Production Auditor trust root:** `BLOCKED_NO_VERIFIABLE_TRUST_ROOT`. No production signing key or external trust anchor was provisioned.
- **External evidence registry / monotonic checkpoint:** not provisioned.
- **Owner acceptance:** NOT GRANTED.
- **NCVES Level 4:** BLOCKED / NOT COMPLETE until independent verdicts and trust prerequisites are resolved.

## 7. Exact evidence records

- `records/NCVES_REV03_CI_EVIDENCE_RECORD_RUN418_v0.1.json`
- `records/NCVES_REV03_CI_FAILURE_ATTEMPT_LEDGER_v0.5.json`
- `NCVES_REV03_DEP01_ORACLE_INDEPENDENCE_MATRIX_v0.2.md`
- `NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.99.json`
- `NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json`
- `NCVES_REV03_LEVEL4_PROGRESS_LEDGER_v2.1.json` (to be published in the same evidence-update batch)
- `NCVES_REV03_AUDIT017_FINDING_REMEDIATION_REGISTER_v0.3.json` (to be published in the same evidence-update batch)
- Documents report `NCVES-REPORT-027` (publication on PR #12 branch; main read-back remains pending)

## 8. Non-claims and protected boundaries

No PR was merged. No protected branch, release, deployment, secret, credential, trust root or repository/organization setting was changed. No owner acceptance, independent Auditor verdict, durable persistence proof or production trust claim is made. The product repository and `main` were not modified.

**Engineering verdict:** the scoped 250-case engineering pipeline and exact evidence checks PASS on the candidate SHA. **Overall Level-4 verdict:** BLOCKED pending the Independent Auditor's 250-case work and the production trust-root prerequisites.


## 9. Fresh exact-SHA execution update — Run #418

This successor handoff supersedes the prior Run #417 execution pointer; the prior handoff and evidence remain immutable.

- Exact source SHA: `842ac34c948d5508be8cb57b5b3736eb6eba0ce9`.
- Preflight workflow Run #418: `50796503521`, Job `156759632498`, SUCCESS.
- Required PR Validation Run #112: `50796513182`, Job `156759663056`, SUCCESS on the same PR head SHA.
- Active manifest v2.99 blob: `aedb50edc352c67e3b832a1eef1a2c5aa41a16c5`.
- Frozen register v0.3.2 blob: `d741c5604ab8c32c03fa821eda8a22b6624bafe9`.
- Python regression 285/285; registry integration 89/89; F-022 adversarial API 31/31.
- Preflight 250/250; Level-2 replay 250/250; Level-3 boundary 250/250.
- Source pins 83/83; all 250 case-evidence hashes and 250 fixture hashes verified.
- All 250 case observations and 250 case evidence records were persisted in the CI artifact.
- Artifact ID `17434608971`, 829 entries, 1,872,634 bytes. Downloaded ZIP SHA-256 recomputed as `228f2c0cc003601c26b0398a6427053a3198414d023dc14ba7e2f6b944f5a540`, matching the GitHub artifact digest.
- Run #418 evidence record: `records/NCVES_REV03_CI_EVIDENCE_RECORD_RUN418_v0.1.json`.

The fresh functional report preserves the registered 85/17/148 execution classes: 84 SUT cases remain pending independent oracle, 1 DEP-01 case remains BLOCKED, 17 control observations remain pending independent oracle, and 148 cases remain source-capture-only. Independent semantic acceptance remains 0/250; locator semantic verdicts remain 0/17.

DEP-01 engineering result remains limited to graph projection and complete original cyclic-edge records at the production function-return boundary. Graph verdict PASS; overall decision BLOCKED because Owner authority is not externally authenticated. Durable persistence is NOT TESTED. The Auditor must independently challenge this scope and must not infer storage guarantees.

No Level-4 completion, independent acceptance, Owner acceptance, production trust-root provisioning, PR merge, release or deployment is claimed.
