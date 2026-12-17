# NCVES Durable Event Store and Recovery Design v0.1

**Status:** PROPOSED / RESEARCH ONLY / NOT APPROVED  
**Scope:** NCVES Bootstrap Phase A  
**Source mandate:** NCVES Architecture Mandate v2.2, §§12, 15–17, Gates 9–11  
**Internal requirement:** NBR-011  
**Architecture decision:** AD-NCVES-008  
**Implementation:** `ncves/engine/event_store.py`

## 1. Purpose

Provide one append-only persistence boundary for NCVES lifecycle events and evidence-freshness changes. The implementation addresses:

1. Durable event storage.
2. Atomic persistence of event and materialized state.
3. Concurrent update conflict detection.
4. Crash recovery.
5. Partial-write recovery and idempotent retry.

This is a research implementation. It does not approve NCVES for production, establish owner authority, or pass Gate 9 by itself.

## 2. Storage boundary and durability assumptions

The current backend is Python's standard-library SQLite, stored at an explicitly supplied filesystem path.

- The database must be a file on a persistent local filesystem.
- In-memory databases and SQLite URI paths are rejected.
- SQLite WAL mode is required.
- Each connection enables foreign keys, a bounded busy timeout, and `synchronous=FULL`.
- Writers use `BEGIN IMMEDIATE`, giving SQLite a single serialized writer while readers retain WAL behavior.
- The host is responsible for preserving the database file and its WAL/SHM sidecars according to SQLite's documented lifecycle. Do not copy only the main database file while a live WAL database is open.
- CI uses a temporary file-backed database to test process boundaries. Hosted-runner storage is ephemeral and is not evidence of deployment durability.

SQLite WAL is a single-host/local-filesystem design. It is not a distributed or multi-host database. Network filesystems without correct SQLite locking and shared-memory semantics are unsupported. A multi-host deployment requires a separately designed transactional backend, such as a server database, and a new architecture decision.

## 3. Persistent model

### 3.1 Streams

Each stream stores:

- `stream_id`: stable aggregate identity.
- `version`: last committed event sequence.
- `head_hash`: hash of the last committed event, or the fixed genesis hash.
- `state_json`: canonical materialized state after the last committed event.
- `updated_at`: timestamp of the last committed event or initialization.

### 3.2 Events

Each event stores:

- `stream_id` and contiguous per-stream `sequence`.
- Globally unique `event_id`, used as the idempotency key.
- `event_type`.
- Canonically serialized JSON `payload`.
- Canonically serialized `state_after` projection.
- `previous_hash`.
- `event_hash`.
- UTC `created_at`.

The event digest is SHA-256 over a domain-separated canonical JSON envelope binding all fields above, including the previous hash and state-after projection. The genesis hash is fixed and version-specific.

Events are append-only through the public API. The implementation never updates or deletes an event to repair a chain. A broken or missing event fails closed.

## 4. Atomic append protocol

One append performs the following inside a single SQLite transaction:

1. Begin an immediate write transaction.
2. Look up the global event ID.
3. If an exact event already exists, return it as an idempotent success without adding another row.
4. If the ID exists with different stream, type, payload, or state-after content, reject with an idempotency conflict.
5. Load the stream or create its version-zero state.
6. Compare the caller's expected version and optional expected state with the persisted values.
7. Compute the next sequence, previous hash, and event hash.
8. Insert the immutable event row.
9. Update the stream version, head hash, state snapshot and timestamp with a conditional compare-and-swap update.
10. Commit.

The event row and materialized stream projection are therefore committed together or rolled back together. No success is returned before the commit completes.

## 5. Concurrency control

Each writer must provide the version it read. The store serializes SQLite writers and checks the expected version and prior state inside the write transaction. A competing writer that read an older version receives `ConcurrencyConflict`; it must reload the stream, recompute its transition, and submit a new event ID if the operation is semantically new.

The store does not silently overwrite, merge, or retry a stale state. A bounded SQLite busy timeout handles transient lock contention; it is not a semantic retry policy.

## 6. Crash and partial-write recovery

### Before commit

An interruption after event insertion or after the stream projection update but before commit rolls back the entire transaction. Tests inject failures at both points and reopen the database to verify that neither row nor projection is visible.

### After commit, before acknowledgement

