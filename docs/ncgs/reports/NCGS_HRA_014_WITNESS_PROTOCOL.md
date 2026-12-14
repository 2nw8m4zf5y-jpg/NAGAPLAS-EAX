# HRA-014 — External witness commit and crash-recovery protocol model

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Findings: NCGS-F-017 / NCGS-F-018
Related: AC-016, §§24.3–24.4, HRA-011, HRA-012, HRA-013
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Normative source blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d
EAX base: 7213cbc73a96b4cfecc17845bb3db2de152076cb
Status: PROTOCOL MODEL / TEST SPECIFICATION ADDED / CI PENDING / NOT A DURABLE IMPLEMENTATION

## 1. Why HRA-014 follows HRA-013

HRA-013 proves a local SQLite transaction can atomically insert an event and update the database's local head metadata. It does not atomically update the caller-managed external checkpoint. The append operation returns the new checkpoint only after the SQLite commit. A process crash between those operations leaves a committed local row set and a stale external checkpoint. Reopening with that stale checkpoint fails closed, but the prototype has no recovery protocol to determine whether the event committed.

A checkpoint containing only (sequence, head_hash) detects truncation while independently protected, but it does not contain the event bytes needed to rebuild a lost local database. HRA-014 therefore models an external witness as a durable append-only event archive and makes witness acceptance the commit linearization point.

## 2. Normative basis and scope

Rev0.3.2 §24.3 requires an authoritative append-only sequence of immutable lifecycle transition-event records, with a mutable lifecycle state only as a generated projection. §24.4 defines event hashing and requires previous_event_hash to remain in the event-hash input. Neither section specifies the physical custody protocol, distributed commit ordering, recovery after a lost response, or witness rollback protection.

HRA-014 does not amend NCGS. It is a candidate operational protocol for satisfying existing append-only and recovery obligations. Cryptographic algorithms, authority registry, deployment topology, witness quorum and retention policy remain unresolved implementation choices.

## 3. Candidate protocol

### 3.1 Components

- Lifecycle writer: validates the proposed event and its actor/decision authority before persistence.
- Local projection store: rebuildable cache/projection. It may stage a pending event but cannot make that event authoritative.
- External witness log: independent trust domain with a linearizable append operation, monotonic per-stream sequence, unique event IDs, exact event bytes and durable append receipts.
- External anti-rollback anchor: a separately protected monotonic head or quorum/transparency checkpoint. Its custody is an explicit assumption until implemented and independently tested.

### 3.2 Commit point and write sequence

1. Validate the event against the NCGS transition relation, schema, JCS hash and authority evidence.
2. Stage the exact raw event bytes locally as PREPARED. Do not advance the authoritative lifecycle projection.
3. Submit the event to the witness with (stream_id, expected_sequence, expected_head_hash, event_id, event_hash, raw_bytes, raw_bytes_digest).
4. The witness performs one atomic compare-and-swap append. It accepts only the next sequence and matching previous head. This durable append is the protocol's **commit linearization point**.
5. The witness returns a receipt binding stream, sequence, event ID/hash, exact raw-byte digest and witness generation.
6. The local store verifies the receipt and atomically finalizes its projection. A crash before this step does not undo witness commitment.
7. On restart, the local store reconciles against the witness log before serving lifecycle reads or writes.

The witness must preserve the event bytes or a separately durable content-addressed payload whose digest and retention are bound by the witness record. A head hash alone is insufficient for full event-history reconstruction.

### 3.3 Idempotency and concurrency

- Repeating the same event ID with identical raw bytes returns the original receipt, including after a lost response.
- Reusing an event ID with different bytes is rejected.
- The witness serializes competing appends through a compare-and-swap on expected sequence and head.
- Of two different candidates based on the same head, at most one can commit. The loser must refresh and revalidate; it must not silently rebase an owner decision.
- A stale replay cannot advance the witness because its expected head is no longer current.

### 3.4 Recovery

At startup, verify the witness stream and compare the local committed history with the witness history:

- If local history is an exact prefix, replay the witness suffix into the local projection.
- If a local PREPARED event exactly matches an event already committed by the witness, finalize it idempotently.
- If a local pending event conflicts with the witness event at that sequence, quarantine the pending event and use the witness event.
- If local history is ahead of or differs from the witness, quarantine the local projection; do not infer authority from local metadata.
- If local storage is lost, reconstruct the projection from the witness event payloads.
- If the witness is unavailable or fails integrity/anchor checks, fail closed. Do not approve, activate or expose a new lifecycle state from an unverified local projection.

### 3.5 Crash-window classification

