# EAX Evidence Schema Correction Record

- Record ID: `EAX-DOC-EVIDENCE-SCHEMA-FIX-0001`
- Task: `EAX-EVIDENCE-SCHEMA-001`
- Status: `CLAIMED`
- Contract baseline: `NAGAPLAS-EAX-MC-001 v1.1.0-DRAFT` (not owner-approved)
- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `implementation/bootstrap`

## Defect and correction

The initial Evidence Registry schema allowed the `MISSING` status but still required a non-null artifact location and SHA-256. Those requirements were contradictory for evidence that does not yet exist.

The schema now permits null artifact location and hash for `MISSING` and other incomplete states. For `AVAILABLE` and `REPRODUCIBLE`, artifact location and SHA-256 are mandatory. `REPRODUCIBLE` additionally requires at least one reproduction step.

Two regression tests cover missing evidence without an artifact and reproducible evidence without reproduction steps.

## Source and verification evidence

- Corrected source commit: `1f39f0daf3c6934664fc82da4b4bb08fd9abd755`
- Push workflow run [#15](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/48502733237): SUCCESS.
- Pull request workflow run [#16](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/48502742691): SUCCESS.
- Both jobs ran 21 unit tests; all passed.
- Both jobs passed append-only validation and repository/registry validation.

## Limits

This correction improves schema consistency only. It does not establish evidence independence, prove reproducibility without an actual repeat execution, or approve the proposed registry schema as normative.

## Next action

Continue protocol implementation within the isolated EAX branch and retain owner approval as a separate gate.
