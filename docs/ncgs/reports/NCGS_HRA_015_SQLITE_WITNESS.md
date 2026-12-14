# HRA-015 — SQLite external witness backend and process-fault prototype

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Findings: NCGS-F-017 / NCGS-F-018
Related: AC-016, §§24.3–24.4, HRA-013, HRA-014
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Normative source blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d
Research baseline: EAX HEAD e96726dc18b679204b91e677987f1d7e07bc0201
Status: IMPLEMENTATION PROTOTYPE / EXACT-HEAD CI PASS / NOT INDEPENDENTLY CUSTODIED

## 1. Purpose

HRA-014 established an abstract protocol model. HRA-015 implements a separate file-backed SQLite witness prototype to test actual persistence transactions, process termination windows, idempotent retry after a lost response, and competing writers in separate processes.

This is a research-only witness file. It is not deployed in an independent trust domain and is not tamper-proof against an actor who can alter the database file, drop triggers, replace backups, or control the host.

## 2. Implementation

Added:
- .github/scripts/ncgs_sqlite_witness_store.py
- .github/scripts/test_ncgs_sqlite_witness_store.py

The witness database has its own stream identity, sequence/head/generation metadata and event table. It stores exact raw event bytes and a separate SHA-256 digest of those bytes. The append operation uses WAL, synchronous=FULL, BEGIN IMMEDIATE, a full-history verification, event-ID idempotency, expected-head compare-and-swap, event insertion and metadata-head update in one SQLite transaction. Event rows have UPDATE/DELETE prevention triggers and SQL uniqueness constraints.

The witness event-hash field is treated as an upstream-validated value. The raw_sha256 field binds the exact persisted bytes. These are different digests with different purposes.

## 3. Fault and concurrency tests

The 21-method suite includes:
- empty witness initialization;
- append and byte-exact close/reopen;
- head/sequence progression;
- exact idempotent retry and altered-byte conflict;
- stale expected head, sequence gap and previous-hash mismatch;
- duplicate JSON keys and non-byte inputs;
- UPDATE/DELETE trigger enforcement and trigger-bypass tamper detection;
- metadata head tamper detection;
- consistent database rollback detection against a separately retained expected head;
- stream identity mismatch;
- process termination after event insertion but before metadata update;
- process termination after metadata update but before transaction commit;
- process termination after commit but before the receipt reaches the caller;
- two independent processes racing the same expected head;
- current anchor acceptance and event-ID lookup.

Crash injection uses os._exit in a child process to avoid Python cleanup, so the tests exercise SQLite recovery after abrupt process termination rather than exception rollback alone.

## 4. Proof boundary

If exact-head CI passes, the tests establish behavior of this SQLite prototype on the CI filesystem/runtime for the injected transaction/process scenarios. They do not prove power-loss safety, storage-device durability, host-level failure isolation, independent administration, cryptographic witness receipts, trusted key custody, multi-host consistency, or anti-rollback protection of the witness itself.

ORACLE INDEPENDENCE: NOT ESTABLISHED for physical trust custody or production behavior. The witness is a separate database file but shares the same host, process environment, filesystem and administrative control.

F-017 and F-018 remain OPEN. AC-016 remains NOT EXECUTED end-to-end. No Documents normative text is changed.


## 5. First exact-head CI and preserved failure

Initial EAX HEAD aecc070fa7e9e136aea79623f3dbdd9f970079af:
- Push run 49253895979 / job 151530572108: FAILED, 446 tests; one failure in T-233.
- NCGS PR run 49253907402 / job 151530611199: FAILED, 474 tests; same one failure.
- GigaChat Runner PR run 49253907380 / job 151530611233: FAILED, 474 tests; same one failure.
- 20 of the 21 new witness-store methods passed in each run.
- Failure: test_external_anchor_detects_consistent_database_rollback raised no WitnessIntegrityError after restoring the backup image.

**Root-cause status: HYPOTHESIS.** The fixture replaced the main SQLite database file but did not remove the newer database's WAL/SHM sidecars. SQLite may therefore have replayed newer WAL pages on top of the restored image. The test now explicitly closes connections and removes those sidecars before replacing the main database. This is a correction to the restore procedure, not a relaxation of the rollback assertion. Retest is pending; do not mark T-233 PASS until the new exact-head run passes.

The first failed runs and stdout/stderr evidence remain preserved. No tests were removed. The other 20 methods passed individually, but the suite as a whole is FAILED at this checkpoint.


## 6. Corrected exact-head CI — E-068

Corrected EAX HEAD d11ed70505f21f3530fb177ccf92de8d4036180a: push run 49254136224/job 151531371051 SUCCESS, 446 tests in 4.256s; NCGS PR run 49254148416/job 151531412659 SUCCESS, 474 tests in 4.465s; GigaChat Runner PR run 49254148341/job 151531412476 SUCCESS, 474 tests in 5.556s. Push checked out exact HEAD d11ed705...; PR merge checkout 382a6eb738d96639bbf830e0962b63baefd04db6 has parents main 65627f204275f984e2b133f7a7e912062b7a4a4c + branch head d11ed705...; logs confirm.
All 21 HRA-015 methods passed in all three runs. T-233 passed after the fixture closed all connections and removed stale WAL/SHM sidecars before replacing the main database file. The original E-067 failure remains preserved as a failed test-fixture result; it was not deleted or rewritten.

## 7. Result boundary

The prototype now has observed CI evidence for SQLite transaction atomicity under process termination, idempotent retry after a committed-but-unacknowledged append, and two-process CAS serialization. This does not establish hardware power-loss guarantees, multi-host consistency, independent administration, cryptographic receipts, or a separately protected monotonic root. F-017/F-018 remain OPEN.
