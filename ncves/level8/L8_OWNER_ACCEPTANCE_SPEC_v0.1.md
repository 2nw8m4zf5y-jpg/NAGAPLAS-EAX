# NCVES Level 8 Owner Acceptance Specification v0.1

**Status:** SPECIFIED / NOT REQUESTED.

Only the Owner may:
- approve normative interpretation or resolve contract contradictions;
- select a real contract source and scope for ingestion;
- approve protected governance or production trust changes;
- accept exceptional risks or waivers;
- approve final Level 8 completion.

## Required owner package
1. Exact repository, branch, commit and tree SHA.
2. Complete verified foundation baseline and dependency status.
3. Architecture, schemas, API, event and migration specifications.
4. Implemented component inventory with source references.
5. Full test and benchmark reports with raw provenance.
6. Security controls and residual-risk register.
7. Evidence integrity and recovery results.
8. Independent Auditor verdicts and unresolved findings.
9. Explicit dispositions for every BLOCKED, UNKNOWN, REQUIRES_OWNER_DECISION and waived requirement.
10. Delivery inventory and reproducibility instructions.

## Acceptance gates
- All mandatory capabilities implemented and schema-validated.
- Applicable regression, security, recovery and capacity tests pass.
- Exact-SHA evidence integrity is independently verified.
- Persistent state recovery and cross-chat continuity are validated.
- Level 1–7 dependencies are reconciled and verified.
- Independent Auditor issues a passing verdict for the required scope.
- All blocking findings are resolved or explicitly dispositioned by the Owner.
- Owner explicitly records acceptance against the exact delivered SHA.

Allowed final states are exactly:
- L8_NOT_COMPLETE
- L8_IMPLEMENTATION_COMPLETE_AUDIT_PENDING
- L8_DEVELOPMENT_COMPLETE_DEPENDENCIES_BLOCKED
- L8_INDEPENDENTLY_VERIFIED_OWNER_ACCEPTANCE_PENDING
- L8_COMPLETE_OWNER_ACCEPTED

No Engineer report, CI pass or chat statement may substitute for Owner acceptance.
