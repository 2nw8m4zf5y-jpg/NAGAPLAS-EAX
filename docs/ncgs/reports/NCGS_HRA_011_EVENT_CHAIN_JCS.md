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

## 5. State continuity and event-schema integration

The first candidate was only a hash-chain verifier. The review identified two required integration checks that hash correctness alone cannot prove:
1. Each event after genesis must have `from_state == previous_event.to_state`. The oracle now emits `STATE_CHAIN_DISCONTINUITY` on mismatch.
2. Hash-valid bytes must still conform to the declared lifecycle event contract. `verify_event_chain` accepts an explicit Draft 2020-12 schema and uses `FormatChecker`; the HRA-008 owner-decision candidate schema requires both `owner_decision_ref` and `owner_decision_sha256` for approve, reject, reopen_for_revision, withdraw and reinstate.

The test fixtures were upgraded to complete valid state paths (including INITIALIZE genesis) for all five owner-controlled transitions. Negative tests independently omit the decision reference and digest for each transition. The event-chain test file now has 31 test methods, six more than the initial 25.

## 6. Exact-head CI result

On EAX head `30a6045e9e34669aecaa829d0ff5662fde622bb5`:
- Push run `49218891898`, job `151415660885`: SUCCESS; 372 tests in 1.662s.
- PR run `49218897475`, job `151415679770`: SUCCESS; 382 tests in 2.090s.
- GigaChat Runner PR run `49218898155`, job `151415681887`: SUCCESS; 382 tests in 0.955s.
- All 31 event-chain tests passed in both NCGS CI executions; all six new tests are included in the successful totals.

The 10-test difference between push and PR is not an unexplained runner discrepancy. Push checked out branch head `30a6045...`; PR checked out merge commit `0267ef527d66232bd987b4d9086fed79dfa3a2b7`, whose parents are main `46ffe107036aee3b8078387722dc10f7a75d6b98` and the PR head. Main advanced through merged PR #105. Exactly ten additional methods in `.github/scripts/test_gigachat_issue_runner.py` exist in the merge parent and are absent from the feature branch. The PR event payload base was `5a913d3...`, but checkout used the newer main merge parent `46ffe...`. Both sets passed.

## 7. Failed attempts and corrections retained

- Run `49218576326`: GigaChat Runner validation failed because its complete regression suite did not install the new pinned `rfc8785` dependency. The workflow now installs pinned `jsonschema[format]==4.23.0` and `rfc8785==0.1.4`.
- Runs `49218657835`, `49218657833`, `49218652389`: initial event decision fixtures lacked INITIALIZE genesis; all decision paths failed genesis validation. Fixtures were corrected to include a hash-linked genesis and complete valid state path.
- Run `49218804708`: missing-property assertions failed because the oracle diagnostics omitted the missing property name. Diagnostics now include `jsonschema.ValidationError.message`, allowing precise negative assertions.
- No tests were removed or weakened.

## 8. Verdict and remaining limits

PROVEN IN RESEARCH CI: RFC 8785 vector handling, Python/Node canonicalization parity in the same Ubuntu environment, raw-byte event hashing, chain linkage, event sequence/identity, genesis shape, state continuity and optional event-schema conformance including owner-decision references/digests.

NOT PROVEN: persistent append-only storage, transactionality, fork/truncation resistance, full runtime transition guard integration, trusted actor/owner authority resolution, cryptographic signature verification, cross-OS/runtime conformance. Therefore AC-016 and AC-017 remain NOT EXECUTED end-to-end. No Documents files changed.

## 9. Final register/artifact synchronization CI

On final research HEAD `73cf8eaac72e92bf2405c39413f1d39a14a2ac76`:
- NCGS push run `49219401570`, job `151417301806`: SUCCESS; 372 tests in 1.554s.
- NCGS PR run `49219406617`, job `151417316965`: SUCCESS; 382 tests in 1.587s.
- GigaChat Runner PR run `49219406695`, job `151417317156`: SUCCESS; 382 tests in 1.872s.
- PR merge checkout `46b291d3e303cd6e714581544642b30320d946bc`, parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `73cf8eaac72e92bf2405c39413f1d39a14a2ac76`.
This confirms the research-register restoration and documentation updates do not break either CI path. The current EAX PR remains open/draft/unmerged; Documents remains unchanged.

