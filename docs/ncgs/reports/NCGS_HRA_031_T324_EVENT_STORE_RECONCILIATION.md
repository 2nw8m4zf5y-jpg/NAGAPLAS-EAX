# HRA-031 — T-324 event-store evidence and register-state reconciliation

Date: 2026-12-16
Mission: NAGAPLAS-NCGS-AUDIT-001
Findings: NCGS-F-030 (Issue #157), related NCGS-F-017 / NCGS-F-018
Test: NCGS-T-324
Related: T-316, AC-016, §§24.3–24.4, HRA-012…HRA-016, HRA-018
Status: REGISTER RECONCILIATION VERIFIED / CANDIDATE PARTIAL / NOT PRODUCTION-VERIFIED

## 1. Discrepancy found

The live Master Test Register described T-324 (canonical event address, append-only persistence, crash recovery, idempotent retry and concurrency) as `NOT IMPLEMENTED / NOT EXECUTED`. That label was stale: the EAX research branch already contains event-address, append-only store, SQLite store, external-witness protocol, SQLite witness and quorum-model artifacts with prior exact-head CI evidence.

This is a register synchronization defect. It does not establish that T-324 is complete.

## 2. Existing candidate implementation and evidence

The current research branch contains:
- T-316 event-address oracle: 10 tests; address tuple candidate only, not a normative URI or durable store.
- HRA-012: abstract append-only event-store model, 18 tests; exact-prefix preservation, monotonic sequence, compare-and-swap and trusted head/sequence truncation detection.
- HRA-013: SQLite lifecycle event-store prototype, 14 tests; transactional append, byte-exact reopen, UPDATE/DELETE prevention, stale second-connection rejection and rollback tests.
- HRA-014: external-witness commit/recovery protocol model, 21 tests; commit linearization, idempotent retry, crash-window recovery, pending-event quarantine and witness replay.
- HRA-015: SQLite witness backend, 21 tests; exact-byte persistence, idempotent retry, process termination windows and two-process compare-and-swap race.
- HRA-016: quorum-intersection and replica-vote model, 20 tests; finite quorum arithmetic and one-vote-per-sequence behavior under explicit assumptions.

The five store/witness test classes above total 94 test methods. All 94 are present in and pass the current exact-head CI suite. This count excludes the separate 10 T-316 event-address tests.

## 3. Exact current-head execution

All relevant tests were re-executed as part of final EAX HEAD `5e3e5edc298216b463cb10f48c1a19bbd85f806f`:

- Push run [49716233774](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49716233774), job 153148523424: SUCCESS; 768 total tests.
- NCGS PR run [49716241353](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49716241353), job 153148548840: SUCCESS; 796 total tests; merge checkout `abf34f52a6f4feacb1cfbd51bc5a3edcf4770cd6`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + exact branch HEAD.
- GigaChat PR validation [49716241355](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49716241355), job 153148548810: SUCCESS; 796 total tests; analyze job 153148551334 SKIPPED.

Current push logs show the five class counts: 18 + 14 + 21 + 21 + 20 = 94. No prior run was rewritten or removed.

## 4. Corrected T-324 disposition

T-324 is **PARTIAL**, not NOT IMPLEMENTED:
- candidate address and persistence models exist;
- local SQLite append and witness prototypes have CI-tested transactional/process-fault behavior;
- abstract recovery and quorum models have CI-tested state/arithmetic behavior;
- these components are not integrated as a production lifecycle service.

The following remain unproven:
- independent administration and custody of the external witness;
- authenticated witness receipts, trusted identity/key registry and anti-rollback root;
- atomic persistence of witness append and independently protected checkpoint;
- cross-host consensus, view-change/reconfiguration and network partitions;
- power-loss / hardware durability guarantees and backup-retention operations;
- production event-writer, lifecycle guard and baseline integration;
- complete AC-016 end-to-end evidence.

The SQLite witness is a separate database file but shares host, filesystem and administrative control. The quorum oracle is arithmetic and a vote ledger, not a consensus implementation. HRA-014 protocol guarantees remain conditional on its abstract witness assumptions.

## 5. Register and finding disposition

Update NCGS-T-324 to PARTIAL with the evidence and limits above. Keep NCGS-F-030, F-017 and F-018 OPEN. AC-016 remains NOT EXECUTED end-to-end. No source schema, normative contract, Documents repository, EAX main or owner-controlled policy is changed.

This reconciliation corrects the execution label only; it is not independent closure, production conformance, owner approval or acceptance.
