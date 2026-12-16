# HRA-029 — Human-review attestation Ed25519 verification candidate

Date: 2026-12-14  
Status: PARTIAL / EAX RESEARCH CANDIDATE ONLY  
Test: NCGS-T-322  
Finding: NCGS-F-028 (MEDIUM), with related unresolved boundaries in F-011, F-033 and F-034  
EAX implementation commit: `a5469c2877e2b5e0ef81801981e129b012f54701`

## 1. Source authority and requirement boundary

The only accessible NCGS Rev0.3.2 source is in Documents PR #4, OPEN / DRAFT / UNMERGED. Its `human-review-attestation.schema.json` requires a signature envelope with algorithm `Ed25519`, `key_id` and `value`. NCGS §§12.3 and 24.8 require authenticated reviewer authority and signed delegation records.

The source schema does not define canonical signed bytes, a signature domain separator, the trusted reviewer key registry format, the trust-root custody procedure, or key rotation/revocation history. This work proposes a candidate profile for human-review attestations only. It does not silently amend the source or claim that the same profile normatively governs owner approval decisions or delegation records.

## 2. Candidate implementation

Added:
- `.github/scripts/ncgs_review_signature_oracle.py`
- `.github/scripts/ncgs_ed25519_verify.mjs`
- `.github/scripts/test_ncgs_review_signature.py`
- `docs/ncgs/candidate/trusted-reviewer-key-registry-candidate.schema.json`
- `docs/ncgs/candidate/human-review-attestation-signature-profile-candidate.md`

The candidate payload is:

```text
UTF8("NCGS/HUMAN-REVIEW-ATTESTATION/v1\n") || RFC8785_JCS(attestation with only signature.value omitted)
```

The signed object retains `signature.algorithm` and `signature.key_id`, binding the selected key to the payload. The verifier:
1. Strictly parses attestation and registry bytes, rejecting duplicate JSON properties and non-finite constants.
2. Validates the attestation against the Documents source schema and the key registry against the EAX candidate schema.
3. Recomputes SHA-256(RFC8785(JCS(registry))) and compares it to a separately supplied trusted registry digest.
4. Binds reviewer ID, authenticated identity reference, allowed review scope, key ID, key algorithm, key validity interval and revocation state.
5. Checks the reviewer authority interval and configured independence from artifact authors.
6. Requires canonical base64 encoding, a 32-byte raw Ed25519 public key and a 64-byte signature.
7. Uses Node.js built-in `node:crypto` Ed25519 verification over the exact candidate payload bytes.
8. Fails closed if the Node runtime is unavailable or the signature is invalid.

The RFC 8032 known-answer vector is included as an independent cryptographic runtime check.

## 3. Regression tests

Eighteen new tests cover:
- valid signed attestation against a pinned registry;
- RFC 8032 known-answer vector;
- tampered attestation payload;
- cross-domain signature replay;
- missing/mismatched registry pin;
- reviewer/key revocation;
- expired key;
- unauthorized scope;
- authenticated identity mismatch;
- reviewer/artifact-author independence;
- unknown signing key;
- invalid signature base64;
- invalid public-key length;
- duplicate key IDs;
- duplicate JSON properties;
- wrong expected contract identity;
- unavailable Node runtime.

All 18 passed in the final exact-head CI runs.

## 4. Exact CI evidence

All final runs tested EAX branch HEAD `a5469c2877e2b5e0ef81801981e129b012f54701`.

- Push [49397514230](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49397514230), job 152038048505: SUCCESS, 734 tests, 5.358 s, exit code 0; checked-out SHA equals branch HEAD.
- NCGS PR [49397525256](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49397525256), job 152038086245: SUCCESS, 762 tests, 6.822 s, exit code 0. PR head `a5469c2877e2b5e0ef81801981e129b012f54701`; merge checkout `0def412ac8aebe685a9c7babc454a171cbe774d7`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + PR head; PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat validate [49397525258](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49397525258), job 152038086182: SUCCESS, 762 tests, 8.478 s, exit code 0. Analyze job 152038088943: SKIPPED, not PASS.

All 18 new test names are present in both NCGS job logs. Actions logs contain combined test-runner output; separate stdout/stderr artifacts were not uploaded.

## 5. Trust boundary and explicit non-claims

The verifier checks a registry digest but does not establish where the expected digest came from. A digest supplied by the same untrusted caller is not a trust root. No real trusted reviewer key registry or independently authenticated digest is present in the Documents PR tree.

Not implemented:
- owner-controlled registry trust-anchor custody;
- key enrollment and authenticated identity proofing;
- key rotation/revocation event history and archival verification;
- hardware-backed key custody;
- signature verification for owner approval decisions (`approval-decision`);
- signature verification for delegation records;
- general review-record lifecycle schema;
- durable event-store addressing, append-only persistence and crash recovery.

Therefore T-322 is **PARTIAL**, not PASS. NCGS-F-028's original whitespace-only identity/key/scope defect remains corrected in the EAX candidate, but cryptographic trust-root custody is open. F-011, F-033 and F-034 remain open. No AC-021 end-to-end acceptance, independent closure or Owner acceptance is claimed.

## 6. Next work

T-323: specify and test the general review-record lifecycle (assignment, scope, findings, recommendations, owner decisions, corrections, verification and closure), keeping the source requirement boundary explicit. Continue separately with trusted-key custody, delegation signature semantics, owner-decision signatures and event-store durability. No normative Documents source/schema or product repository was changed.
