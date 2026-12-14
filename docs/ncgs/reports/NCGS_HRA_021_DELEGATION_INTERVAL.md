# HRA-021 — Delegation validity interval ordering and time-window semantics

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-021
Change request: NCGS-CHG-040
Normative source: Documents PR #4, Rev0.3.2, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d
Source schema: `contracts/NCGS/schemas/delegation-record.schema.json`, blob `c7faa19c0cf25c47be5b292b599580c0519e8793`
Status: SOURCE FALSE ACCEPTANCE REPRODUCED / EAX SEMANTIC ORACLE AND REGISTER VERIFIED / TIME-BOUNDARY POLICY UNDERSPECIFIED

## 1. Normative requirement

NCGS §24.8 requires every delegated action to be supported by an immutable, signed, least-privilege, time-bounded delegation record. It explicitly requires expired delegations to be rejected.

The source schema requires `valid_from` and `expires_at` and validates each as `date-time`. It contains no cross-field invariant requiring `valid_from < expires_at`. There is no source-schema `allOf` rule or registered semantic validator for the ordering.

## 2. Source-schema counterexample

### CE-021-A — inverted interval accepted

Input:
- `valid_from = 2026-12-14T12:00:00Z`
- `expires_at = 2026-12-14T11:00:00Z`

Both values are individually valid RFC 3339 date-times. The exact source schema accepts the complete delegation record even though its validity interval is empty/inverted.

A second vector with `valid_from == expires_at` is also accepted.

This is a schema-level false acceptance. It does not prove a deployed production authorization gate has accepted the record.

## 3. Root cause

JSON Schema's `format: date-time` checks each timestamp independently. It does not compare the values of two properties. The contract does not define a separate, executable semantic rule for interval ordering or evaluation-time boundaries.

The necessary interval invariant is:

`valid_from < expires_at`

An interval with equal or reversed endpoints has no valid instant and cannot satisfy the ordinary meaning of a time-bounded delegation.

## 4. EAX semantic oracle

Added:
- `.github/scripts/ncgs_delegation_interval_oracle.py`
- `.github/scripts/test_ncgs_delegation_interval.py`

The oracle:
- requires both timestamps;
- requires timezone-aware timestamps;
- normalizes instants to UTC for comparison;
- rejects missing, malformed, naive, equal or reversed intervals;
- evaluates an injected instant as NOT_YET_VALID, WITHIN_VALIDITY_WINDOW or EXPIRED;
- fails closed on invalid interval/time input.

No system clock is read, so tests are deterministic.

## 5. Time-boundary assumption

The candidate uses `[valid_from, expires_at)`: start inclusive, expiry exclusive. This makes the delegation valid exactly at valid_from and expired exactly at expires_at.

The source contract does not explicitly define endpoint inclusivity. Therefore:
- `valid_from < expires_at` is treated as the necessary non-empty interval invariant;
- `[valid_from, expires_at)` is a candidate policy / HYPOTHESIS, not PROVEN normative semantics;
- owner confirmation is required before this boundary convention is promoted into the normative contract.

## 6. Exact-head test evidence — E-083

Candidate code HEAD:
`317c0a796795936a1c08021e8eb57241bc002692`

- Push run 49266566934 / job 151573723231: SUCCESS; 515 tests in 6.362s; exact branch HEAD checked out.
- NCGS PR run 49266577923 / job 151573762357: SUCCESS; 543 tests in 3.771s; merge checkout `0b351f75064c911f21a09d1288756e3c4d1233b3`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + candidate HEAD.
- GigaChat Runner PR validation run 49266577926 / job 151573762514: SUCCESS; 543 tests in 4.991s; analyze skipped.
- All 11 new delegation interval tests passed in all three suites, including source-schema false acceptance and interval-boundary vectors.

## 7. Oracle independence and limitations

ORACLE INDEPENDENCE: ESTABLISHED FOR TIMESTAMP PARSING, ORDERING AND EVALUATION-INSTANT COMPARISON ONLY. The procedural oracle is separate from JSON Schema validation and uses an injected time instant.

NOT ESTABLISHED for:
- Ed25519 signature verification;
- trusted key registry and issuer authority;
- approval-record authenticity;
- capability and scope enforcement;
- delegation revocation;
- production authorization integration;
- durable append-only delegation/revocation storage.

The oracle does not authorize actions; it validates only the temporal interval component.

## 8. Disposition

- NCGS-F-021: MEDIUM / REQUIRED.
- Candidate semantic oracle: TESTED in EAX research only.
- Documents normative schema: NOT MODIFIED.
- NCGS source revision and spec_hash: unchanged.
- AC-020: NOT SATISFIED; remains NOT EXECUTED end-to-end.
- MTR: T-277..T-280 added under NCGS-CHG-040; MTR remains DRAFT / NOT FROZEN.
- Time endpoint convention: UNDERSPECIFIED / OWNER CONFIRMATION REQUIRED.

No implementation authorization or owner approval is inferred.


## 9. Register synchronization exact-head CI — E-084

The HRA-021 report, finding, change ledger, requirements register and MTR rows T-277..T-280 were committed at EAX HEAD `e0f8d7762577dbb46c863edb4bad70e161d049e8`. Exact-head push run 49266957256/job 151575069978 passed 515 tests in 7.629s. NCGS PR run 49266977209/job 151575139857 passed 543 tests in 5.299s on merge checkout `8dc599385fe49da03b4706dc12c6f9305a05a49b`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat Runner PR validation 49266976930/job 151575140419 passed 543 tests in 3.454s; analyze skipped. All 11 delegation interval tests passed. MTR and HRA-021 synchronization is VERIFIED; AC-020 remains open.


## 10. Post-report exact-head CI — E-084

EAX HEAD `13500f1de72eb6103fe0e48d46b28ad6ed28f0fc` passed push run 49267518250/job 151576999404 (515 tests in 6.416s), NCGS PR run 49267530324/job 151577042967 (543 tests in 7.963s) on merge checkout `214eb952ab421b09a029fedb8c9c2837b32ad079`, and GigaChat Runner validation 49267530113/job 151577042534 (543 tests in 3.796s; analyze skipped). Exact push and PR identities were confirmed in logs. All 11 delegation interval tests passed. HRA-021/MTR synchronization VERIFIED; AC-020 remains NOT EXECUTED end-to-end.


## 11. Final register synchronization — E-085

The HRA-021 report/MTR/evidence synchronization at EAX HEAD `bda63f54dcf06117b0037955fbf559d9f924e0ca` passed push run 49267841477/job 151578114598 (515 tests in 6.416s), NCGS PR run 49267856966/job 151578167684 (543 tests in 7.963s), and GigaChat Runner validation 49267857049/job 151578167819 (543 tests in 3.796s). Push and PR merge identities were confirmed. E-085 records the final HRA-021 registry sync; endpoint convention remains HYPOTHESIS.
