# PR #226 Historical CI and Artifact Review — Phase 0 Addendum

**Review ID:** NCVES-PHASE0-HISTORICAL-CI-PR226-002  
**Source repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Source branch:** engineering/ncves-audit023-dep03-stage-remediation-20261222  
**Exact branch head:** 6631e94d88d456b7568437b046994fae8203d777  
**PR:** #226 OPEN / DRAFT / NOT MERGED  
**Artifact index:** historical-pr226-ci-artifact-index.json  
**Artifact index blob:** f0c6d57a21354434134a364fe3b04283418a3efe

## 1. Complete run enumeration

The live GitHub Actions query returned 83 runs for the PR branch: 42 NCVES Rev0.3 Automated Source Preflight runs and 41 NAGAPLAS EAX GigaChat Issue Runner runs. All 83 are individually indexed by run number, run ID, event, conclusion, exact head SHA and associated artifact metadata where present.

Preflight results: 2 SUCCESS / 40 FAILURE. Failure-step distribution from all 40 failed job records:
- 28 failed at `Execute preflight regression tests`;
- 10 failed at `Record available SUT observations without independent verdicts`;
- 2 failed at `Independently replay all 250 observations, fixtures and evidence (Level 2)`.

## 2. Critical GigaChat workflow finding

All 41 GigaChat Issue Runner runs have event `pull_request` and GitHub conclusion `success`. The exact workflow `.github/workflows/gigachat-issue-runner.yml` at source branch commit has Git blob `f3890f5afe066a1146a3dd788542ce30e43d2ade`. Its `analyze` job condition requires either workflow_dispatch or a non-pull-request issue/issue_comment event. The condition explicitly contains `github.event_name != 'pull_request'`.

Therefore, for all 41 runs, the `analyze` job is skipped by workflow logic. The observed job records for representative runs show `validate=success` and `analyze=skipped`. The validate job only runs Python syntax compilation and the `.github/scripts/test_*.py` regression suite. It does not call the GigaChat API or execute contract synthesis. The global artifact listing contains no artifacts for these 41 runs.

**Correction:** the 41 green checks must not be described as 41 successful GigaChat analyses. They are 41 successful PR validation jobs for the runner code; zero GigaChat analyses were executed by those PR-triggered runs.

## 3. Preflight failure patterns from raw job logs

### 3.1 Regression-test failures (28)

The logs show multiple non-identical failure modes, including:
- test/schema disagreement over whether zero-count `SOURCE_CAPTURE_ONLY` must be present in execution-class totals;
- stale hard-coded Git blob SHA expectations and stale manifest revision expectations;
- regression fixtures expecting `SOURCE_CAPTURE_ONLY` while the current output is `SUT_EXECUTED`;
- stale references to `NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.29.json` on commits where that file did not exist, causing repeated `FileNotFoundError`;
- supplemental DEP-03 inventory/stage assertions, including missing `NCVES-RM-DEP-03` and a 14-case stage-set expectation;
- changing source-pin/test expectations across rapidly advancing commits.

These are CI/test-baseline synchronization defects, not evidence that the frozen Master Test Register v0.3.2 itself changed. The frozen register blob remains `d741c5604ab8c32c03fa821eda8a22b6624bafe9`.

### 3.2 SUT-observation recording failures (10)

Raw job logs identify exact source-pin mismatches, including:
- `adapters/remaining.py`: expected `67bf9921831ca1e2b6f72db0c5fa6c3a36aafb2d`, actual `099d8e054da43c0e6c7a471320ddbbc183aa9fea`;
- `verify_level2_artifact_replay.py`: expected `bb583f0b8a8dc6bec2cf4fc71c6bd9268d6629d8`, actual `05a8dc9e123a3f2939c121ab93b08b2e149e6573`;
- subsequent revisions expected `262d72d84ff1bb2025045a95b7f6a1eca84a1bde` while actual blobs were `bb583f0b8a8dc6bec2cf4fc71c6bd9268d6629d8` or `94835822facd0d96dc63995a0b3e2e7efc030e3f`.

