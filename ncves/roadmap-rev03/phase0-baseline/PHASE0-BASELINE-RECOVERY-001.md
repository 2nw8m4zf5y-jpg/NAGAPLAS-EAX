# NCVES Phase 0 — Baseline Recovery Report

**Mandate:** NCVES-L4-DEEP-RESEARCH-ENGINEERING-2026-12-23 v2.0  
**Report:** PHASE0-BASELINE-RECOVERY-001  
**Status:** PHASE 0 IN PROGRESS / NOT ACCEPTED  
**Mode:** READ-ONLY investigation; evidence-only publication  
**Created:** 2026-12-23

## 1. Authority and change boundary

No product implementation, normative contract, frozen register, main branch, merge, or Level 5 transition was changed by this investigation. This report and its six source-hash inventory files are evidence-only additions on a new research branch.

## 2. Exact source baseline

- NAGAPLAS-EAX working source branch: `engineering/ncves-l4-master-mandate-20261223`
- Exact source commit: `aab6406972044428e6981d88fd54c68876e7bdb9`
- Active manifest: `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.32.json`
- Active manifest Git blob SHA: `5387b65e28ecb7d0af38d9cd98def9c67079f058`
- Frozen Master Test Register v0.3.2 Git blob SHA: `d741c5604ab8c32c03fa821eda8a22b6624bafe9`
- NCGS Rev0.3.2 Git blob SHA: `2eab2b84e087d60aba96e736aa000d7ae119d95d`
- Documents working branch observed at baseline: `engineering/ncves-l4-master-mandate-20261223`, HEAD `8792cb6bf7fa5dd5a553196a59c50ccc217420fb`.

## 3. Source pin and SHA-256 inventory

The v4.32 manifest contains 99 source-pin group entries across 96 unique paths:
- implementation: 30 entries;
- regression tests: 24 entries;
- execution configuration: 45 entries;
- duplicate paths across groups: 3;
- unique paths: 96.

All 96 unique files were fetched from the exact source branch. Each fetched file's Git blob SHA-1 matched the corresponding manifest pin (96/96). SHA-256 was independently computed over the UTF-8 bytes returned for each exact file and saved in six machine-readable inventory parts, 16 unique files per part.

**Manifest self-consistency finding:** `successor_change_summary_v4_32.source_pin_inventory` states 31/25/46 (102 entries), while the actual three pin maps contain 30/24/45 (99 entries). The actual maps resolve to 96 unique paths. This discrepancy is recorded as a baseline finding and has not been corrected in the manifest.

Inventory paths:
- `ncves/roadmap-rev03/phase0-baseline/source-sha256/part-01.json`
- `ncves/roadmap-rev03/phase0-baseline/source-sha256/part-02.json`
- `ncves/roadmap-rev03/phase0-baseline/source-sha256/part-03.json`
- `ncves/roadmap-rev03/phase0-baseline/source-sha256/part-04.json`
- `ncves/roadmap-rev03/phase0-baseline/source-sha256/part-05.json`
- `ncves/roadmap-rev03/phase0-baseline/source-sha256/part-06.json`

Each inventory part binds repository, ref, exact source commit, manifest blob SHA, path, Git blob SHA-1, computed SHA-256, byte length, and Git-blob verification result.

## 4. Run #581 exact-head result

- Workflow run: #581 / run ID `51332788738`
- Exact head: `aab6406972044428e6981d88fd54c68876e7bdb9`
- Artifact ID: `17662751361`
- Artifact ZIP size: 2,096,169 bytes
- Artifact SHA-256 recomputed from downloaded original ZIP: `822e1a3c607da883ff1fbb3772b196466fc6a2c287d4218b04ead6d59c0ba274`
- Artifact inspection: 835 ZIP entries; CRC clean; JSON parse checks clean; 250/250 evidence file hashes and 250/250 fixture hashes matched the forensic matrix; 250 unique case IDs.

Run #581 matrix:
- 250 cases total;
- 233 `SUT_EXECUTED`;
- 17 `CONTROL_OBSERVED`;
- 148 cases have only `STRUCTURAL_NCGS_TRACEABILITY_ONLY` scope;
- 84 ordinary SUT cases have `UNDECLARED` execution scope;
- one DEP-01 graph case has `GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS` scope;
- 249 Oracle statuses `NOT_REGISTERED`;
- one Engineering reference Oracle only;
- 250 semantic verdicts `NOT_ISSUED`;
- 0 independently accepted cases;
- 0 Owner acceptances.

