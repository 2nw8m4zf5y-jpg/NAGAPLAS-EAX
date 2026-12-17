# NCVES Durable Event Store and Recovery Design v0.2

**Status:** ENGINEERING DESIGN UPDATE / RESEARCH ONLY / NOT APPROVED  
**Supersedes for implementation guidance:** v0.1 operational interface and append protocol  
**Source mandate:** NCVES Architecture Mandate v2.2, §§12, 15–17, 16, Gates 9–11  
**Related internal requirement:** NBR-011 (PROPOSED / NOT APPROVED)  
**Related architecture decision:** AD-NCVES-008 (PROPOSED / NOT APPROVED)  
**Implementation revision:** `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`  
**Exact CI:** Run #100, 108/108 tests, SUCCESS

## 1. Purpose and status boundary

This version records the audit-driven hardening of the SQLite event-store implementation. It does not approve NBR-011 or AD-NCVES-008, pass Gate 9, establish independent verification, or authorize production deployment.

The original v0.1 design remains preserved as the earlier proposal. This v0.2 document records the current engineering behavior and test evidence without changing the owner-controlled normative status.

## 2. Explicit database lifecycle

The API separates four operations:

- **CREATE:** `SQLiteEventStore.create_new(path)` creates a new file-backed database only when the path does not already exist. Existing files are never silently initialized.
- **OPEN:** `SQLiteEventStore.open_existing(path)` and the constructor open an existing database and validate its identity/schema. They do not create or initialize it.
- **VERIFY:** `verify()` uses a read-only SQLite connection and validates database identity, schema, integrity, foreign keys, event chains, stream heads and materialized projections.
- **RECOVER:** `recover()` opens an existing recognized database, validates immutable history, and rebuilds only a stale projection from a verified event chain. It does not initialize an unknown database or rewrite event history.

The CLI exposes explicit `event-store-create`, `event-store-verify`, and `event-store-recover` commands. The validation command requires an existing `--event-store` path. A missing or malformed store is a failure, not an invitation to initialize it.

## 3. Database identity and schema checks

An existing database must have:
- the expected SQLite `application_id`;
- the supported `user_version`;
- the required `streams` and `events` tables;
- all required columns;
- the event immutability triggers;
- a valid SQLite integrity and foreign-key result.

Zero-byte files, arbitrary SQLite files, missing/dropped tables, wrong application IDs, unsupported versions, malformed schemas and otherwise empty-but-uninitialized schemas fail closed. Failed verify/recover operations are tested for exact main-file byte preservation. A correctly created empty store is a valid initialized database.

## 4. Event immutability and append preconditions

The database installs `events_no_update` and `events_no_delete` triggers. Ordinary direct UPDATE/DELETE statements against event rows are rejected. A privileged database owner can still remove triggers or replace the file; that is outside the local database protection boundary.

Before duplicate acknowledgement or a new append, the writer:
1. acquires `BEGIN IMMEDIATE`;
2. validates database identity/schema/integrity and foreign keys;
3. validates the relevant existing event chain and stream projection;
4. validates duplicate event identity and exact payload/state content;
5. checks the expected version and expected prior state;
6. inserts the event and updates the stream projection atomically;
7. runs the pre-commit fault boundary and commits.

A duplicate retry is not acknowledged solely because its event ID and payload compare equal. A corrupted relevant chain fails closed before idempotent success or extension. The write path does not repair event history.

## 5. Independent oracle

The test-only oracle reads raw SQLite rows directly, constructs its own canonical event envelope, serializes it independently, and computes SHA-256 with the Python standard library. It independently checks:
- per-stream sequence continuity;
- predecessor hashes;
- every event digest;
- stream version and head;
- materialized projection equality.

A deliberate common-mode digest defect is injected into the production writer/verifier. The production API then agrees with itself, while the independent oracle rejects the stored events. This tests that the oracle does not call production canonicalization or digest helpers.

## 6. Process termination and WAL recovery

Child processes are terminated abruptly with `os._exit` at:
- after event insertion;
- after projection update;
- immediately before commit;
- immediately after commit and before acknowledgement.

A fresh process reopens the database. Pre-commit termination must leave no event or projection update. Post-commit termination must preserve one committed event, and retrying the exact same event ID/content must be idempotent. SQLite integrity is checked after reopen.

These are process-termination tests. They are not OS-crash, physical power-loss, storage-controller failure, or host-destruction tests.

## 7. Independent-process concurrency

Two independent writer subprocesses synchronize on a filesystem barrier and submit events using the same expected stream version. Exactly one writer succeeds and the other receives a concurrency conflict. A separate process attempts a write while another connection holds `BEGIN IMMEDIATE`; the configured bounded busy timeout produces `StoreBusyError` without mutation.

This demonstrates same-host SQLite writer behavior only. It does not establish multi-host coordination.

## 8. Authoritative runtime persistence path

`NCVESRuntimeService` provides the normal state-changing path for:
- registry validation and evidence-freshness persistence;
- authenticated finding lifecycle transitions;
- evidence-freshness recomputation.

The public CLI `validate` requires `--event-store` and opens an existing store. The registry file's exact bytes determine a stable idempotency event ID, so repeating the same validation returns the prior event rather than duplicating history. The integration test creates the store explicitly, runs the normal validation command, reopens and verifies the event/projection, repeats the operation, and persists a finding transition through the same runtime service.

Pure registry validation helpers remain non-mutating/offline helpers; they are not represented as the normal runtime persistence path. The current enforcement boundary is the public CLI and runtime service, not a language-level prohibition on every internal Python helper call.

## 9. Storage and trust limitations

Supported deployment model: one host, local filesystem with correct SQLite locking/shared-memory semantics, WAL, `synchronous=FULL`, bounded busy timeout, and correct preservation of the database plus WAL/SHM sidecars.

Not established:
- persistent production filesystem provisioning;
- backup/restore or host/storage-loss recovery;
- physical power-loss testing;
- multi-host database behavior;
- signed checkpoints or an external trusted head;
- prevention/detection of a privileged full-database rewrite or rollback to an internally consistent earlier copy.

See `NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.2.md`. These limitations keep Gate 9 BLOCKED / NOT PASSED.

## 10. Exact engineering evidence

- Branch: `feature/ncves-bootstrap-audit-remediation`
- PR: #162, OPEN / DRAFT, base `research/ncves-bootstrap`
- Exact head: `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`
- CI run: [#100](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49990355522)
- Result: 108 discovered / 108 executed / 108 passed / 0 skipped
- Runtime validation: `NCVES_VALIDATION_PASS`, persisted event sequence 1
- Event store: verified 1 stream / 1 event; recovery rebuilt 0 projections; second verification passed
- Artifact ID: `17086342729`, name `ncves-bootstrap-evidence`, size 3,875 bytes
- GitHub artifact digest: `sha256:00a8e28dac6cd4589337b00931df49f3c4e3d42c057463faa77e0aa5a53b8312`
- Independently downloaded ZIP bytes: SHA-256 matched the GitHub digest exactly

Engineering CI is not independent audit. Gate 9 remains BLOCKED pending independent reproduction, approved storage/trust architecture and owner review.