| Crash window | Durable witness state | Recovery result |
|---|---|---|
| Before local prepare | Old head | No event committed; retry may start |
| After local prepare, before witness append | Old head | Pending is uncommitted; retry exact bytes or retain for review |
| Request sent, response lost before/after witness commit | Query by event ID | Exact existing event returns original receipt; absent event may retry only against unchanged expected head |
| After witness append, before local finalize | New head and payload | Replay witness event; local projection catches up |
| After local finalize, response lost | New head and local event | Reconciliation is idempotent |
| Local DB rollback/loss after witness commit | New head and payload | Rebuild local projection from witness |
| Witness unavailable | Unknown/current witness state | Fail closed; do not claim commit |

## 4. Invariants and proof sketch

Let W be the witness sequence, L the local committed projection, and prefix(X,Y) mean X is an exact byte-for-byte prefix of Y.

- **W-MONO:** witness sequence increases by exactly one on a successful new append and never decreases.
- **W-CAS:** an append is accepted only when the caller's expected sequence and head equal the current witness head.
- **W-IDEMP:** one event ID maps to one exact raw-byte payload; exact retries return the same receipt, altered retries reject.
- **W-BYTES:** every witness entry binds the raw event bytes to their SHA-256 digest and event identity.
- **L-PREFIX:** after successful reconciliation, L is an exact prefix of W; after complete recovery, L = W.
- **NO-LOCAL-COMMIT:** local preparation alone never changes authoritative lifecycle state.
- **WITNESS-COMMIT:** lifecycle commitment occurs only at successful witness append.

**Inductive argument under the model assumptions:** Base state has empty W and L, so all prefix and sequence invariants hold. For a new append, W-CAS checks the unique current predecessor and next sequence; the witness adds exactly one entry, preserving all prior bytes and W-MONO. W-IDEMP prevents a second payload for the same event ID. The local store finalizes only from a matching receipt, so it can append only the exact next witness entry. Recovery first verifies that local history is a witness prefix, then copies the missing witness suffix; therefore L = W after complete recovery. Conflicting or ahead local state is quarantined rather than promoted.

This is a proof of the abstract state model only. It assumes the witness append itself is atomic, linearizable, durable and not rolled back; it does not prove those physical properties.

## 5. Executable research model

Added:
- .github/scripts/ncgs_witness_protocol_model.py
- .github/scripts/test_ncgs_witness_protocol_model.py

The model exercises commit ordering, pending-vs-committed semantics, lost-response retries, witness replay, local-store loss, exact byte binding, stale concurrent candidates, sequence/fork rejection, conflicting pending quarantine, witness unavailability and an external-anchor rollback counterexample.

The model deliberately treats event semantic/JCS verification as an upstream precondition. Its event digest is a raw-byte custody digest and MUST NOT be confused with NCGS event_hash.

## 6. Required proof boundary

**Established by the model tests (E-066):** protocol-state invariants and recovery behavior for the modeled transitions.

**Not established:**
- a real durable/linearizable witness backend;
- independent custody or authenticated witness receipts;
- anti-rollback protection of the witness itself;
- atomic persistence of witness log and external anti-rollback anchor;
- power-loss guarantees, filesystem/database fault behavior;
- cross-process or multi-host concurrency;
- production event-writer integration;
- trusted actor/owner-decision signature and key-registry verification;
- end-to-end NCGS-AC-016.

ORACLE INDEPENDENCE: NOT ESTABLISHED for physical persistence or production behavior. The protocol model is a separate abstract state model, not an independent deployed witness service.

## 7. Next finite verification boundary

The next required implementation experiment is a separate durable witness backend with:
1. independent storage identity and access boundary from the local projection database;
2. atomic unique-event append plus compare-and-swap head update;
3. durable exact event payload retention or a verifiable immutable payload archive;
4. idempotent lookup by event ID after ambiguous network outcomes;
5. cross-process writer races;
6. process termination at each commit/recovery boundary;
7. backup/restore and rollback challenge against a separately protected anchor;
8. exact commands, environment, stdout/stderr and exit codes.

This is continuation of F-017/F-018, not a claim that those findings are closed. No Documents normative file is changed by HRA-014.


## 8. Post-CI self-audit correction

The first exact-head CI run (E-064) passed the original 20-method model suite. A subsequent test-quality review found that T-201 reconstructed a fresh local projection without rehydrating the durable PREPARED payload, so it only proved that no local commit was inferred; it did not prove that a persisted pending event remains uncommitted after restart. T-201 is corrected to rehydrate the exact pending bytes and assert PENDING_UNCOMMITTED. The same review found that witness verification checked append-time duplicate IDs but did not independently detect a duplicated event ID injected into stored witness history. The verifier now checks uniqueness during full-history verification, with new T-219. These corrections preserve the earlier E-064 result as historical evidence; The corrected 21-method suite passed exact-head CI on EAX HEAD dd2e35537a0907682e6113c63c7140283470295b (E-066).

| NCGS-T-219 | MANDATORY | F-018/AC-016 | Duplicate event ID in stored witness history | WITNESS_DUPLICATE_EVENT_ID | HRA-014 witness protocol model | PASS — E-066 |
