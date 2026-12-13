# HRA-005 — NCGS approval-decision artifact and immutable binding

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-011
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Source schema blobs: transition event e512cb71acb13de45d93275512c12441358e8c4d; baseline manifest f19c3ffe5fae4bd863fd6937404e2f10a9a5d675
Status: CANDIDATE RESEARCH / NOT NORMATIVE / NO DOCUMENTS PATCH

## 1. Normative source requirements

§28.3 requires a separate immutable approval-decision artifact bound to contract_id, exact revision and spec_hash. The approval transition event must reference that artifact. The absence of a valid external approval decision means no approval is established.

§24.3 requires the approve transition to be based on an authorized owner decision, zero open BLOCKING conflicts, complete required reviews, exact spec_hash match and applicable human attestation. The event schema requires owner_decision_ref and actor_type HUMAN for approve, but owner_decision_ref is only an untyped string. It has no digest binding to the referenced artifact.

§24.10 requires the initial bootstrap manifest to include the exact NCGS revision's approval record and APPROVED event. The current baseline-manifest schema has no declared bootstrap_approval field or explicit decision/event content hashes.

## 2. Confirmed schema gaps

1. No approval-decision schema exists in the seven-schema Documents package.
2. Current transition-event schema has owner_decision_ref as a string only; it does not bind the referenced immutable artifact by content digest.
3. Current baseline-manifest schema cannot express an explicit top-level bootstrap_approval binding because the root is closed and the property is absent.
4. Current transition-event schema accepts a reject event without owner_decision_ref, despite §24.3 requiring an authorized owner decision for reject. This is an adjacent owner-decision reference gap; the current candidate only formalizes APPROVE and does not silently solve rejection semantics.

## 3. Candidate artifact model

Added `docs/ncgs/candidate/approval-decision.schema.json`. It defines a separate owner approval record with:
- stable decision_id and decision_type=APPROVE;
- exact contract_id, contract_revision and spec_hash;
- approving_owner_id and approved_at;
- machine-readable scope (ENTIRE_CONTRACT or explicit REQUIREMENT_SET);
- rationale, authority_ref, authenticated_identity_ref and evidence_refs;
- Ed25519 signature envelope.

The signature and authority/identity references are security-strengthening candidate choices. §28.3 requires an immutable owner decision but does not explicitly mandate Ed25519. Schema validation only checks signature shape; it does NOT cryptographically verify the signature or resolve the authority registry.

## 4. Event and baseline binding candidates

Added `contract-transition-event-approval-candidate.schema.json`: approval events require both owner_decision_ref and owner_decision_sha256. The SHA-256 is over exact stored UTF-8 artifact bytes; the event's event_hash then commits to that digest. This is a candidate content-addressing rule, not yet normative.

Added `initial-bootstrap-baseline-manifest.schema.json`: requires a bootstrap_approval object binding exact contract_id, revision, spec_hash, decision reference/digest and APPROVED event reference/hash. This candidate is specific to the initial bootstrap, avoiding a blanket requirement on every future baseline manifest.

## 5. Independent semantic oracle

Added `.github/scripts/ncgs_approval_binding_oracle.py`. It checks:
- exact contract/revision/spec_hash equality between decision and event;
- event_type=approve and IN_REVIEW→APPROVED;
- HUMAN event actor and exact actor_id/approving_owner_id match;
- decision ID/reference match;
- SHA-256 of exact decision bytes matches event.owner_decision_sha256;
- approver membership in an externally supplied authorized-owner snapshot;
- decision timestamp does not follow approval event timestamp;
- for AI/MIXED-authored contracts, human attestation reference matches in decision and event;
- bootstrap manifest decision/event IDs and hashes match, contract entry is exactly APPROVED, and contract is not prematurely placed in active_normative_set.

This oracle does not verify Ed25519 signatures, resolve a trusted authority registry, validate evidence contents, verify the event hash chain, or establish append-only storage. Those remain independent acceptance obligations.

## 6. Tests

Added `.github/scripts/test_ncgs_approval_binding.py` with 23 positive and negative test methods for schema meta-validation, exact revision binding, decision type, scope completeness, signature shape, content digest, decision/event reference, actor binding, authorization snapshot, timestamp order, AI attestation binding, candidate event hash requirement, bootstrap manifest references, transition-head equality, premature activation and current-schema gaps.

No Documents files changed. Candidate artifacts are not normative.

## 7. Source snapshot provenance

Current event and baseline schemas are read from the exact Rev0.3.2 source snapshot locations recorded by the EAX source manifests: `docs/ncgs/candidate/contract-transition-event.schema.json` (blob e512cb71acb13de45d93275512c12441358e8c4d) and `docs/ncgs/source/schemas/baseline-manifest.schema.json` (blob f19c3ffe5fae4bd863fd6937404e2f10a9a5d675). The tests do not use an inferred or stale schema path.

## 9. Initial successful CI after source-path correction

On EAX head `59a458eeffe9f3be4c5bc563ae743effb4fa798a`:
- Push run `49173257519`, job `151268760280`: SUCCESS; 278 tests in 0.266s.
- PR run `49173262953`, job `151268778758`: SUCCESS; 288 tests in 0.280s.
- All 22 approval-binding test methods present at that head passed.
- A register-to-source reconciliation found the planned transition_head negative case T-069 was absent; it has since been added and requires a new exact-SHA run.
- Source-path errors E-038 are preserved; no tests removed.

## 10. Exact-head CI result

On EAX head `2390537f8efd556a067781d4f98206b7b9b138ef`:
- Push run `49173447680`, job `151269374369`: SUCCESS; 279 tests in 0.401s.
- PR run `49173454756`, job `151269397877`: SUCCESS; 289 tests in 0.273s.
- PR merge SHA `3a297c49981067cbbfde748222dba4380dcb7ede`; parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + branch head `2390537f8efd556a067781d4f98206b7b9b138ef`; Git Data API confirms.
- All 23 approval-binding tests passed in both.
- E-038 path-resolution failure remains preserved; source paths corrected to manifest-declared files.

