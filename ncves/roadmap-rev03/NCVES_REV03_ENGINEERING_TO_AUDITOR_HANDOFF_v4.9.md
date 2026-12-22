# NAGAPLAS NCVES Rev0.3 — Engineering-to-Independent-Auditor Handoff v4.9

**Status:** READY_FOR_AUDITOR / ENGINEERING_250_CASE_PIPELINE_VERIFIED / LEVEL4_NOT_COMPLETE  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Created UTC:** 2026-12-21T12:08:00Z  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Exact full-preflight source SHA:** `842ac34c948d5508be8cb57b5b3736eb6eba0ce9`  
**Current branch head:** `901f566b8469da89a9aa16f5d4dffaa7bf79178b` (three documentation/evidence-only commits after the preflight SHA; no implementation or test source changes).  
**EAX PR #214:** OPEN / DRAFT / NOT MERGED.

> This v4.9 successor is the authoritative current handoff. It corrects stale Run #417/artifact pointers carried forward in v4.7/v4.8. Those prior records remain immutable and are superseded, not rewritten.

## 1. Exact-SHA CI evidence

- **NCVES Rev0.3 Automated Source Preflight Run #418:** ID `50796503521`, Job `156759632498`, SUCCESS on exact SHA `842ac34c948d5508be8cb57b5b3736eb6eba0ce9`.
  - Run: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50796503521
- **Required PR Validation Run #115:** ID `50797077350`, Job `156761555676`, SUCCESS on current PR head `901f566b8469da89a9aa16f5d4dffaa7bf79178b`.
  - Run: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50797077350
- Active execution manifest v2.99 blob: `aedb50edc352c67e3b832a1eef1a2c5aa41a16c5`.
- Frozen Master Test Register v0.3.2 blob: `d741c5604ab8c32c03fa821eda8a22b6624bafe9` (unchanged).

| Engineering gate | Result |
|---|---:|
| Python regression | 285/285 PASS |
| Registry integration | 89/89 PASS |
| F-022 adversarial API | 31/31 PASS |
| Automated 250-case preflight | 250/250 PASS |
| Level-2 evidence replay | 250/250 PASS |
| Level-3 oracle boundary | 250/250 PASS |
| Source pins | 83/83 VERIFIED |
| Case-evidence hashes | 250/250 VERIFIED |
| Fixture payloads | 250/250 materialized and validated |
| Persisted case observations | 250/250 |
| Persisted case evidence records | 250/250 |

## 2. Correct interpretation of the 250-case register

The frozen register contains 250 test records, not 250 distinct SUT functions. The frozen manifest's typed classes are preserved:

- 85 `SUT_EXECUTED`.
- 17 `CONTROL_OBSERVED`.
- 148 `SOURCE_CAPTURE_ONLY`.

Run #418 processed all 250 records, persisted 250 observations/evidence records, and passed the structural preflight, Level-2 replay and Level-3 boundary checks. It did **not** convert the 148 source-capture cases or 17 control observations into SUT execution.

Functional summary:
- 84 SUT cases: executed, independent oracle pending.
- 1 SUT case (DEP-01): overall BLOCKED.
- 17 control cases: oracle/semantic verdict pending.
- 148 source-capture cases: source evidence captured, not SUT executed.
- Independent semantic verdicts: 0/250.
- Independent acceptance: 0/250.
- Locator semantic verdicts: 0/17.
- Owner acceptance: 0.

The successful Level-2 and Level-3 checks are engineering evidence-integrity and boundary results. They are not independent semantic or Owner acceptance.

## 3. DEP-01 correction and remaining blocker

Execution scope: `GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS`.

Run #418 evidence confirms:
- SCC projection: `[["A","B"]]`.
- Both cyclic edge IDs are returned.
- Complete original cyclic-edge records match the frozen fixture at the production `cyclic_edges` function-return boundary.
- `original_edges_verified=true`.
- `observed_edge_ids_verified=true`.
- Engineering reference graph verdict: PASS.
- Overall DEP-01 decision: **BLOCKED** because Owner authority is not externally authenticated.

The production SCC traversal is iterative, avoiding recursion-depth failure on large graphs. Adversarial regression coverage includes empty graphs, parallel cyclic-edge records, malformed input, tampered original records, and large graph chain/cycle cases. The full Python regression and F-022 adversarial suites passed on the exact candidate.

**Explicit limitation:** durable persistence, reload and long-term storage integrity of original edge records were not tested. No storage guarantee is claimed. External Owner-authority authentication is also not established by a Git blob pin. These are not silently promoted to PASS.

