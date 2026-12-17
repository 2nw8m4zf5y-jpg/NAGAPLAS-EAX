# NCVES — Independent Persistence, Event Store & Recovery Audit

**Document:** NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md  
**Audit date:** 2026-12-17  
**Role:** NAGAPLAS Independent Auditor  
**Mode:** Independent review of the specified revision; source/PR review was READ-ONLY  
**Repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Target PR:** [#162](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/pull/162)  
**Target commit:** `12232c26bc234883adf2bf314c9693f782617c1f`  
**Target branch:** `feature/ncves-bootstrap-audit-remediation`  
**Base branch:** `research/ncves-bootstrap` at `ef9ae7f8a6e13702394ac4b6df86fe68ac70457d`

## 1. Executive verdict

The inspected revision contains a bounded SQLite-backed event-store prototype. Some transactional and retry behavior is demonstrated by automated tests, but the available evidence does **not** establish that all five requested persistence and recovery capabilities are independently verified.

| Capability | Verdict | Basis |
|---|---|---|
| Durable Event Store | **PARTIALLY VERIFIED** | File-backed SQLite, WAL, FULL synchronous setting, hash-linked events and reopen across separate CLI invocations are present. Deployment-grade durability and trusted external anchoring are not demonstrated. |
| Atomic Persistence | **VERIFIED, BOUNDED** | Event insertion and projection update share an explicit SQLite transaction; injected pre-commit exceptions are covered. This is not proof of power-loss durability. |
| Concurrent Update Protection | **PARTIALLY VERIFIED** | BEGIN IMMEDIATE and expected-version compare-and-swap are present; thread-level contention is tested. Independent-process contention and SQLITE_BUSY behavior are not. |
| Crash Recovery | **NOT VERIFIED** | Projection rebuild is tested, but abrupt process termination during a transaction and subsequent WAL recovery are not demonstrated. |
| Partial-Write Recovery | **PARTIALLY VERIFIED** | Transaction rollback on injected exceptions and retry after simulated lost acknowledgement are tested. Actual process death or physical partial disk writes are not. |

**Overall result: Gate 9 remains BLOCKED.** NBR-011 remains PROPOSED / NOT APPROVED. The current evidence is insufficient to declare production readiness or readiness for Phase B.

## 2. Scope and provenance

The review target was PR #162 at the exact head SHA listed above. The PR was OPEN / DRAFT / UNMERGED at the time of the recorded audit. GitHub Actions Run #95 completed successfully against the same SHA:

- Run: [GitHub Actions Run #95](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49982465924)
- Run ID: `49982465924`, attempt 1
- Result: SUCCESS
- Reported test result: 102 discovered, 102 executed, 102 passed, 0 skipped
- Event-store tests: 20 passed
- Job ID: `154066550151`

The workflow smoke test used separate Python CLI invocations to append, verify, recover and verify a file-backed database. The observed outputs reported one stream and one event. The workflow used a temporary directory, so it demonstrates file-backed operation within the CI job, not persistence across host replacement or deployment restart.

The Run #95 artifact metadata was visible (artifact ID `17082509101`, size 3518 bytes), but the artifact bytes could not be downloaded through the available GitHub connector. Therefore the auditor did not independently hash those bytes. A log marker `NCVES_ARTIFACT_VERIFIED` referred to the artifact from Run #94, not the Run #95 artifact itself.

No independent local rerun of the Python suite was performed. The 102/102 result is an observed CI result, not an auditor-controlled local execution.

## 3. Findings

### F-NCVES-PERSIST-001 — HIGH
**Title:** Verify/recover can initialize an existing empty or unrecognized database and then report success.

**Evidence:** `ncves/engine/event_store.py` initializes schema and database metadata from the store constructor. The CLI verify path checks that the file exists, then constructs the store and calls verification. Verification can return success for zero streams and zero events.

**Counterexample:** An existing zero-byte SQLite file is passed to verify. Construction can create the expected tables and metadata; verification then observes an empty, newly initialized store and can report `VERIFIED streams=0 events=0`. The current missing-database test covers a nonexistent path, not an existing empty file.

**Impact:** A verifier intended to inspect existing evidence can mutate an uninitialized file and produce a false-positive verification result. Recover has the same constructor initialization concern.

**Required correction:** Separate explicit store creation from open-existing verification/recovery. Verify/recover must fail closed on an empty, unrecognized, malformed, or incompatible database without initializing it.

**Acceptance tests:** Existing zero-byte DB; arbitrary SQLite DB; missing/dropped required tables; wrong application ID; unsupported schema version. Assert the file is not modified by failed verification.

**Status:** OPEN — source-level counterexample; not dynamically executed in this audit.

### F-NCVES-PERSIST-002 — HIGH
**Title:** Append and idempotent retry can succeed without validating the existing event chain.

**Evidence:** The duplicate-event path compares event identity and payload/state and can return idempotent success without recomputing the stored event hash. The new-event path uses the stored stream version/head hash without first validating the complete existing history. Lifecycle persistence also uses event lookup for idempotent handling.

**Counterexample:** Create a valid event, then alter its stored payload directly in SQLite while leaving its event hash and stream head unchanged. Retry the same event ID with matching altered payload/state. The idempotent path can report success although the event hash is invalid. Similarly, a subsequent append can extend a corrupted chain from the stored head. A later verify operation detects tampering, but the write path may already have accepted it.

**Impact:** Corrupt history can be accepted as the basis for further writes; the append API does not enforce the same integrity condition as verify.

**Required correction:** Validate the relevant event chain and stream head before duplicate success or append. Fail closed on corruption and make the integrity precondition explicit in the API contract.

**Acceptance tests:** Tamper with payload/hash/sequence/previous-hash/head independently; then attempt duplicate retry and a new append. Both must fail without modifying the database.

**Status:** OPEN — source-level counterexample; not dynamically executed in this audit.

### F-NCVES-PERSIST-003 — MEDIUM
**Title:** Test catalog overstates the independent oracle used for event-store hash verification.

**Evidence:** Catalog entries NCVES-T-083 through NCVES-T-099 describe independent SQLite row inspection and independently recomputed SHA-256 event-chain digests. The inspected `test_event_store.py` does not implement an independent raw-row SHA-256 oracle; assertions rely substantially on the event-store API and its verification implementation. The writer and verifier share canonicalization/hash logic.

**Impact:** A common-mode defect in the implementation's hash function or canonicalization can be reproduced by the verifier and remain undetected by tests that use that same implementation as their oracle.

**Required correction:** Add a test-only independent reference implementation using raw SQLite SELECTs, separately constructed canonical event envelopes, and `hashlib.sha256`. Independently verify every event digest, sequence, previous-hash link, stream head and projection.

**Status:** OPEN — catalog-to-test discrepancy observed by source inspection.

### F-NCVES-PERSIST-004 — MEDIUM
**Title:** Abrupt crash recovery is not demonstrated.

**Evidence:** Tests inject Python exceptions at transaction stages and verify rollback. A post-commit acknowledgement-loss case simulates an exception after commit and retry. The workflow runs normal CLI operations in separate processes, but no process is forcibly terminated during a transaction.

**Impact:** Exception handling and transaction rollback do not establish behavior under abrupt process termination, OS crash, power loss, or WAL recovery after restart.

**Required correction:** Add child-process tests that terminate a writer before commit and after commit, reopen the database in a fresh process, and assert event/projection state and WAL consistency. Clearly distinguish process-kill tests from physical power-loss claims.

**Status:** OPEN — required execution not present in reviewed evidence.

### F-NCVES-PERSIST-005 — MEDIUM
**Title:** Concurrency evidence is limited to threads in one process.

**Evidence:** The concurrency test uses ThreadPoolExecutor and two store instances within one process. It exercises BEGIN IMMEDIATE and expected-version conflict behavior.

**Impact:** It does not establish cross-process writer behavior, lock timeout behavior, or multi-host coordination.

**Required correction:** Add independent subprocess writers synchronized on a barrier, using the same expected version. Verify one successful update and one deterministic conflict. Add SQLITE_BUSY/timeout coverage. State explicitly whether the supported deployment model is single-host SQLite only.

**Status:** OPEN — cross-process tests not observed.

### F-NCVES-PERSIST-006 — MEDIUM
**Title:** Persistence helpers are not shown as mandatory in the normal runtime path.

**Evidence:** Lifecycle and freshness persistence helpers exist and are exercised directly by tests. The inspected registry path calls freshness computation but does not call the persistence helper. No authoritative end-to-end runtime path was found that makes lifecycle/freshness state changes pass through the event store.

**Impact:** The event store can exist as an API capability while ordinary application operations bypass durable event recording.

**Required correction:** Define one authoritative service path for registry/finding/freshness operations, route state transitions through it, and prevent or detect bypasses. Add an integration test proving the normal operation persists the event and projection atomically.

**Status:** OPEN — no mandatory runtime integration established in the inspected scope.

## 4. Additional limitations

1. Append-only behavior is primarily enforced through the public API. The reviewed design does not establish database-level prevention of UPDATE/DELETE through triggers or equivalent controls.
2. A hash chain can detect ordinary record tampering, but a party able to rewrite the complete database and recompute all hashes and the head may evade detection without an external trusted anchor, signature, or immutable checkpoint.
3. No persistent deployment filesystem, host restart, backup restore, or host-loss evidence was supplied.
4. CI used a temporary filesystem location. This is useful integration evidence, not proof of production storage durability.
5. The Run #95 artifact bytes were not independently downloaded and hashed.
6. Authority integration and identity provenance remain bounded; tests using stubbed authority behavior do not establish a production identity integration.

## 5. Master Test Register summary

A frozen `NCVES_MASTER_TEST_REGISTER_v0.1.json` was prepared before the final verdict. It contains 36 cases:

- 23 cases with PASS observed in CI logs, workflow output, or metadata.
- 13 cases not executed, blocked, or unavailable in the audit environment.
- Auditor-controlled local re-execution: 0.

Important outstanding cases include:

- fail-closed verification/recovery for an existing empty or unrecognized database;
- append/retry rejection when the event history is corrupted;
- independent event-chain SHA-256 oracle;
- abrupt process termination before and after commit;
- cross-process writer concurrency and SQLITE_BUSY handling;
- persistent deployment filesystem durability;
- physical power-loss/host-loss recovery;
- database-level immutability and trusted external head;
- mandatory runtime lifecycle/freshness integration;
- download and independent hash of the Run #95 artifact bytes.

The 23 PASS observations must not be interpreted as 23 independent auditor executions. They are a mixture of CI observations, smoke-test outputs and provenance metadata.

## 6. Gate 9 reassessment

**Gate 9: BLOCKED / NOT PASSED.**

The available evidence does not satisfy the combined requirements for independently established evidence provenance/freshness, append-only event records, recovery/readback, and persistent-filesystem proof. The two HIGH findings directly affect fail-closed verification and integrity-preserving append behavior. Crash recovery and deployment durability remain unproven.

**NBR-011: PROPOSED / NOT APPROVED.** No approval or normative status is implied by this report.

## 7. Required next engineering actions

1. Separate create-new from open-existing read-only verification and recovery.
2. Enforce chain validation before append and idempotent success.
3. Implement an independent raw-database hash-chain oracle.
4. Add abrupt child-process termination and WAL reopen tests.
5. Add cross-process concurrency and lock-timeout tests.
6. Wire normal registry/finding/freshness operations through a mandatory persistence service.
7. Define the supported durability and threat model, including trusted external anchoring and deployment filesystem assumptions.
8. Re-run the complete suite and CI against the exact corrected commit; retain artifact bytes and independently verify their digest.
9. Reassess Gate 9 only after the above evidence is available.

## 8. Audit boundaries and change record

The original audit was conducted READ-ONLY against PR #162. No PR source, tests, workflow, PR metadata, `main`, or target feature branch were changed by the audit.

This report is being published as a separate audit artifact on the existing research branch `research/ncves-bootstrap`, in the established auditor reports directory, following the owner's subsequent explicit instruction to save the report. This documentation commit does not modify the audited PR head.

**Final status:** PARTIALLY VERIFIED prototype; Gate 9 BLOCKED; NBR-011 PROPOSED / NOT APPROVED.
