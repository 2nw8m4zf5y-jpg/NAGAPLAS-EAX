# NCVES Bootstrap Remediation — Architecture Review v0.2

**Status:** ENGINEERING REVIEW / RESEARCH ONLY / NOT APPROVED  
**Scope:** NCVES Bootstrap Phase A, persistence recovery remediation  
**Mandate:** NCVES Architecture Mandate v2.2, exact source blob `ca403eef0038da3d074d17f020893925d98ba2b2`  
**Implementation:** `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`  
**CI:** Run #100, 108/108 PASS  
**Independent audit:** PENDING  
**Owner acceptance:** NOT REQUESTED / NOT GRANTED

## 1. Finding disposition

| Audit finding | Engineering correction | Engineering evidence | Independent status |
|---|---|---|---|
| F-NCVES-PERSIST-001 | Explicit create-new/open-existing; schema identity checks; read-only verify; verify/recover fail closed | NCVES-T-103; CI #100 | PENDING |
| F-NCVES-PERSIST-002 | Relevant stream chain and projection validated before duplicate acknowledgement or append; immutable event triggers | NCVES-T-104; CI #100 | PENDING |
| F-NCVES-PERSIST-003 | Raw-SQLite independent oracle, separately constructed canonical envelope, hashlib SHA-256; common-mode mutation test | NCVES-T-105; CI #100 | PENDING |
| F-NCVES-PERSIST-004 | Abrupt child-process termination before and after commit; fresh-process reopen and lost-ack retry | NCVES-T-106; CI #100 | PENDING |
| F-NCVES-PERSIST-005 | Barrier-synchronized independent subprocess writers and bounded SQLITE_BUSY test | NCVES-T-107; CI #100 | PENDING |
| F-NCVES-PERSIST-006 | NCVESRuntimeService; normal validation CLI requires existing event store; lifecycle/freshness persist through same service | NCVES-T-108; CI #100 | PENDING |

## 2. Five persistence capability dispositions

| Capability | Engineering state | Limitation |
|---|---|---|
| Durable event store | IMPLEMENTED / ENGINEERING-CI-VERIFIED | Only local file-backed SQLite behavior tested; deployment persistence not supplied |
| Atomic persistence | IMPLEMENTED / ENGINEERING-CI-VERIFIED | Event and projection share one SQLite transaction; physical power loss not tested |
| Concurrent updates | IMPLEMENTED / ENGINEERING-CI-VERIFIED | Same-host independent processes only; not multi-host |
| Crash recovery | IMPLEMENTED / ENGINEERING-CI-VERIFIED | Process-kill/WAL reopen only; no OS/power-loss/host-destruction test |
| Partial-write recovery | IMPLEMENTED / ENGINEERING-CI-VERIFIED | Pre-commit rollback and post-commit idempotent retry tested; restore from backup not tested |

Engineering CI is not independent verification. The independent status of all five capabilities remains PENDING.

## 3. Runtime persistence boundary

`NCVESRuntimeService` routes registry validation/freshness persistence, finding lifecycle transitions and freshness recomputation through one event store. The public CLI validation command requires an existing `--event-store`; explicit store creation is a separate command. Stable registry-byte-derived event IDs make identical revalidation idempotent.

Pure registry validation functions remain non-mutating offline helpers. The tested enforcement boundary is the public runtime CLI/service, not a claim that arbitrary Python code cannot call an offline helper.

## 4. Storage and trust boundary

See [NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.2.md](NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.2.md). Local SQLite WAL is single-host. Persistent deployment storage, backup/restore, host loss, physical power loss, multi-host operation and external trusted checkpoints are not established.

## 5. Governance

- NBR-011 remains PROPOSED / NOT APPROVED.
- AD-NCVES-008 remains PROPOSED / NOT APPROVED.
- Gate 9 remains BLOCKED / NOT PASSED pending independent audit and approved deployment/trust boundary.
- No canonical Documents contract or NCGS artifact was changed.
- No individual NAGAPLAS contract was selected or analyzed.
- No merge, release, deployment or production enforcement occurred.
