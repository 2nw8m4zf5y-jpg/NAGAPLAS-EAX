# HRA-025 — Deterministic baseline, typed guards, reviewer authority, revision lineage and event addressing

Date: 2026-12-14
Status: PARTIALLY COMPLETE / EAX RESEARCH ONLY

Normative source: Documents PR #4, branch contracts/120-functions-and-ai-copilot-20261213, HEAD 3250d017b83ae67d3f2e97bdfa0fb4641f070054.
Source file: contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d, declared Rev0.3.2.
Historical Rev0.2.0 source blob: d5daba603be0a4a0ee81073b936bedb9f8170b91.
Source spec_hash: 75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a.
EAX research branch: research/ncgs-governance-audit-20261213.
EAX code HEAD: 20151806bdd0f4f6c3c2eb93ed26cf33f6b35d82.

## 1. Scope and boundary

This tranche covers deterministic baseline generation, typed lifecycle guard evidence, conditional guard evaluation, reviewer authority, revision lineage, event-store address identity and cross-section interactions. All implementation is EAX research-candidate code. No production NAGAPLAS implementation, NCGS owner approval, Documents normative schema change or NCGS acceptance closure is claimed.

## 2. Baseline manifest and bootstrap binding

The EAX candidate generator creates a sorted registry projection, computes canonical JCS digests, rejects duplicate JSON properties/non-finite values, and validates provenance structure. The immutable candidate schema adds source-artifact and test-evidence provenance fields absent from the current source baseline schema.

A concrete candidate defect was found: the initial bootstrap candidate accepted Rev0.3.2 and did not bind the approval spec_hash to the exact registry row. Source §24.10 limits the one-time bootstrap exception to NAGAPLAS-CGF-001 Rev0.2.0. The candidate now fixes the bootstrap contract ID/revision, requires exactly one matching APPROVED registry row, compares spec_hash and requires a non-null SHA-256 transition head. The approval-binding fixture was corrected to Rev0.2.0. T-312: 34 tests PASS.

Remaining: provenance refs are format/shape checked but not all resolved against actual GitHub commit bytes. The real Rev0.2.0 approval record, APPROVED event and pilot contracts are not present as resolvable Documents artifacts. Actual baseline generation remains NOT EXECUTED. F-026/F-027; T-320/T-327.

## 3. Typed lifecycle guard evidence and conditional policy

The typed-evidence resolver checks exact immutable bytes, record_type, contract_id, contract_revision, spec_hash, duplicate reference IDs, duplicate JSON properties, non-finite JSON and event-field-to-reference binding.

The first resolver only evaluated unconditional required_kinds_by_event. The candidate now evaluates explicit conditional policy:
- AI/MIXED author_type on approve requires HUMAN_ATTESTATION.
- withdraw from APPROVED/ACTIVE/DEPRECATED requires WITHDRAWAL_IMPACT.
- missing conditional policy, missing author_type context and invalid author_type fail closed.
- author_type is never inferred from event actor_type.

T-313: 17 core tests PASS. T-319: 9 conditional tests PASS.

Remaining: guard_context is caller-supplied; this oracle does not authenticate its provenance. T-321 remains NOT EXECUTED. F-032 is corrected in the EAX candidate only.

## 4. Reviewer authority

The reviewer-authority candidate validates reviewer membership, identity reference, scope, validity interval, revocation, authorized signing key and reviewer/author independence. Whitespace-only reviewer IDs, identity refs, scopes and key IDs are rejected. T-314: 19 tests PASS.

Remaining: no cryptographic signature verification, trusted-key custody/rotation/revocation service or full general review-record lifecycle is implemented. A reviewer registry entry is not a review record. T-322/T-323 remain NOT EXECUTED. F-028 corrected in EAX candidate; F-033 remains open.

## 5. Revision lineage

The revision-lineage oracle validates SemVer syntax, predecessor existence, one-root lineage, acyclicity and declared change classification. It now fails closed on malformed predecessor/classification types and oversized numeric components. T-315: 18 tests PASS.

