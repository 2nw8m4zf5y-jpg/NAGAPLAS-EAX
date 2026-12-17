# NCVES Persistence & Recovery Audit Remediation — Engineering Report v0.1

**Status:** ENGINEERING WORKING REPORT / NOT INDEPENDENTLY ACCEPTED  
**Primary audit:** [NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md](NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md)  
**Target PR:** #162  
**Audit baseline SHA:** `12232c26bc234883adf2bf314c9693f782617c1f`  
**NBR-011:** PROPOSED / NOT APPROVED  
**Gate 9:** BLOCKED / NOT PASSED

## 1. Purpose and role boundary

This report records Engineering Assistant remediation of findings F-NCVES-PERSIST-001 through F-NCVES-PERSIST-006. It is not an Independent Auditor verdict. The original audit report is preserved unchanged.

## 2. Required correction set

| Finding | Required engineering correction | Verification evidence |
|---|---|---|
| F-NCVES-PERSIST-001 | Explicit create-new API; open-existing validation; read-only verify; schema/application identity checks; fail-closed verify/recover | NCVES-T-103 |
| F-NCVES-PERSIST-002 | Validate database and target event chain before duplicate acknowledgement or append; immutable event triggers | NCVES-T-104 |
| F-NCVES-PERSIST-003 | Independent raw-SQLite canonical-envelope and hashlib SHA-256 oracle; common-mode mutation check | NCVES-T-105 |
| F-NCVES-PERSIST-004 | Child-process termination at transaction boundaries; fresh-process WAL reopen and lost-ack retry | NCVES-T-106 |
| F-NCVES-PERSIST-005 | Independent subprocess writer race and bounded SQLITE_BUSY timeout | NCVES-T-107 |
| F-NCVES-PERSIST-006 | Authoritative runtime service for registry, lifecycle and freshness; public CLI requires event-store persistence | NCVES-T-108 |

## 3. Storage and trust boundary

See [NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.1.md](../architecture/NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.1.md). SQLite WAL remains a single-host local-filesystem design. Process termination tests are not physical power-loss tests. Persistent deployment storage, backup/restore, host-loss recovery and an externally retained trusted head are not claimed.

## 4. Evidence and status

Final test counts, CI run identity, exact implementation SHA, job outcomes, artifact identity/digest and independent audit results must be appended after execution and read-back. No results are predeclared as passed.

- Engineering implementation: NOT VERIFIED until exact corrected SHA is committed and read back.
- Test execution: NOT EXECUTED until the new test gate runs.
- CI: NOT VERIFIED until the workflow reaches a terminal conclusion on the exact corrected SHA.
- Independent audit: NOT EXECUTED until the Independent Auditor reviews the corrected SHA.
- Gate 9: BLOCKED / NOT PASSED.
- NBR-011: PROPOSED / NOT APPROVED.
