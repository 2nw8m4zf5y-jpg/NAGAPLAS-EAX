# HRA-038 — T-323 review-record / signed-attestation cross-binding

Date: 2026-12-16  
Mission: NAGAPLAS-NCGS-AUDIT-001  
Finding: NCGS-F-033 (Issue #159), related NCGS-F-028 (Issue #155)  
Tests: NCGS-T-323 and reuse of NCGS-T-322  
Status: EAX RESEARCH CANDIDATE / EXACT-HEAD CI VERIFIED / PARTIAL / NOT NORMATIVE

## 1. Canonical source and authority

- Documents repository: \`2nw8m4zf5y-jpg/Documents\`
- Current Documents main commit: \`93216726ff4cf8d92319855753083f0133cda188\`
- Canonical source: \`contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md\`
- Canonical source blob: \`2eab2b84e087d60aba96e736aa000d7ae119d95d\`
- Relevant clauses: §12.3 and §24.8.
- The canonical Markdown blob is unchanged. Documents main still has no canonical NCGS metadata sidecar, lifecycle event chain, or schema package. The current approval/activation state remains BLOCKED / NOT VERIFIED under §§0 and 27.
- No Documents file, canonical source, schema, lifecycle record, approval, or activation state was changed.

## 2. Confirmed integration gap

HRA-030 introduced the general review-record candidate and required \`reviewer_attestation_refs\` before AI/MIXED review completion, but treated those references as opaque strings. HRA-029/T-322 supplied a candidate Ed25519 verifier for human-review attestations, but T-323 did not resolve and bind the references to that verifier.

The missing cross-binding allowed a non-empty reference list to satisfy the review-record candidate's presence check without proving that the referenced bytes were a valid signed attestation for the exact review record, contract revision, specification hash, reviewer assignment, and reviewed artifacts.

## 3. EAX-only implementation

Added:
- \`.github/scripts/ncgs_review_record_attestation_binding.py\` — blob \`93a572cc8ee399e364b844e876abad3d8a8ff9b5\`.
- \`.github/scripts/test_ncgs_review_record_attestation_binding.py\` — blob \`90c4b341ff0cbd3213e3e5eb9164ba1d61737a2a\`.

The binding candidate:
1. Validates the general review record against the existing strict candidate schema.
2. Resolves every \`reviewer_attestation_ref\` through an injected byte resolver; unresolved, non-byte, duplicate-key, or malformed records fail closed.
3. Requires the attestation reviewer to be assigned in the review record and prevents duplicate attestation IDs or multiple attestations by the same reviewer in one reference set.
4. Binds \`contract_id\`, \`contract_revision\`, and \`spec_hash\` to the review record.
5. Requires the configured review scope and \`decision=ATTESTED\`.
6. Requires the signed \`reviewed_artifact_refs\` set to equal the review record's declared scope artifacts plus its immutable \`record_ref\`.
7. Computes the expected \`reviewed_diff_sha256\` as SHA-256(RFC 8785 JCS) of the review-record snapshot with only \`reviewer_attestation_refs\` omitted. This omission breaks the circular dependency between the review record pointing to its attestation and the attestation signing the record; all other record fields remain bound.
8. Invokes the existing T-322 Ed25519 verifier with the exact contract identity, candidate reviewer-key registry bytes, externally supplied registry digest, required scope, author identities, and attestation review timestamp.
9. Requires at least one verified human attestation before AI/MIXED-authored review completion or later lifecycle states.

The resolver and trusted registry digest remain injected interfaces. This implementation performs no network lookup and does not establish the origin or custody of the trusted digest.

## 4. Regression tests and correction history

Twenty-two new tests cover:
- valid signed attestation bound to the exact review-record snapshot;
- deterministic snapshot digest and exclusion of only the reference list;
- unresolved reference, invalid resolver result, and resolver exception;
- unassigned reviewer;
- contract ID, revision, and spec-hash mismatch;
- reviewed-diff digest mismatch;
- reviewed-artifact set mismatch;
- review-scope mismatch and rejected attestation;
- invalid signature and missing registry pin;
- mandatory AI/MIXED completion attestation;
- no attestation requirement for an uncompleted human-authored draft;
- self-review rejection;
- duplicate attestation ID, duplicate reviewer, duplicate JSON properties, and unauthorized signing key.

Initial exact-head CI on implementation HEAD \`1f1d839d45e72f67e828459debf3a86a2dd849af\` exposed one test-fixture defect: the self-review test changed the record author but retained the old signed snapshot digest. The fixture was corrected to recompute the digest and re-sign the test attestation. No production assertion or acceptance condition was weakened. Failed runs are preserved:
- Push run [49797699516](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49797699516): FAILURE, one fixture assertion.
- NCGS PR run [49797710725](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49797710725): FAILURE, same fixture assertion.
- GigaChat validation [49797710766](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49797710766): FAILURE, same fixture assertion.

## 5. Final exact-head CI

Implementation/test HEAD: \`1d03df5d6b707bb68ad90423b0d7f9a837f99754\`.

- Push [49797871164](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49797871164), job \`153421989897\`: SUCCESS; 869 tests; checked-out SHA exactly equals implementation HEAD.
- NCGS PR [49797880385](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49797880385), job \`153422020368\`: SUCCESS; 897 tests; \`PR_HEAD_SHA\` exactly equals implementation HEAD. Merge checkout \`485d3fc897ba380cc9046227e692509db914d433\`, parents EAX main \`65627f204275f984e2b133f7a7e912062b7a4a4c\` + tested branch HEAD \`1d03df5d6b707bb68ad90423b0d7f9a837f99754\`; PR event base \`5a913d3b42721c7be047d9f1177a9f023a0c4c2c\`.
- GigaChat validation [49797880423](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49797880423), job \`153422020821\`: SUCCESS; 897 tests; 2 tests skipped because the workflow has no read-only GitHub token for those live cross-repository checks; analyze job \`153422023725\` SKIPPED.

## 6. Remaining limitations and status

T-323 remains PARTIAL; F-033 remains OPEN. T-322 remains PARTIAL; F-028 remains OPEN.

Not established:
- trusted reviewer-registry digest origin/custody or a real Owner-controlled trust root;
- a real trusted reviewer registry, authenticated identity source, key enrollment/rotation/revocation history, or production resolver;
- real attestation records or canonical Documents metadata/event records;
- durable append-only review-record persistence, event-store recovery, or concurrent-writer behavior;
- independent Auditor verification, NCGS acceptance closure, Owner approval, or activation.

The attestation and registry fixtures are synthetic test data. The candidate verifies supplied bytes under supplied trust inputs; it does not prove that those inputs are authentic or production-authorized. The canonical Documents source and EAX main remain unchanged. PR #96 remains OPEN / DRAFT / UNMERGED.

## 7. Next boundary

Continue only with EAX research candidates and tests. Cross-repository Documents resolution and the trusted lifecycle/registry authority remain blocked until the Owner-controlled access and authority records exist. Do not infer a canonical roadmap: no roadmap artifact was found in the current Documents main or Bimob main trees, so roadmap alignment remains BLOCKED / NOT VERIFIED.