Remaining: the oracle trusts declared PATCH/MINOR/MAJOR classification; it does not derive semantic change class from the source diff or prove migration compatibility. T-326 NOT EXECUTED. F-029 corrected in EAX candidate.

## 6. Event-store addressing

The event-address candidate binds store identity, contract ID, revision, spec_hash, stream ID, sequence, event ID, event hash and exact raw-byte digest. T-316: 10 tests PASS.

Remaining: this is a structured address tuple, not a normative URI/path or durable storage implementation. No append-only physical store, crash recovery, idempotent retry or concurrency test is complete. T-324 NOT EXECUTED. F-030 remains open.

## 7. Cross-section contradictions and source gaps

T-317 adds eight characterization tests for missing typed event refs, general review-record schema, event-address resolution, revision machine encoding, approval references, baseline provenance and initiator/writer/signer role separation.

T-318 proves a direct EAX candidate conflict: the baseline generator requires transition_head to be a SHA-256 string, while the approval-binding oracle compares transition_head to event_id. Source §24.6 and its schema do not define the representation. No unilateral interpretation was selected. F-031 remains OPEN / OWNER DECISION REQUIRED. F-033 and F-034 remain open.

## 8. Exact CI evidence

At EAX code HEAD 20151806bdd0f4f6c3c2eb93ed26cf33f6b35d82:
- Push run 49376184508/job 151962069357: 696 tests, SUCCESS; exact checkout equals branch HEAD.
- NCGS PR run 49376198058/job 151962119265: 724 tests, SUCCESS; merge checkout 4ed93a48e8c80c3efe47a89509b76c168e214cf6, parents main 65627f204275f984e2b133f7a7e912062b7a4a4c plus branch HEAD.
- GigaChat validate run 49376198042/job 151962121145: 724 tests, SUCCESS; analyze job 151962123941 SKIPPED.

The 28-test difference is due to the PR merge checkout including tests from base main. Results are not transferred between SHAs. Iterative failures are preserved in E-112.

## 9. Findings and remaining work

F-026: source baseline schema provenance gap; candidate partial only.
F-027: bootstrap binding defect; corrected in EAX candidate.
F-028: reviewer blank-identity acceptance; corrected in EAX candidate.
F-029: malformed revision-lineage input; corrected in EAX candidate.
F-030: canonical event-store address/persistence gap; open.
F-031: transition_head representation conflict; owner decision required.
F-032: conditional guards; evaluator implemented, context authenticity open.
F-033: general review-record schema absent.
F-034: initiator/decision-maker/record-author/writer/signer separation underspecified.

T-320..T-328 remain NOT EXECUTED or BLOCKED. No NCGS acceptance criterion is closed. The Master Test Register remains DRAFT / NOT FROZEN.

## 10. Next operations

1. Resolve baseline source-artifact and test-evidence refs against exact GitHub commit bytes.
2. Authenticate guard_context against exact contract metadata and event identity.
3. Implement cryptographic reviewer signature verification and trusted-key governance.
4. Define the complete general review-record lifecycle.
5. Obtain an owner decision for transition_head representation.
6. Define canonical event-store addressing and verify durable append/recovery/concurrency.
7. Separate initiator, decision-maker, record author, writer and signer.
8. Implement semantic revision classification and migration compatibility checks.
9. Execute actual Rev0.2.0 bootstrap and pilot baseline only when real approval/event/registry artifacts are available.

## 11. Documents synchronization

A separate NON-NORMATIVE HRA-025 memo is persisted in the Documents PR #4 branch at contracts/NCGS/research/NCGS_AUDIT_SYNC_2026-12-14_HRA-025.md. Documents commit 1e97bdd17fc838277fa1d0786ca3ef7811460de3; blob 3b2095e7801859534e553dcbdb446cad3f62194b. Read-back verified exact contents. Documents push run 49378877754/job 151971737189 and PR run 49378894880/job 151971803162 each passed 13 tests. Rev0.3.2 and Rev0.2.0 source blobs are unchanged. PR #4 remains OPEN / DRAFT / UNMERGED. No normative contract/schema change and no NCGS AC closure.
