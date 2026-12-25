# HRA-024 — Human attestation reference and exact-content binding

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-024
Change request: NCGS-CHG-043
Normative source: Documents PR #4, Rev0.3.2, §24.8; evidence schema blob f80c16400481b1e2ce878da0a720cb0d506785e9; human-review-attestation schema blob 66db236bb9e7e3e6640ebb0813d4b20d58048bac
EAX baseline: 09b3f04c859dd163ebd1433f8bbd40e5c7909670
Status: CROSS-RECORD CONTROL GAP REPRODUCED IN EAX CANDIDATE / RESEARCH VERIFIER TESTED / NOT PRODUCTION

## 1. Normative basis

NCGS §24.8 requires a separate human review-attestation record for AI-authored or materially AI-assisted evidence. It requires the attestation to bind the exact contract ID, revision, spec_hash, artifact hashes and reviewed diff; identify an authenticated human reviewer; include review scope, checklist/results, findings, decision and timestamp. The validator must reject missing, stale or hash-mismatched attestations.

The Documents evidence schema carries `human_review_attestation_ref` as a string. The attestation schema defines the corresponding fields, but JSON Schema alone cannot resolve a reference and compare values across two separate records.

## 2. Candidate false-acceptance gap

The EAX candidate evidence schema from HRA-019 requires a non-empty `human_review_attestation_ref` for AI/MIXED evidence. Its initial semantic oracle checked only that the reference was a non-empty string and that AI provenance existed. It did not receive or resolve the attestation object, compare contract/revision/spec identity, bind artifact hashes, or compare the reviewed diff hash.

This is a demonstrated limitation of the EAX candidate validator, not proof that a deployed production gate accepted a mismatched attestation. No production NCGS validator was available for end-to-end testing.

## 3. EAX research correction

Added:
- `.github/scripts/ncgs_attestation_binding_oracle.py`
- `.github/scripts/test_ncgs_attestation_binding.py`

The independent procedural checker now requires:
- an attestation object whose ID equals the evidence reference;
- exact contract_id, contract_revision and spec_hash equality;
- reviewer_type HUMAN and decision ATTESTED;
- non-empty authenticated reviewer identity, review scope and checklist;
- no FAIL item in a checklist marked ATTESTED;
- exact set equality between evidence artifact SHA-256 values and reviewed artifact hashes;
- equality between attested reviewed_diff_sha256 and an externally supplied expected diff SHA-256;
- Ed25519 signature metadata with non-empty key ID and value.

The expected diff digest is an explicit input from the caller. The verifier fails closed if it is absent or malformed; it does not invent the diff source.

## 4. Tests and exact-head evidence — E-091

Candidate verifier commit: `22056063d82b91f92f12034dda3bccafb071c19d`.

- Push run 49270595543 / job 151587571271: SUCCESS; exact branch HEAD checked out; 557 tests in 4.998s.
- NCGS PR run 49270605230 / job 151587604701: SUCCESS; 585 tests in 7.555s; merge checkout `0f49da62f92b2a5740a72925cdbb57a7f6784270`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + candidate HEAD.
- GigaChat Runner PR validation 49270605333 / job 151587605048: SUCCESS; 585 tests in 4.659s; analyze skipped by workflow policy.
- All 16 new attestation-binding tests passed in all three suites.

## 5. Oracle independence and limitations

ORACLE INDEPENDENCE: ESTABLISHED for the tested cross-record semantic binding rules. The verifier is procedural Python and does not invoke JSON Schema validation.

NOT ESTABLISHED for:
- Ed25519 signature cryptographic verification;
- trusted-key registry lookup, key revocation and reviewer authority;
- authenticated identity resolution;
- provenance completeness/authenticity;
- proof that the supplied expected diff digest is the canonical diff of the exact reviewed change unless the caller independently establishes that digest;
- durable append-only persistence and production gate integration.

The checker validates signature metadata shape only. It MUST NOT be described as authenticating a signature or reviewer.

## 6. Disposition

- NCGS-F-024: MEDIUM / REQUIRED.
- EAX research verifier: IMPLEMENTED / exact-head CI VERIFIED.
- Documents normative schemas and Rev0.3.2 source: NOT MODIFIED.
- NCGS source revision and spec_hash: unchanged.
- Production integration: NOT EXECUTED.
- AC-021: NOT SATISFIED end-to-end.
- MTR remains DRAFT / NOT FROZEN.

The correction closes only the EAX research-oracle gap. It does not close the production authentication, cryptographic trust, durable-storage or owner-acceptance obligations in §24.8.


## 7. Register synchronization exact-head CI — E-092

After HRA-024, NCGS-F-024, NCGS-CHG-043, MTR T-290..T-293, requirements, research, evidence and handoff were synchronized, EAX HEAD `a22605083bae3f5b029e88a62ae8a387f4ec5d31` passed:

- Push run 49270992470 / job 151588896385: SUCCESS; exact HEAD; 557 tests in 7.690s.
- NCGS PR run 49271002533 / job 151588928327: SUCCESS; 585 tests in 7.585s; merge checkout `e4eb5d078fd4e9399eef5bb340951ef49963b81e`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat Runner PR validation 49271002409 / job 151588928491: SUCCESS; 585 tests in 3.609s; analyze skipped.

All 16 attestation-binding tests passed. HRA-024 and register synchronization are VERIFIED for this EAX research branch. This does not verify production signature authenticity or satisfy AC-021 end-to-end.