A process may commit successfully and fail before returning the result. The caller retries with the same event ID and exact event content. The store returns the existing event and does not append a duplicate.

### Startup verification and recovery

- `verify()` checks SQLite integrity, foreign keys, canonical JSON, sequence continuity, predecessor hashes, event hashes, stream version/head, and the materialized projection.
- `recover()` performs the same immutable-history checks under a write lock.
- If the complete event chain is valid but the materialized projection is behind or inconsistent, recovery rebuilds that projection from the last verified event.
- If the stored stream version is ahead of the event log, or an event is missing, malformed, out of sequence, or hash-mismatched, recovery fails closed. It does not invent or rewrite history.

SQLite's WAL/transaction recovery handles interrupted database transactions. NCVES recovery validates the resulting committed history and repairs only a derived projection.

## 7. Lifecycle and evidence-freshness integration

`persist_finding_transition()` first checks the existing lifecycle transition table and invokes the trusted authority resolver. Only an authenticated permitted transition is appended. The lifecycle event and updated status/history projection are written atomically.

`persist_evidence_freshness()` recomputes freshness from exact source revision/blob bindings and appends an immutable `EVIDENCE_FRESHNESS_RECOMPUTED` event containing the computed statuses and source identities. It does not silently mutate the original registry file.

## 8. Operational interface

The library API is `SQLiteEventStore(path)`, `append_event()`, `get_stream()`, `get_event()`, `read_events()`, `verify()`, and `recover()`.

The CLI exposes:

- `python -m ncves.engine.cli event-store-verify --db /persistent/path/ncves.sqlite3`
- `python -m ncves.engine.cli event-store-recover --db /persistent/path/ncves.sqlite3`

The caller must supply the actual persistent path. No default path is silently selected, because a temporary CI directory must not be mistaken for durable production storage.

## 9. Failure behavior

| Failure | Required behavior |
|---|---|
| Invalid/non-canonical JSON | Reject before write |
| Duplicate event ID, exact content | Return prior event idempotently |
| Duplicate event ID, different content | Reject; no mutation |
| Stale expected version/state | Reject; no mutation |
| SQLite writer lock timeout | Return storage-busy error; caller may reload/retry |
| Interruption before commit | Roll back event and projection |
| Lost acknowledgement after commit | Exact event-ID retry returns committed event |
| Stale materialized projection, valid event log | Rebuild projection from verified last event |
| Missing sequence or broken hash chain | Fail closed; preserve evidence |
| Corrupt SQLite database | Fail closed; require operator-controlled restore from a verified backup |

## 10. Verification matrix

The new event-store test module covers:

- file-backed reopen and hash-chain verification;
- exact idempotent retry and conflicting event-ID reuse;
- stale expected-version rejection;
- two concurrent writers racing on the same version;
- rollback after event insert and after projection update;
- retry after commit acknowledgement loss;
- projection reconstruction from verified immutable events;
- tampered payload and missing sequence rejection;
- non-finite JSON rejection and in-memory database rejection;
- authenticated lifecycle persistence and unauthenticated rejection;
- lifecycle idempotency after lost acknowledgement;
- evidence-freshness event persistence.

The GitHub Actions workflow additionally exercises the CLI in a file-backed temporary database. The test runner's temporary filesystem does not establish long-term deployment durability.

## 11. Security and integrity limits

The hash chain is tamper-evident against accidental or unsophisticated modification while the trusted stream head is protected. An actor able to rewrite the complete database can recompute an unsigned chain. This implementation does not provide digital signatures, non-repudiation, external anchoring, backup immutability, encryption-at-rest, access-control policy, or key management.

Authority remains separately authenticated by the existing resolver. The event store records the event and state; it does not manufacture actor identity or permission.

## 12. Gate status and exclusions

Implementation status before exact-SHA CI: **IMPLEMENTED_NOT_VERIFIED**.

Gate 9 remains open until the exact feature-branch revision passes the finite test and workflow checks and an independent auditor reproduces the relevant failure/recovery cases. A deployment must separately provide and verify a persistent local filesystem path.

No multi-host service, production enforcement, release, merge, repository settings change, canonical contract edit, individual contract selection, or Independent Auditor plugin change is included. No raw EAX transcript is written into the NCVES event database.