The historical 85 SUT count reconciles as 84 ordinary SUT cases plus the single DEP-01 graph case. The 148 structural cases are not semantic PASS results.

## 5. Historical PR #226 CI review

PR #226 is OPEN / DRAFT / NOT MERGED. The branch history contains exactly 83 workflow runs:
- 42 NCVES Rev0.3 preflight runs: 2 success, 40 failure;
- 41 GigaChat Issue Runner runs: all reported success by GitHub Actions.

The 40 failed preflight runs break down by failed workflow step:
- 28 failed at preflight regression tests;
- 10 failed while recording SUT observations;
- 2 failed at Level-2 artifact replay.

Representative exact log findings:
- Run #547: regression tests failed because the manifest schema required `SOURCE_CAPTURE_ONLY`, while the test assertion expected an explicit zero-count class and observed only the two non-zero classes; another assertion had a stale hard-coded expected blob SHA.
- Run #521: regression tests attempted to open `NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.29.json`, which was absent at that commit, producing 10 errors.
- Run #558: source pin mismatch for `adapters/remaining.py`; expected `67bf9921831ca1e2b6f72db0c5fa6c3a36aafb2d`, actual pinned source `099d8e054da43c0e6c7a471320ddbbc183aa9fea`.
- Run #553: Level-2 verifier source-pin mismatch was observed in the job log.
- Run #549: Level-2 replay rejected an unsupported fixture-authority schema revision.
- Run #559: successful exact-head preflight at `6631e94d88d456b7568437b046994fae8203d777`; artifact ID `17570546023`; ZIP SHA-256 independently recomputed as `0259a9b37de0dd98abc4e13baa8ed135f1a08caf2f27fa8b5d97e0313e139aef`.

The 41 GigaChat Issue Runner successes are workflow outcomes only. Their full artifacts were not all independently inspected in this Phase 0 review; they do not establish Oracle independence or semantic acceptance.

## 6. DEP-01 persistence boundary

Run #581 contains a runner-local SQLite artifact. SQLite integrity and a separate reader-process reload were observed. This is synthetic Engineering test-harness persistence, not persistence through the NAGAPLAS application storage/reopen path. The Engineering reference Oracle is not an Independent Auditor Oracle; trust-root and Owner-authority authentication remain unresolved. DEP-01 remains BLOCKED / NOT VERIFIED / NOT ACCEPTED.

## 7. RDX and repository governance

- Documents Report046 and Auditor AUDIT-025 do not contain the mandatory full `## RECEIVING ROLE PROMPT` section and complete Exchange/Round/Message/Response-To metadata. No valid complete RDX handoff is established.
- The owner's direct mandate is the authority for this read-only baseline investigation; the missing RDX handoff does not authorize implementation.
- EAX main has the active `NAGAPLAS-MAIN-GOVERNANCE` ruleset. Documents main was observed as `protected=false`; ruleset read returned HTTP 403 under the available repository permissions/plan. Effective Documents main protection is therefore UNKNOWN, not proven absent.
- No main branch was modified.

## 8. Phase 0 findings and blockers

1. **FINDING-P0-001 — Manifest inventory count contradiction:** declared 31/25/46 differs from actual 30/24/45; no correction applied.
2. **BLOCKER-P0-002 — RDX handoff invalid:** full receiving-role prompt and message metadata absent.
3. **BLOCKER-P0-003 — DEP-01 product persistence unproven:** only runner-local synthetic persistence observed.
4. **BLOCKER-P0-004 — Auditor trust root / independent Oracle authority unresolved:** independent verdicts remain zero.
5. **UNKNOWN-P0-005 — Documents main effective branch protection:** API ruleset read unavailable; branch protection flag alone is insufficient to establish full policy.
6. **LIMITATION-P0-006 — Historical GigaChat artifacts:** all 41 runs were enumerated and reported successful, but not every artifact was independently inspected.

## 9. Decision and next gate

**Primary verdict: INSUFFICIENT EVIDENCE to close Phase 0 or open Phase 1.**

The exact 96-file source SHA-256 inventory is now complete and persisted as evidence. Phase 0 remains IN PROGRESS until the remaining governance, handoff, trust-root, and historical-evidence limitations are either resolved with direct evidence or formally recorded as blocked/unknown in a reconciled baseline package.

NCGS Rev0.3.2 and Frozen Master Test Register v0.3.2 remain unchanged. Normative Mode remains OFF. General Phase B remains CLOSED. Level 5 remains CLOSED. No product remediation, merge, or acceptance is authorized by this report.
