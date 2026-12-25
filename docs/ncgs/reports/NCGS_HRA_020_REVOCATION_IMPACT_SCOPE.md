# HRA-020 — Revocation record impact-scope completeness

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-020
Change request: NCGS-CHG-039
Normative source: Documents PR #4, Rev0.3.2, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d
Source schema: `contracts/NCGS/schemas/revocation-record.schema.json`, blob `c84e14f12e9d9283a14d398918b5b585ab909fd5`
Status: SOURCE FALSE ACCEPTANCE REPRODUCED / EAX CANDIDATE AND REGISTER VERIFIED BY E-082 / NOT NORMATIVE

## 1. Normative requirement

NCGS §24.7 requires an immutable revocation record to identify the target, reason, issuer/authority, supporting evidence, affected contracts, requirements, decisions and baselines, plus a replacement reference when available. Revocation must preserve its target and must not silently erase the historical record.

## 2. Source-schema gap

The current source schema requires:
- `affected_contract_ids`.

It does not define fields for:
- `affected_requirement_ids`;
- `affected_decision_ids`;
- `affected_baseline_ids`.

The root schema is closed to undeclared properties. Therefore a conforming record cannot express the complete typed impact scope required by §24.7.

### CE-020-A — incomplete impact scope accepted

A valid source-schema revocation record was supplied with `affected_contract_ids` only and with no requirement, decision or baseline impact arrays.

Observed: the current source Draft 2020-12 schema accepts it.

Consequence: downstream consumers cannot distinguish "no affected requirements/decisions/baselines" from "impact scope was not recorded". A revocation registry cannot faithfully preserve the full impact set required for recomputation and gate invalidation.

This is a schema-level false acceptance. It does not prove that a deployed production revocation service has accepted such a record.

## 3. EAX candidate correction

Added research-only candidate:
`docs/ncgs/candidate/revocation-record-impact-scope-candidate.schema.json`

The candidate requires four explicit arrays:
- affected_contract_ids;
- affected_requirement_ids;
- affected_decision_ids;
- affected_baseline_ids.

Each array requires unique, non-empty, non-whitespace string identifiers. Empty arrays remain allowed for categories with no affected records; this avoids inventing a requirement that every revocation must affect every category.

A separate semantic oracle was added:
`.github/scripts/ncgs_revocation_impact_oracle.py`

Tests:
`.github/scripts/test_ncgs_revocation_impact.py`

The oracle independently checks presence, array type, identifier validity and uniqueness. It does not authenticate the issuer, verify signatures, apply revocations, or recompute downstream requirement states.

## 4. Failed attempt and correction preserved

Initial candidate CI at HEAD `7cf7e6ac6c1875cea9793061c0a06159f75dcff9` failed in all three suites:
- Push run 49265214779 / job 151569071927: FAILED, 503 tests, one failure.
- NCGS PR run 49265229025 / job 151569123496: FAILED, 531 tests, same failure.
- GigaChat Runner PR run 49265229032 / job 151569123122: FAILED, 531 tests, same failure.

Counterexample: a whitespace-only decision identifier passed the candidate's `minLength: 1` constraint. The assertion expected rejection but the schema accepted it. This exposed the familiar distinction between non-empty and non-whitespace values.

Correction: all four impact identifier arrays now use a non-whitespace pattern in addition to uniqueness and string typing. A regression test covers whitespace-only values in each category. The failed runs remain preserved as E-079; no test was removed or weakened.

## 5. Corrected exact-head CI — E-080

Corrected candidate HEAD:
`3b29cadf14b31c19183ddc6eb1634d9e86929dea`

- Push run 49265432840 / job 151569827520: SUCCESS; 504 tests in 8.045s; exact branch HEAD checked out.
- NCGS PR run 49265443923 / job 151569866859: SUCCESS; 532 tests in 5.286s; merge checkout `b9e52a4c2fd9dc7e4c000084f679fa8f46cbea9e`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + candidate HEAD.
- GigaChat Runner PR validation run 49265443921 / job 151569866607: SUCCESS; 532 tests in 6.406s; analyze skipped.
- All 15 revocation impact-scope tests passed in all three suites, including the whitespace-only regression.

## 6. Oracle independence and limitations

ORACLE INDEPENDENCE: ESTABLISHED FOR TYPED IMPACT-SCOPE COMPLETENESS ONLY. The procedural oracle is separate from JSON Schema validation.

NOT ESTABLISHED for:
- issuer authority and authenticity verification;
- cryptographic signature verification;
- completeness of impact discovery from the actual contract/evidence/decision graph;
- recomputation of current requirement verification after revocation;
- append-only durable persistence and rollback protection.

The current schema's `issued_by` string does not by itself prove issuer authority or authenticity. That remains an independent open verification obligation; this HRA does not claim to solve it.

## 7. Disposition

- NCGS-F-020: HIGH / REQUIRED.
- Candidate correction: VERIFIED by E-080 in EAX research only.
- Documents normative schema: NOT MODIFIED.
- NCGS source revision and spec_hash: unchanged.
- AC-019: NOT SATISFIED; remains NOT EXECUTED end-to-end.
- MTR: T-272..T-276 added under NCGS-CHG-039; MTR remains DRAFT / NOT FROZEN.

The candidate is a direct representation of the four impact categories named in §24.7. It remains non-normative until the owner approves a schema migration.


## 8. Register synchronization exact-head CI — E-081

The HRA-020 report, finding, change ledger, requirements register and MTR rows T-272..T-276 were committed at EAX HEAD `822597e6a8bfb1ece2d5ec6216b94f124f8601bf`. Exact-head push run 49266016499/job 151571820582 passed 504 tests in 7.993s. NCGS PR run 49266031112/job 151571871459 passed 532 tests in 5.360s on merge checkout `45e4a2249390c9b14b2f9370f0561f027dbcec4c`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat Runner PR validation 49266030973/job 151571872144 passed 532 tests in 15.387s; analyze skipped. All 15 revocation impact-scope tests passed. MTR and HRA-020 synchronization is VERIFIED; candidate remains non-normative and AC-019 remains open.


## 9. Evidence-register synchronization — E-082

E-082 records the exact-head CI for the HRA-020 report/evidence synchronization commit `cf1185a62dbf0a6629fb055ca2ca6fc2a5cf0049`: push run 49266304989/job 151572837964 passed 504 tests in 5.679s; NCGS PR run 49266320191/job 151572891192 passed 532 tests in 4.291s on merge checkout `16efd3618ef0ed8edaf4bdb49ded104d06d21927`; GigaChat Runner validation 49266320250/job 151572891304 passed 532 tests in 5.803s. Push and PR merge identities were confirmed in logs. The HRA-020 evidence/report register synchronization is VERIFIED. AC-019 remains NOT EXECUTED end-to-end.