## 4. Artifact custody and report hashes

Run #418 artifact:
- Name: `ncves-rev03-preflight-842ac34c948d5508be8cb57b5b3736eb6eba0ce9`
- Artifact ID: `17434608971`
- Entries: 829
- Size: 1,872,634 bytes
- GitHub SHA-256: `228f2c0cc003601c26b0398a6427053a3198414d023dc14ba7e2f6b944f5a540`
- Downloaded ZIP SHA-256 recomputed locally: `228f2c0cc003601c26b0398a6427053a3198414d023dc14ba7e2f6b944f5a540` (exact match).

Top-level report SHA-256:
- Auditor review packet v0.6: `be8c56cfb307488ac1f40cf33b3496aebe755333f6923e6e037d75a0a4e91957`.
- Automated preflight report v0.5: `8180e7ed7a65b1b14b467ba1a00e2ad85b7b6e2e8974ca6489db3aa0d5223ec9`.
- Fixture authority manifest v0.1: `b1347002556044cebb04a49dcfab57b827123908b4f8f8b40a49c1063f8f00c4`.
- Functional execution report v0.1: `9bd36a2ab4b65c1421928d945b30f071f12cc585b92aa79e1d073685e2d0e0f0`.
- Functional execution report v0.3: `f58e88ffece87dc7d4329c098406814022f60c5bb3c31d8d962361275d977057`.
- Level-2 replay report v0.1: `a355156cb7d16621138727eb493c6d6135f28a5720efd622f08760d7bacf4426`.
- Level-3 boundary report v0.1: `76e35381ea78b4a4746a0a359fb7631279fc89f353b50eef05bb21f98097ef2e`.
- Locator semantic review v0.3: `e5ee3f7be26dae33a36d76841fe921aa74d5d3dce8b9b8b7ccf7d7801b7f4ef8`.

Evidence record: `records/NCVES_REV03_CI_EVIDENCE_RECORD_RUN418_v0.1.json`.

## 5. Required Independent Auditor work

The Auditor must independently fetch and verify the exact sources and artifacts, not treat this handoff or Engineering's report as a verdict.

1. Re-fetch the 250 frozen register records, manifest v2.99, source pins and Run #418 artifact. Verify every identity and hash.
2. Independently assess all 250 records under their existing typed classifications. Do not fabricate SUT execution for source-only/control records.
3. Produce an independently authored, case-bound semantic oracle/verdict where the frozen register assigns Auditor authority. Retain NOT VERIFIED or BLOCKED where evidence is insufficient.
4. Independently re-challenge DEP-01 graph behavior and original cyclic-edge record preservation, including dropped, reversed, duplicated, parallel and tampered records, malformed inputs and large graphs.
5. Keep DEP-01 BLOCKED if Owner authority cannot be authenticated. Do not infer Owner authority from a Git blob, CI, PR state or Engineering statement.
6. Verify trust-root provisioning and external evidence registry requirements. Do not accept unsigned or self-asserted Auditor evidence.
7. Issue append-only per-case verdicts and stable finding updates. Independent verdict counters remain zero until actual independent verification is performed.

## 6. Open findings and blockers

- **AUD-022-F-001:** Engineering correction is verified at the production function-return boundary; independent Auditor retest pending; durable persistence not tested.
- **AUD-016-F-002:** Engineering correction CI-verified; independent Auditor verdict pending.
- **AUD-016-F-001:** remains OPEN pending authorized Documents PR #12 merge and exact main-branch INDEX/LATEST read-back; main was not changed.
- **F-023:** PARTIAL. Required status check and Last Push Approval enabled; Code Owner Review disabled; no CODEOWNERS file; strict freshness remains false; no repository settings were changed.
- **Production Auditor trust root:** `BLOCKED_NO_VERIFIABLE_TRUST_ROOT`; no production signing key or external trust anchor provisioned.
- **External evidence registry / monotonic checkpoint:** not provisioned.
- **Owner acceptance:** NOT GRANTED.
- **NCVES Level 4:** BLOCKED / NOT COMPLETE until the independent Auditor and trust prerequisites are resolved.

## 7. Authority and non-claims

PR #214 remains OPEN / DRAFT / NOT MERGED. The base is `engineering/ncves-audit015-f022-f023-level4-20261220`. No main branch, ICM-001, PR merge, release, deployment, secret, credential, signing key, trust root or repository/organization setting was changed.

Engineering's bounded 250-case pipeline is verified. Level 4 is **not** declared complete. No independent Auditor verdict, independent acceptance, durable persistence proof, production trust claim or Owner acceptance is claimed.
