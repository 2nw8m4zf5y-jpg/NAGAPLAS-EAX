# HRA-012 — Append-only lifecycle event-store protocol model

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-017
Related: NCGS-F-016 / AC-016
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Status: ABSTRACT CANDIDATE MODEL / CI VERIFIED / NOT PRODUCTION-VERIFIED

## 1. Confirmed counterexample: hash chains do not prove tail completeness

A valid event chain can be truncated to a valid prefix. The prefix still has correct event hashes, contiguous sequence from genesis, stable identity, valid state transitions and correct previous-event links. A self-contained verifier has no information that later events once existed.

Therefore hash-chain integrity alone proves consistency of supplied bytes, not append-only persistence or completeness of the current tail. Detection requires a trusted external checkpoint containing at least the expected head hash and sequence. The checkpoint must be protected independently of the event bytes; if both can be rolled back together, truncation remains undetectable.

## 2. Candidate model

Added `.github/scripts/ncgs_append_only_event_store_model.py`.

### State

`EventStoreSnapshot` is a frozen dataclass containing:
- contract_id;
- contract_revision;
- spec_hash;
- immutable tuple of raw event bytes.

### Snapshot validation

`validate_store_snapshot`:
- validates the complete supplied event chain and candidate event schema;
- checks snapshot identity against genesis identity;
- checks event count against a separately supplied trusted sequence;
- checks computed head hash against a separately supplied trusted head hash;
- accepts the empty store only with trusted sequence 0 and null trusted head.

### Append transition

`append_event` requires:
- caller's expected_head_hash equals trusted_head_hash (compare-and-swap precondition);
- current snapshot matches trusted head and sequence;
- candidate is raw immutable bytes;
- exact contract/revision/spec_hash identity;
- next contiguous sequence;
- previous_event_hash equals trusted head;
- full chain and event-schema validation succeeds.

Acceptance returns a new snapshot with `old_events + (raw_event,)`, preserving all prior bytes as an exact prefix, plus the next trusted head hash and sequence. Rejection returns the original snapshot unchanged.

## 3. Properties and counterexamples

- P1 — Prefix preservation: accepted transition retains every prior raw event byte-for-byte and in order.
- P2 — Monotone sequence: accepted append advances sequence by exactly one.
- P3 — Head continuity: accepted candidate links to the trusted current head and becomes the next head.
- P4 — Stale writer rejection: a writer with an outdated expected head is rejected after another writer advances the store.
- P5 — Snapshot anchor: a truncated snapshot is rejected when compared with the trusted prior head hash and sequence.
- C1 — No anchor: the same truncated prefix passes self-contained hash-chain verification. This is a demonstrated counterexample, not a hypothetical.

## 4. Tests

Added `.github/scripts/test_ncgs_append_only_event_store_model.py` (18 test methods):
- valid genesis and next append;
- exact-prefix preservation and input immutability;
- stale compare-and-swap writer;
- valid truncated-prefix counterexample without external anchor;
- truncation detection with trusted head+sequence;
- wrong head/sequence fail-closed;
- sequence gap and previous-hash mismatch;
- identity drift, duplicate event ID and event hash tampering;
- schema-invalid event, non-byte candidate, malformed existing snapshot;
- mutable event collection rejected.

## 5. Exact-head CI

On EAX head `ee9ee28d9fbd34b86cb05e3651943a5e254be697`:
- Push run `49220428620`, job `151420559616`: SUCCESS; 390 tests in 2.700s.
- PR run `49220436943`, job `151420585199`: SUCCESS; 400 tests in 3.311s.
- GigaChat Runner PR run `49220436997`, job `151420585356`: SUCCESS; 400 tests in 3.759s.
- All 18 HRA-012 tests passed in all three runs.
- PR merge checkout `ad90b0eef15e850871f1e1525ef16e82bacf5c8b`, parents main `46ffe107036aee3b8078387722dc10f7a75d6b98` + branch head `ee9ee28d9fbd34b86cb05e3651943a5e254be697`; Git Data API confirms.

Failed attempt `49220331794` is retained: the new truncation test compared an empty list to an empty tuple. The assertion was corrected to the actual return type; no test was removed or weakened.

## 6. Limits and verdict

PROVEN IN THE ABSTRACT MODEL: accepted append preserves the prior byte prefix; stale expected-head requests are rejected; sequence/hash/identity/schema violations fail closed; an external trusted head+sequence detects truncation of a valid prefix.

NOT PROVEN: persistent storage, immutable disk/database records, transaction atomicity between event and checkpoint, crash recovery, real multi-process concurrency, cross-node CAS, checkpoint authentication/independent custody, backups/retention, cryptographic signatures or trusted actor authority.

The model is not a storage implementation and must not be used to claim AC-016 complete. The next bounded research step is a persistent EAX-only prototype and adversarial crash/concurrency testing. No Documents files or main branch changed.
