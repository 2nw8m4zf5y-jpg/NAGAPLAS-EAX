# NCVES Level 8 Independent Auditor Handoff Specification v0.1

**Status:** SPECIFIED / NOT EXECUTED.

The Engineer prepares a read-only handoff package bound to one exact source SHA. The Auditor independently retrieves the repository and verifies the commit, tree, schemas, implementation, tests, raw logs, artifacts and evidence hashes.

## Required package
- repository identity, branch, exact commit and tree SHA;
- baseline and architecture revision;
- canonical registry and Level 8 sidecars;
- source-document identities and raw SHA-256 values;
- requirement/edge/research/work-package records;
- test definitions, raw results and CI run IDs;
- artifact IDs and hashes;
- security threat model and control implementation status;
- open defects, risks, blockers and accepted limitations;
- reproducibility instructions;
- evidence freshness and invalidation status;
- explicit list of claims not yet verified.

## Auditor independence
- Auditor uses a separate principal and independently acquired trust root.
- Auditor must not rely solely on Engineer-generated summaries or oracle results.
- Auditor selects/replays tests and challenges common-mode assumptions.
- Auditor verdicts are stored separately and signed/attested by the Auditor's trust domain.
- Engineer cannot edit or withdraw Auditor records.
- Missing trust root means BLOCKED, never simulated success.

## Finding loop
Auditor finding IDs remain stable. Engineer records root cause, implements authorized remediation, runs regression tests and publishes new exact-SHA evidence. Auditor independently retests the new SHA. The Engineer never predeclares the Auditor verdict.
