# HRA-013 — SQLite persistent append-only lifecycle event-store prototype

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Findings: NCGS-F-017 / NCGS-F-018
Related: AC-016, HRA-011, HRA-012
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Status: RESEARCH PROTOTYPE / CI VERIFIED / NOT PRODUCTION-VERIFIED

## 1. Implementation

Added `.github/scripts/ncgs_sqlite_event_store.py`, using Python's standard-library sqlite3.

- SQLite WAL journal mode and `synchronous=FULL`.
- `lifecycle_events` table stores exact raw event bytes, sequence, event ID and event hash.
- BEFORE UPDATE and BEFORE DELETE triggers reject mutation of lifecycle event rows.
- Store identity fields are immutable; store metadata cannot be deleted through normal SQL operations.
- `append` starts `BEGIN IMMEDIATE`, checks caller expected head and sequence, checks the current database metadata against the externally supplied trusted checkpoint, validates the complete event chain/schema, inserts the event, updates head/sequence/generation with a compare-and-swap WHERE clause, then commits.
- Any exception before commit rolls back both event insertion and metadata update.
- On reopen, exact raw bytes and metadata are checked against the trusted head/sequence and the event-chain verifier.
- A stale second SQLite connection is rejected after the winning connection commits.

## 2. Tests

Added `.github/scripts/test_ncgs_sqlite_event_store.py` (14 test methods):
- genesis and subsequent append;
- byte-for-byte persistence after close/reopen;
- event UPDATE/DELETE trigger rejection;
- immutable store identity and metadata;
- stale second-connection writer rejection;
- rollback when metadata update fails after event insertion;
- truncation detection after bypassing the delete trigger while retaining the external checkpoint;
- reopen with stale checkpoint rejection;
- invalid/schema-invalid candidate rejection without database mutation;
- duplicate event ID rejection;
- stored raw event / row metadata mismatch detection;
- generation projection increments exactly once per append;
- wrong identity on reopen rejected.

## 3. Exact-head CI

On EAX head `35029c83c3fdb2c039833683817d01e27e96ac34`:
- Push run `49221226599`, job `151423079333`: SUCCESS; 404 tests in 6.942s.
- PR run `49221234355`, job `151423103991`: SUCCESS; 414 tests in 4.494s.
- GigaChat Runner PR run `49221234412`, job `151423104492`: SUCCESS; 414 tests in 5.604s.
- All 14 SQLite prototype tests passed in all three executions.
- PR merge checkout `05433b91dfa40e06a59a4ea8abc39e14d874493d`, parents main `46ffe107036aee3b8078387722dc10f7a75d6b98` + EAX head `35029c83c3fdb2c039833683817d01e27e96ac34`; Git Data API confirms.

## 4. Limits

- The trusted head hash and sequence are supplied by the caller. The prototype updates its in-memory checkpoint after DB commit and returns the new values; it does not persist/authenticate a separate witness.
- A crash after DB commit but before the caller durably records the new external checkpoint can leave the witness stale. Recovery/repair semantics are not implemented.
- SQLite triggers protect ordinary SQL operations but can be dropped by an actor with direct database control. The external checkpoint detects truncation only while it remains independently protected.
- The stale-writer test uses two connections in one process. Multi-process, multi-host and true concurrent scheduling tests are not included.
- WAL and synchronous=FULL are configuration choices, not proof against power loss or hardware/storage faults.
- Actor authority, owner decision signature verification, trusted identity registry and full lifecycle transition guard integration are outside this prototype.
- This is not a production deployment and does not satisfy AC-016 end-to-end.

## 5. Verdict and next proof obligations

PROVEN IN THIS PROTOTYPE: SQLite transactional append, ordinary UPDATE/DELETE prevention by triggers, stale second-connection rejection, rollback on transaction failure, byte-exact reopen and detection of a truncated event table against an unchanged external head/sequence checkpoint.

NOT PROVEN: independent checkpoint custody/authentication, atomicity between database commit and external checkpoint persistence, crash/power-loss recovery, cross-process/host concurrency, trigger-bypass resistance without external witness, production operations or AC-016 completion.

NCGS-F-017 is candidate-prototyped but remains OPEN for production verification. NCGS-F-018 remains OPEN for external checkpoint custody and crash consistency. No Documents files or main branch changed.