Other SUT-stage failures were stale regression assertions about execution class and supplemental evidence digests. These runs did not complete the SUT-observation recording step.

### 3.3 Level-2 replay failures (2)

- Run #549: the verifier raised `ValueError: fixture authority schema revision is unsupported`.
- Run #553: the verifier completed all 250 case-level replays with 250 PASS and 0 per-case failures, but the aggregate Level-2 report was `status=FAIL` due to the MANIFEST-level error `execution class totals differ`. The report recorded execution classes `SUT_EXECUTED=233`, `CONTROL_OBSERVED=17`, while the execution-scope summary separately contained 148 structural cases. It recorded one Engineering oracle evaluated, zero Engineering-reference oracle passes, and zero independent acceptances.

**Correction to earlier Phase 0 status summary:** Run #553 did not fail because of a source-pin mismatch. The direct raw log and artifact prove the aggregate class-total failure described above. Any prior statement attributing #553's failure to a source-pin mismatch is superseded by this correction.

## 4. Artifact custody and sampled byte verification

The API inventory lists one artifact for each of the 42 preflight runs (42/42, none expired). The complete GitHub digest/size/artifact-ID index is in the companion JSON.

Five artifacts were downloaded and independently rehashed. All five ZIP SHA-256 values matched GitHub's artifact digest:
- Run #559 / artifact 17570546023: 2,046,929 bytes; SHA-256 `0259a9b37de0dd98abc4e13baa8ed135f1a08caf2f27fa8b5d97e0313e139aef`; 833 entries; CRC clean; 822 JSON files parsed, 0 parse errors.
- Run #558 / artifact 17569203064: 1,176,348 bytes; SHA-256 `5f8dc06df2b00a19b6cbbb6d3f4f69cc5a02b75cb9c10dcf6aad4eba834b5e16`; 538 entries; CRC clean; 537 JSON files parsed, 0 parse errors.
- Run #547 / artifact 17565692378: 147,447 bytes; SHA-256 `abd3c1b96a3120e4610edc40468f4b4a796eb9a14e416f159346578b41ea6e33`; 3 entries; CRC clean; 2 JSON files parsed, 0 parse errors. This is a small partial artifact, not a complete 250-case packet.
- Run #549 / artifact 17566861413: 2,020,900 bytes; SHA-256 `977370914cd8c88448a62925379c25712a176fa093177e4fd0ef3709cb82a6b8`; 831 entries; CRC clean; 820 JSON files parsed, 0 parse errors.
- Run #553 / artifact 17565688947: 2,044,008 bytes; SHA-256 `aa62150aa0f01911e760ee758dd08e1e3eb315834b64fc00007d971dcc4fa926`; 832 entries; CRC clean; 821 JSON files parsed, 0 parse errors. Its Level-2 report records 250/250 case-level replay PASS but overall FAIL for aggregate class totals.

The remaining 37 preflight artifact ZIP bytes were not downloaded in this review; their GitHub-reported metadata digests are recorded but not independently recomputed here. The 41 GigaChat runs have no corresponding artifacts in the branch-filtered artifact listing.

## 5. Evidentiary limits and verdict

This review closes the Phase 0 gap in run enumeration and all 40 failed preflight job-step/log classifications. It also establishes the exact semantics of the 41 GigaChat PR-triggered green checks. It does not independently inspect every byte of all 42 preflight artifacts, does not create independent Oracle verdicts, and does not prove product persistence.

The 250-case Level-4 semantic verdict remains NOT ISSUED for 250/250; independent Oracle verdicts remain 0/250. DEP-01 remains BLOCKED / NOT VERIFIED / NOT ACCEPTED. Phase 0 remains IN PROGRESS pending trust-root/Owner authority, product persistence evidence, RDX-compliant independent handoff/reaudit, Documents protection uncertainty and the uninspected 37 artifact bytes.

No source implementation, frozen register, NCGS, main branch, PR merge, trust root or repository protection setting was modified.
