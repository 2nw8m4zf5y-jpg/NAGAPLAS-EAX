# NAGAPLAS REV0.3 ENGINEERING → INDEPENDENT AUDITOR HANDOFF v3.4

**Created UTC:** 2026-12-20T09:10:00Z  
**Status:** ENGINEERING VERIFIED FOR SCOPED CORRECTIONS · INDEPENDENT AUDIT PENDING · LEVEL 4 BLOCKED  
**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Previous canonical report:** NCVES-REPORT-022, read back from Documents main, blob `c3dacbc5cf087ff8335fc0279598f0e3de59bb57`.  
**Current report:** NCVES-REPORT-023 (Documents PR #12 OPEN / DRAFT / NOT MERGED) being prepared on the Documents engineer branch.

## Owner sequence

Finish Level 4 first, then Levels 5, 6 and 7, and only then resume Level 8. Level-8 architecture and its separate roadmap are unchanged. This mission does not start Levels 5–8.

## Exact candidate

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Exact source SHA: `98ef09772b41932e51d980dcfd33e14f6e32df13`
- Tree SHA: `537e9b5d008c29f4406aac5b416eadfc281c8d5b`
- Active manifest v2.75: blob `ba7e25f22ce9c1bc2493dd58f8ea2dea0d2ef0e4`; content SHA-256 `1be0dd3d442f302485829f0e5c86d0e8f8bdaea4146ace62ecb60e19ec2317e4`
- Frozen Master Test Register v0.3.2: `d741c5604ab8c32c03fa821eda8a22b6624bafe9` (unchanged).
- PR #214: OPEN / DRAFT / NOT MERGED; base `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.

## Engineering corrections

### AUD-022-F-001 — DEP-01 original-edge oracle integrity

- Corrected `adapters/dep01.py` to expose complete original-edge semantics.
- Corrected `dep01_independent_oracle.py` to compare exact edge ID, source, target, relation type, dependency class, strict prerequisite, cardinality, uniqueness, direction and metadata; it also checks observed and cyclic edge IDs.
- Added adversarial and positive regression tests. The baseline failure was preserved in Run #334; corrected result verified in Runs #335 and #342.
- The oracle is algorithmically separate (pairwise reachability), but shares the frozen fixture and contract assumptions. It is not role-independent and does not authenticate Owner authority.

### F-038 — derived register/evidence consistency

- Successor TEST_DISPOSITION_REGISTER v0.10, FIXTURE_READINESS_REGISTER v0.6 and CI_EVIDENCE_RECORD_RUN335 v0.2 reconcile the actual fixture payload SHA-256 `472119ee4aa9fd6f70cda25689ee4d9f0fab97027a4ca13d479b2b6cb289524f`, fixture Git blob, Owner Decision 002 / Record 003, exact evidence path/hash and artifact identity.
- Added `test_dep01_successor_registers_match_frozen_authority_and_run335_evidence`; it recomputes Git blob hashes and checks the actual current fixture/register/evidence identities.
- This regression passed in Run #342.

## Exact verification

- Preflight Run #342: ID `50605483746`, job `156149730254`, exact SHA `98ef09772b41932e51d980dcfd33e14f6e32df13`, SUCCESS.
- Required PR validation Run #48: ID `50605487617`, job `156149742710`, SUCCESS; checkout ref was PR merge ref with observed prefix `cfabf53`. Do not mislabel it as a head-SHA checkout.
- Python regression 261/261; registry 89/89; strict preflight 250/250; Level-2 replay 250/250; Level-3 boundary 250/250; F-022 adversarial API 31/31.
- Source pins 78/78: 25 implementation, 17 regression, 36 execution configuration.
- Artifact #17356923756: 1,868,884 bytes; SHA-256 `93670baeb4762ffbad611b0dee63a1ea2b478f09d10996b0f2f95058120d6bbf`, independently recomputed from downloaded bytes.
- Artifact integrity: 5/5 report files, 250/250 case evidence, 250/250 fixture files, 31/31 F-022 evidence and F-022 summary self-hash verified.
- DEP-01 evidence path: `generated-preflight/functional-evidence/ncves-a67f000ae96e4093a4ba4b5083d2f629/NCVES-RM-DEP-01.json`; evidence SHA-256 `98f920126292b57ae7076152e1810533ac1bdb57530e899039e9c8481b425ebd`.
- DEP-01 result: graph PASS / overall BLOCKED; Owner authority unauthenticated; independent verification NOT VERIFIED.

## Current findings

| Finding | Engineering status | Remaining boundary |
|---|---|---|
| F-022 | 31/31 engineering retest PASS | Independent Auditor retest pending |
| F-023 | Partial active ruleset #30025420 | Required status checks absent; Code Owner review and last-push approval disabled; branch-protection API 403; Owner action required |
| F-035 | 78/78 exact source pins | Independent Auditor retest pending |
| F-036 | Level-3 boundary 250/250 | Independent Auditor review pending |
| F-037 | Artifact/report hashes rechecked | Independent Auditor review pending |
| AUD-022-F-001 | Engineering verified | Independent Auditor retest pending |
| F-038 | Engineering verified | Independent Auditor review pending |

## Level-4 completion boundary

- Independent semantic case verdicts: 0/250.
- Locator semantic support verdicts: 0/17.
- Production Auditor trust root and externally controlled evidence registry: not provisioned.
- F-023 governance: partial.
- Independent Auditor: not yet executed.
- Owner acceptance: NOT GRANTED.
- Level 4: BLOCKED / NOT COMPLETE.
- Levels 5–8: NOT STARTED.

## Changed source/test scope in PR #214

- `.github/workflows/ncves-rev03-preflight.yml`
- `ncves/roadmap-rev03/adapters/dep01.py`
- `ncves/roadmap-rev03/dep01_independent_oracle.py`
- `ncves/roadmap-rev03/test_dep01_independent_oracle.py`
- `ncves/roadmap-rev03/test_dep_blocker_fixtures.py`
- `ncves/roadmap-rev03/test_level3_oracle_boundary.py`
- `ncves/roadmap-rev03/verify_level3_oracle_boundary.py`
- `ncves/roadmap-rev03/test_fixture_authority.py`
- `ncves/roadmap-rev03/test_functional_runner.py`
- `ncves/roadmap-rev03/fixtures/dependencies/NCVES-RM-DEP-01.json`
- Versioned manifests v2.65–v2.75, evidence records, findings/progress records and non-normative registers listed in the PR diff.

## Auditor request

Use `NCVES_REV03_DEP01_AUDITOR_HANDOFF_ADDENDUM_v0.2.md`. Independently inspect exact SHA `98ef09772b41932e51d980dcfd33e14f6e32df13`, reproduce the baseline counterexample, verify corrected edge comparisons and cross-register evidence, inspect F-022/F-023/F-035/F-036/F-037/F-038, and determine whether Level 4 can be independently accepted. Do not merge or modify settings. No independent or Owner acceptance is claimed.


## Publication and archive readback addendum

- Documents PR #12: OPEN / DRAFT / NOT MERGED; head `b1fe377a2f87e80a6df534fe0d797cca350f0c28`.
- Report #023 blob `9198e8d0fd1e54976936de2ea4038c5769664822`; addendum #005 blob `13b34e59e71f81de35c42a4798ef1babef287d71`.
- Publication commit `287d760ba8af9515762fb5cd90c3b040886187b0`; metadata/readback correction commit `b1fe377a2f87e80a6df534fe0d797cca350f0c28`.
- EAX conversation archive records 333–335 persisted and read back; archive commit `62c6c29c930a0c99958c8b7a02205e8300a08fd5`.


## Required PR validation of synchronized PR head

- Current PR #214 head before this handoff revision: `39e809e156737e7dca0a2982bba4dd285cc14a46`.
- Required PR Validation Run #51: `50607380593`, job `156155683632`, SUCCESS.
- Checkout ref: `refs/remotes/pull/214/merge`; observed merge commit prefix `49ae08d`; full merge SHA not separately verified.
- Run #51 executed Python regression 261/261 and registry integration 89/89.
- Implementation candidate remains `98ef09772b41932e51d980dcfd33e14f6e32df13`; Run #342 is the exact-head preflight and artifact evidence for that candidate.
- Documents PR #12 remains OPEN / DRAFT / NOT MERGED. Report #023 and addendum #005 are read back on the Documents branch.
