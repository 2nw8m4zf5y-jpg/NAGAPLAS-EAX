# NCVES Storage and Trust-Boundary Review v0.1

**Status:** RESEARCH REVIEW / PROPOSED / NOT APPROVED  
**Scope:** NCVES Phase A SQLite event-store implementation  
**Related findings:** F-NCVES-PERSIST-001 through F-NCVES-PERSIST-006  
**Related requirement:** NBR-011 (PROPOSED / NOT APPROVED)  
**Related decision:** AD-NCVES-008 (PROPOSED / NOT APPROVED)

## 1. Supported storage model

The current implementation supports a single-host SQLite database on a persistent local filesystem only. It is not a multi-host database and does not claim distributed consensus, replication, or remote filesystem safety.

The store requires a file-backed database, not `:memory:` or SQLite URI input; WAL journal mode; `synchronous=FULL` on each opened connection; a bounded busy timeout; a persistent local filesystem with correct SQLite locking and shared-memory semantics; and preservation of the database file plus `-wal` / `-shm` sidecars while live.

The hosted CI runner uses an ephemeral temporary directory. Its tests demonstrate local SQLite transaction and process-reopen behavior only. They do not prove deployment-volume durability, host-loss survival, or physical power-loss behavior.

## 2. Database identity and immutable event rows

Creation is explicit. Opening, verification, and recovery never initialize an existing file. Existing databases must have the expected SQLite application ID, schema version, required tables and columns, and event immutability triggers.

Database-level triggers reject ordinary UPDATE and DELETE operations against event rows. A database owner able to drop triggers or replace the database file remains outside this protection boundary. The event chain detects record alteration relative to the retained head, but the current local head is stored in the same database.

## 3. Threat model and limits

The implementation detects malformed or incompatible databases; missing tables and required schema columns; broken sequence and predecessor links; event digest mismatches; projection/head/version mismatches; stale expected-version writes; and ordinary direct UPDATE/DELETE attempts against event rows.

The implementation does not, by itself, prevent or prove detection of a privileged actor dropping triggers and rewriting every event and hash; truncation or rollback of the complete database to an earlier internally consistent state; replacement of both the event log and local stream head; loss or destruction of the host or storage volume; or compromise of the host filesystem or process identity.

A hash chain without an independently retained trusted head is tamper-evident, not an external immutability guarantee.

## 4. Backup, restore and host lifecycle

A production deployment must separately define the persistent local volume and failure domain; filesystem ownership and least-privilege permissions; a consistent backup procedure using SQLite's backup API or a coordinated checkpoint/closed-store procedure; preservation of WAL state rather than copying only the main file while writers are active; backup encryption, retention, access separation and integrity verification; restore into an isolated path followed by database identity, integrity, event-chain and projection verification; and host restart/storage-loss recovery drills with recorded evidence.

No deployment filesystem, backup service, restore drill, host-replacement procedure, or production permission policy was provisioned or tested in this remediation scope. Those conditions remain BLOCKED / NOT EXECUTED.

## 5. External trust anchor

A signed checkpoint or externally retained head could make rollback and full-database rewrite detectable, but requires an independently governed signing identity, key custody/rotation/revocation, trusted timestamping or monotonic checkpoint service, and an owner-approved external retention boundary.

No such trusted identity or external anchor service is currently established by the inspected sources. The remediation therefore does not invent a key, signature authority, or external service. External checkpoints/signatures remain NOT IMPLEMENTED / BLOCKED pending a separately approved architecture and operational authority.

## 6. Evidence classification

| Claim | Current status | Evidence boundary |
|---|---|---|
| Explicit create versus open-existing | IMPLEMENTED / TEST REQUIRED | Exact corrected SHA and tests required |
| Verify is read-only and fail-closed | IMPLEMENTED / TEST REQUIRED | Read-only SQLite connection and byte-preservation tests required |
| Event-row UPDATE/DELETE protection | IMPLEMENTED / TEST REQUIRED | SQLite triggers; privileged trigger removal remains possible |
| Process-kill transaction recovery | TEST REQUIRED | Child process termination is not physical power-loss testing |
| Independent-process writer serialization | TEST REQUIRED | Same-host SQLite only; not multi-host |
| Persistent deployment filesystem | NOT EXECUTED | CI temporary storage is ephemeral |
| Backup/restore and host/storage loss | NOT EXECUTED | No production volume or backup system supplied |
| External trusted head/checkpoints/signatures | NOT IMPLEMENTED / BLOCKED | Requires approved identity, key and external anchor design |

## 7. Governance

This review is a research artifact. It does not approve NBR-011 or AD-NCVES-008, pass Gate 9, authorize Phase B, or establish production readiness. Any future normative change must follow canonical contract governance and owner approval.
