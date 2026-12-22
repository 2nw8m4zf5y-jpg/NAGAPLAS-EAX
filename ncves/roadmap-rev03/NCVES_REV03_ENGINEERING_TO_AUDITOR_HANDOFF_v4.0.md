# NCVES REV0.3 — ENGINEERING TO INDEPENDENT AUDITOR HANDOFF v4.0

**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Status:** IMPLEMENTATION APPLIED; EXACT-SHA CI PENDING; NOT AUDITOR-ACCEPTED; LEVEL 4 BLOCKED.

## 1. Exact source identity

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Current candidate SHA at handoff preparation: `2e958461093c27b344b6589da44f495e90e8272e`
- PR: #214, OPEN / DRAFT / NOT MERGED.
- Active execution manifest: `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.88.json`
- Manifest Git blob SHA: `b97df299d03ab59c08eebb62c9e5d3912c54c465`
- Previous verified engineering candidate: `9daffee4bc2ecd60472fb9634619a36dc0a136f2` (Run #355 and PR validation #68; does not include this remediation).

## 2. AUD-016-F-002 — implementation correction

The DEP-01 observation contract now separates three origins:

1. **Production SUT projection** — `execution_scope=GRAPH_PROJECTION_ONLY`; `sut_outputs` contains only the returned SCC, cycle-presence and cyclic-edge-ID projections.
2. **Engineering adapter assessment** — `adapter_assessment` contains fixture-derived metadata validation and explicit non-observability. It is labelled as adapter-derived, not as production SUT output.
3. **Engineering reference oracle** — computes the graph verdict and overall `BLOCKED` decision. The SUT observation no longer contains `case_decision` or `disposition`.

The functional runner and Level-2 replay compare only the declared SUT projection. The runner's explicit original-edge observability guard reads the adapter assessment and requires `NOT_VERIFIED`. The oracle independently reads the projection and adapter assessment, and identifies the decision origin as the engineering reference oracle.

Changed implementation:
- `ncves/roadmap-rev03/adapters/dep01.py`
- `ncves/roadmap-rev03/dep01_independent_oracle.py`
- `ncves/roadmap-rev03/functional_runner.py`
- `ncves/roadmap-rev03/verify_level2_artifact_replay.py`

Changed regression consumers:
- `test_dep01_independent_oracle.py`
- `test_functional_runner.py`
- `test_dep_blocker_fixtures.py`
- `test_fixture_authority.py`
- `test_level2_artifact_replay.py`

The active workflow and immutable execution manifest were advanced together through v2.88. Exact source-pin readback must be repeated at the final CI SHA.

## 3. Explicit limitations retained

- Complete original-edge record preservation remains **NOT VERIFIED**.
- The production graph API exposes projections, not full source-edge records or a persisted original record.
- Metadata validation is performed by the Engineering adapter over fixture-derived normalized records; it is not represented as a product/persistence API result.
- The SUT does not return the overall `BLOCKED` decision.
- Owner authority is not externally authenticated.
- Engineering reference oracle is not a role-independent Auditor oracle.
- No independent semantic acceptance or Owner acceptance is claimed.

## 4. CI and failed attempts

Earlier attempts on intermediate SHAs failed while migrating the test consumers and active manifest references. They are retained as failed attempts, not hidden or relabelled:
- Preflight Run #367: failed on an intermediate workflow/manifest transition.
- Preflight Run #368: failed on an intermediate test/manifest transition.
- Preflight Run #382: failed on remaining stale test assertions and source-pin mismatch.
- Preflight Run #388: failed on two disposition expectation assertions.
- Latest candidate Run #396 and required PR validation Run #82 were started for candidate SHA `2e958461093c27b344b6589da44f495e90e8272e`; final conclusions are not yet verified in this handoff.

**Do not accept implementation based on this handoff alone.** Require successful exact-SHA preflight, successful PR validation on its merge ref, full artifact/source-pin readback, then independent Auditor reproduction.

## 5. AUD-016-F-001 — report bridge synchronization

The Engineer-to-Auditor publication channel in Documents is being advanced from stale report metadata to a new append-only successor report. The Documents publication remains in draft PR #12 and is not merged. The stale pointer on Documents `main` is not considered fixed until PR #12 is merged and the main-branch `LATEST.md` and `INDEX.md` are read back and verified.

## 6. Auditor review requests

1. Inspect the exact candidate SHA and active manifest v2.88; independently verify every source pin.
2. Verify that only graph projections are labelled as SUT output.
3. Verify that no adapter-derived or oracle-derived decision is attributed to the production SUT.
4. Challenge the adapter's fixture-derived metadata-validation scope and all common-mode risks.
5. Confirm that original-edge preservation remains NOT_VERIFIED unless a real production API or persisted record is exposed and independently inspected.
6. Re-run the regression suite and Level-2 replay independently, and inspect the CI logs and downloaded artifact.
7. Keep AUD-016-F-002 OPEN until exact-SHA engineering validation and independent Auditor verdict are recorded.
8. Keep AUD-016-F-001 OPEN until the Documents main-branch pointer is verified after merge.

## 7. Governance and acceptance

- PR #214 remains OPEN / DRAFT / NOT MERGED.
- No changes to `main` or ICM-001.
- No protected governance settings, secrets, keys, or trust roots changed.
- F-023 governance remains a separate partial blocker.
- Independent semantic acceptance remains 0/250 until Auditor verdicts are actually produced.
- Locator semantic support remains 0/17 until independently supported.
- Owner acceptance is NOT GRANTED.
- Level 4 remains BLOCKED / NOT COMPLETE.
- Levels 5–8 remain deferred.
