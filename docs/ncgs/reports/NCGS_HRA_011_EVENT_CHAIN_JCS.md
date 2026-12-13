# HRA-011 — NCGS lifecycle event-chain hashing and RFC 8785 verifier

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Findings: NCGS-F-016 / AC-016 / AC-017
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Status: RESEARCH CANDIDATE / CI PENDING / PRODUCTION NOT VERIFIED

## 1. Confirmed gap

The existing ncgs_lifecycle_oracle.validate_event checks transition-table legality and transition guards but does not calculate or verify event_hash, previous_event_hash linkage, contiguous chain sequence, duplicate event IDs or immutable chain identity. The current schema only validates field shapes. Therefore AC-016 event-chain integrity and AC-017 deterministic event hashing are not established by the current lifecycle oracle.

Normative source §24.4 specifies:
- RFC 8785 JCS over UTF-8;
- omit only event_hash from event hash input;
- retain previous_event_hash in the hash input;
- SHA-256;
- reject duplicate keys, non-finite numbers, invalid Unicode and non-JCS values;
- pass RFC 8785 vectors.

## 2. Candidate implementation

Added .github/scripts/ncgs_event_chain_oracle.py:
- parses raw UTF-8 event bytes with duplicate-key rejection and non-finite-number rejection;
- canonicalizes each event with RFC 8785 after removing only event_hash;
- calculates SHA-256;
- verifies event IDs are unique, sequence is contiguous from 1, all events retain the same contract/revision/spec_hash identity, genesis is INITIALIZE/null→DRAFT/explicit null previous hash, and each later previous_event_hash equals the preceding event_hash;
- reports event hash mismatch, malformed JCS, invalid linkage and identity/sequence errors;
- does not sort events or mutate them.

Dependency: pinned rfc8785==0.1.4, a pure-Python no-runtime-dependency RFC 8785 implementation under Apache-2.0. A separate Node 22 reference implementation uses ECMAScript JSON.stringify with explicit UTF-16 key ordering and invalid-Unicode/non-finite rejection. Python and Node outputs are compared on the RFC primitive sample, number edge cases and UTF-16 key-order case.

References:
- RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html
- rfc8785 0.1.4: https://pypi.org/project/rfc8785/

## 3. Tests

Added .github/scripts/test_ncgs_event_chain_oracle.py (25 test methods):
- RFC 8785 Appendix B binary64 number vectors;
- RFC §3.2.2 primitive serialization sample;
- UTF-16 property-key ordering;
- non-finite and lone-surrogate rejection;
- Node/Python parity on canonicalization examples and number edge cases;
- valid two-event chain;
- event_hash omission and previous_event_hash inclusion;
- previous-hash break, body tamper, sequence gap, wrong genesis, duplicate event ID, revision identity drift and unsorted input;
- duplicate JSON keys, invalid UTF-8, non-finite raw JSON, invalid Unicode raw event;
- explicit null genesis fields and empty-chain rejection.

## 4. Limits

- This verifies a supplied event-chain snapshot; it cannot prove the backing store is append-only, immutable or transactionally protected against truncation/forking.
- The verifier does not resolve trusted actor/owner authority, cryptographically verify decision signatures, or run the full transition-state guard oracle.
- Node and Python implementations are compared in the same Ubuntu CI environment. This is cross-implementation parity, not yet cross-OS/platform conformance.
- The rfc8785 package is a third-party dependency. It is pinned and independently cross-checked; dependency approval and long-term maintenance policy remain owner-controlled.
- AC-016 remains NOT EXECUTED until persistent append-only storage and full authorization/transition integration are verified. AC-017 remains NOT EXECUTED until cross-platform vector runs are retained.

No Documents files changed.
