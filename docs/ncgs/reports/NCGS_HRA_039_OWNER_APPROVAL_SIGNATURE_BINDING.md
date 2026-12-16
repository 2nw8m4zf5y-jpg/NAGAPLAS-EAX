# HRA-039 — Signed owner approval-decision cross-binding candidate

Date: 2026-12-16  
Mission: NAGAPLAS-NCGS-AUDIT-001  
Finding: NCGS-F-011 (Issue #138); related F-013 / F-014 / F-027 / F-031 / F-034  
Test: extension of NCGS-T-322 / approval-binding T-068  
Status: EAX RESEARCH CANDIDATE / EXACT-HEAD CI VERIFIED / PARTIAL / NOT NORMATIVE

## 1. Canonical source and authority

Canonical Documents source: contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d, Documents main commit 93216726ff4cf8d92319855753083f0133cda188.

Relevant requirements:
- §12.3 distinguishes review findings, recommendations, Owner decisions and verified corrections.
- §18 states the Owner has final project authority and that role titles alone do not establish delegated permission.
- §24.3 requires an authorized Owner decision for approval, bound to exact spec_hash and applicable review evidence.
- §24.8 prohibits AI/automation from creating or signing human approval records and keeps human attestation separate from Owner approval.
- §28.3 requires a separate immutable approval-decision artifact bound to contract_id, exact revision and spec_hash; the approval transition must reference it. No valid external decision means no approval is established.

No canonical Documents source, schema, approval policy, key registry or trust anchor was changed.

## 2. Confirmed gap

HRA-005 created an EAX candidate approval-decision schema and exact decision/event/bootstrap binding oracle, but explicitly left Ed25519 verification and trusted authority-registry resolution unimplemented. HRA-029/T-322 later implemented Ed25519 verification for human-review attestations only, with a separate domain separator and reviewer registry. Reusing the reviewer profile or key registry for owner approval would conflate distinct authority domains.

## 3. EAX-only candidate implementation

Added:
- .github/scripts/ncgs_owner_approval_signature_oracle.py
- .github/scripts/test_ncgs_owner_approval_signature.py
- docs/ncgs/candidate/trusted-owner-key-registry-candidate.schema.json
- docs/ncgs/candidate/owner-approval-decision-signature-profile-candidate.md

The candidate uses a distinct domain separator, NCGS/OWNER-APPROVAL-DECISION/v1, and RFC 8785 JCS of the complete decision object with only signature.value omitted. It verifies:
1. Strict UTF-8/JSON parsing, duplicate-property and non-finite-number rejection, exact bytes/object equality.
2. Decision and owner-registry schema validity with date-time format checks.
3. Registry snapshot SHA-256(JCS) against an injected expected digest.
4. Unique owner/key IDs and exact owner identity, authority reference, scope and requirement-set authorization.
5. Owner and key validity intervals and revocation status at the signed decision time.
6. Ed25519 signature validity through the existing Node.js crypto verifier, while retaining a distinct owner-approval domain.
7. Exact decision-to-approval-event binding by the existing T-322 approval oracle: decision ID/reference, exact decision-byte SHA-256, contract/revision/spec_hash, HUMAN event actor/approver identity and decision-before-event chronology.

The verifier fails closed if Node.js crypto is unavailable. The resolver/trust root remains injected; no network or production authority lookup is performed.

## 4. Regression tests

Fifteen tests total use synthetic RFC 8032 Ed25519 key material (14 initial tests plus one fail-closed malformed-registry regression) and cover:
- valid signed decision and exact event binding;
- separate owner-approval vs human-review domain separator;
- signed payload tampering even after the event digest is recomputed;
- exact decision bytes/object mismatch;
- missing/mismatched owner-registry trust pin;
- duplicate JSON properties in registry;
- owner identity and authority reference mismatch;
- unknown owner;
- owner/key revocation;
- owner/key expiry;
- scope type and requirement-ID authorization;
- unknown signing key and duplicate key IDs;
- exact revision/event mismatch;
- unavailable Node crypto runtime;
- malformed owner-registry structure fails closed before set operations.

The private key is a public RFC 8032 test vector used only for synthetic tests. No production key or credential is present.

## 5. Initial implementation CI evidence

Implementation/test HEAD `11f39385835428f8174a488153ee443ff46ab6ae`.
- Push run [49801860190](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49801860190), job `153435819081`: SUCCESS; 883 tests; checked-out SHA exactly equals implementation HEAD.
- NCGS PR run [49801868946](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49801868946), job `153435849164`: SUCCESS; 911 tests; PR head exactly equals implementation HEAD. Merge checkout `c6c3eca2e5c4d6b3a1691d6fb4b1b1f69ab14386`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + implementation HEAD; PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat PR validation [49801868991](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49801868991), job `153435850013`: SUCCESS; 911 tests; analyze job `153435853830` SKIPPED.

All 14 initial owner-approval signature tests are visible in the initial push and PR full-suite logs; the additional malformed-registry test is verified below. Synthetic RFC 8032 key material only; no production key is present.

## 6. Fail-closed hardening and final exact-head CI

A post-implementation review found that schema-invalid owner-registry structures could reach Python set operations after schema errors had already been recorded. The verifier now returns schema errors before semantic iteration, preventing uncaught type errors. One regression test supplies a non-string owner_id.

Latest implementation/test HEAD: `64d404eeef82126b29be162483257a4cca79585f`, parent `ed6c7b7c6e0c27112520e8fc068cc284f776eb7c`. Verifier blob `7ec3a00238299f524a2037c8d511c90660f3fe4a`; test blob `cd06c3fa5ab85380c89bd71cfbf5d3d497af2efc`.
- Push [49803268110](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49803268110), job `153440661243`: SUCCESS; 884 tests; checked-out SHA exact.
- NCGS PR [49803282300](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49803282300), job `153440716620`: SUCCESS; 912 tests; PR head exact. Merge checkout `10f03d8d1e140183458d0e12fbcf72d8aa6a6d3b`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + implementation HEAD; PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat PR validation [49803281814](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49803281814), job `153440710111`: SUCCESS; 912 tests; analyze job `153440712615` SKIPPED.

All 15 owner-approval signature tests are visible in the final push and PR logs.

## 7. Remaining limitations

- The trusted owner-registry digest origin/custody is not established.
- No real owner registry, identity proofing, owner key enrollment, rotation/revocation history or hardware-backed custody exists in Documents.
- Ed25519 is not explicitly mandated by the source contract for approval decisions; this is a candidate security-strengthening profile requiring Owner approval.
- The source's owner-delegation and authenticated identity policy remains incomplete.
- AI/MIXED review-attestation reference matching remains a reference-binding check here; cryptographic human-review verification remains a separate verifier and must be integrated by a future cross-record gate.
- No real approval decision, lifecycle event, bootstrap manifest, activation or Owner acceptance is created.
- F-011 remains OPEN; T-322 remains PARTIAL. No finding is closed.

## 8. Next boundary

Keep this candidate separate from the human-review signature protocol. Next, bind owner-decision signatures to authenticated owner authority and typed lifecycle-event persistence only after the Owner-controlled trust-root and lifecycle-record interfaces are available. No normative source change is authorized or implied.


## HRA-039 register synchronization verification — EAX commit e0a75b9c28116f1a4063da88a6ad254588eb9398

The HRA-039 report, Findings Register, Master Test Register, Evidence Register, Change Ledger, Master Research, Document Sync and Audit Handoff were committed together at EAX research branch HEAD `e0a75b9c28116f1a4063da88a6ad254588eb9398`, parent implementation/test HEAD `11f39385835428f8174a488153ee443ff46ab6ae`. Read-back confirmed all eight files contain the HRA-039 update.
- Push run [49802524165](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802524165), job `153438125320`: SUCCESS; 883 tests; checked-out SHA exactly equals sync commit.
- NCGS PR run [49802535467](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535467), job `153438163077`: SUCCESS; 911 tests; PR head equals sync commit. Merge checkout `c54fe8cee415ad2e98c87bdfe7bbbf2c01d26e7d`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + sync commit; PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat PR validation [49802535477](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535477): SUCCESS; 911 tests; analyze SKIPPED.

This verifies the synchronized register/report snapshot, not normative NCGS acceptance. F-011 remains OPEN; T-329 PARTIAL; no Owner approval, independent closure or Documents source change.


## Current canonical-source recheck

Documents main has since advanced to `ecbdbd8784aa63882b3ae900c39596fce8a330b3` because `Prompts/002_NCVES.md` was added. The canonical NCGS Rev0.3.2 source still reads as blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`; no NCGS contract or schema changed. The new NCVES prompt is a separate research mandate and does not change this NCGS work package.


## HRA-039 final register synchronization — EAX commit 2eb2a56ec912b8d799936e89f08e3dc980e053bb

The final report and operational registers were synchronized at commit `2eb2a56ec912b8d799936e89f08e3dc980e053bb`, parent implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f`. Read-back was performed for all eight updated files.
- Push [49803715092](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49803715092), job `153442187307`: SUCCESS; 884 tests; checked-out SHA exact.
- NCGS PR [49803727540](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49803727540), job `153442230659`: SUCCESS; 912 tests; PR head exact. Merge checkout `753d0eb987740449b98db42912664f1566a851f7`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + sync commit; PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat PR validation [49803727699](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49803727699), job `153442231200`: SUCCESS; 912 tests; analyze job `153442234052` SKIPPED.

Current Documents main is `ecbdbd8784aa63882b3ae900c39596fce8a330b3`; canonical NCGS Rev0.3.2 blob remains `2eab2b84e087d60aba96e736aa000d7ae119d95d`. No normative Documents change. F-011 remains OPEN; T-329 PARTIAL; no Owner approval or independent closure.
