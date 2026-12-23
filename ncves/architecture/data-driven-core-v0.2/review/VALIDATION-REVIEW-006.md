# NCVES Data-Driven Core v0.2 — Validation Review 006

**Status:** SCHEMA / INSTANCE / REF VALIDATION PASS; 28 SCENARIOS EXECUTED WITH 20 BLOCKED  
**Architecture status:** DRAFT / NOT APPROVED  
**Branch:** `research/ncves-data-driven-core-v0.2.2-20261223`  
**Exact tested source commit:** `d9c2af3f81a19b5d1d10ac7ff9d90fd03e50caa7`  
**Workflow run:** [51240710830 — SUCCESS](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/51240710830)

## 1. Complete record-schema validation

The tested revision contains eight schema documents: seven record schemas and one shared common-definition schema.

- All 8 Draft 2020-12 schemas pass metaschema validation.
- All **37** discovered `$ref` occurrences resolve through the shared `referencing.Registry`.
- **7/7** complete positive record instances pass full instance validation.
- **7/7** complete negative record mutations are rejected.
- The validator uses `FormatChecker` for date-time format validation.
- Existing targeted fixtures also pass: 6 positive and 8 negative.

The seven complete record families are CaseSpec, RunContext, FixtureSnapshot, Observation, OracleResult, EvidenceEvent, and AcceptanceSuite.

Cross-record Oracle checks bind exact source-pin content digests, Case/Run identity, FixtureSnapshot and Observation fixture digests, and the canonical Observation digest.

## 2. Acceptance scenarios

All **28** stable scenario IDs were emitted exactly once and their individual results were persisted.

| Result | Count |
|---|---:|
| PASS | 1 |
| REJECT_RECORD | 6 |
| REJECT_SUITE | 1 |
| BLOCKED | 20 |
| FAIL | 0 |

The seven rejection outcomes and one type-check pass are real executed checks against the committed schema/semantic validators and TypedDict probe.

The **20 BLOCKED** scenarios require production DDC Core components or operational trust infrastructure that do not exist in this branch. Their status is not a successful fail-closed test. In particular, the run does not establish adapter resolution/invocation, source-pin orchestration, fixture freezing, immutable evidence storage, trusted event-chain verification, freshness invalidation, batch/idempotency, independent reload, or externally provisioned Auditor trust.

The existing Rev0.3 `functional_runner.py` was deliberately not treated as the proposed v0.2 Core.

## 3. TypedDict

Strict mypy 1.15.0 completed successfully:

```
Success: no issues found in 1 source file
```

This checks the committed type probe only, not an entire application.

## 4. Exact-SHA environment and evidence

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `research/ncves-data-driven-core-v0.2.2-20261223`
- Commit: `d9c2af3f81a19b5d1d10ac7ff9d90fd03e50caa7`
- Workflow run: `51240710830`, attempt 1, SUCCESS
- Runner: Ubuntu 26.04, Python 3.12.16
- Dependencies: jsonschema 4.23.0, referencing 0.37.0, mypy 1.15.0
- Validator source SHA-256: `64816bde916ac86d53acfc7fa16f3da8d519633234f1044131c6f98bf8b7af9f`
- Complete record fixtures SHA-256: `f2ecb11a3e164d20ad3778056d3292a3c0c979602401d29fe83e173f8a94e136`
- Acceptance suite source SHA-256: `5b7417f378248493e63646f153d69e1d6af4c9cb1a139e79e6b30f456b407172`

GitHub artifact:
- ID: `17624560609`
- Size: 3,440 bytes
- GitHub-reported SHA-256: `8d802b81e4d81f3f480eb2bbc622399ac8ee62753b38baee43ca67e6c2386d19`
- [Download workflow artifact](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/51240710830/artifacts/17624560609)

The artifact was downloaded. Its ZIP size was 3,440 bytes and its recomputed SHA-256 exactly matched GitHub's reported digest. The archive was opened and its five files were inspected: `acceptance-results.json`, `acceptance.log`, `environment.txt`, `mypy.log`, and `validator.log`.

The exact 28-result JSON is committed beside this report at `acceptance/acceptance-results.json`.

## 5. Failed attempts retained

The first CI attempts are not discarded:
- Run `51240213662`: V-03 duplicate-key negative fixture verdict was inverted; artifact name also exposed a workflow-expression escaping defect.
- Run `51240347407`: same initial validation failure retained.
- Run `51240599848`: V-03 correction exposed an independent V-04 negative optional-digest verdict inversion.
- Run `51240710830`: successful corrected execution on the exact SHA stated above.

The two validator defects were corrected in separate commits; historical failed runs remain visible in GitHub Actions.

## 6. Scope and verdict

**CONDITIONAL — specification record validation is verified; production acceptance remains BLOCKED.**

This result does not establish that the proposed production DDC Core exists or works. Twenty scenarios remain blocked and require implementation or external trust provisioning. No independent Auditor acceptance or Owner acceptance is claimed.

No NCVES Rev0.3 Runner/adapter, NCGS, frozen Master Test Register v0.3.2, `main`, or protected product branch was changed. No merge was performed. Level 4 is not declared complete, and Level 5 is not authorized.
