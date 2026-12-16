# HRA-030 — General review-record lifecycle candidate

Date: 2026-12-16
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-033 (Issue #159)
Test: NCGS-T-323
Status: EAX RESEARCH CANDIDATE / EXACT-HEAD CI VERIFIED / NOT NORMATIVE

## 1. Normative source and exact identity

Canonical source:
- Repository: `2nw8m4zf5y-jpg/Documents`
- Path: `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`
- Documents main commit: `32c829fca9c33a6fcc44867ee819f3586f3a6679`
- Source blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`
- Relevant clauses: §12.3; §24.3 (review assignment, scope and contract-specific SLA); §24.8 (AI/MIXED review-artifact provenance and separate human attestation).

The canonical Documents source was read back and remains byte-identical to the EAX candidate-02 mirror. No Documents file or schema was changed.

## 2. Confirmed source-model gap

The source schema package contains a human-review-attestation schema and a reviewer-authority registry candidate, but no general review-record schema. Those artifacts are not interchangeable:
- reviewer authority establishes eligibility/scope/validity of a reviewer;
- a human-review attestation binds a reviewer to exact artifacts/diff and a signed review decision;
- a general review record coordinates assignment, scope, findings, recommendations, owner-decision references, corrections, verification and closure.

§12.3 explicitly requires a review record to distinguish findings, recommendations, owner decisions and verified corrections. The current source schema set cannot represent that complete record lifecycle.

## 3. EAX-only candidate

Added:
- `docs/ncgs/candidate/review-record-candidate.schema.json` — blob `77c3cf35cee9520fce2d802c35e14f839d77113f`.
- `.github/scripts/ncgs_review_record_oracle.py` — final blob `b4d02c3eb767ab0247177c5e1b866847c5833971`.
- `.github/scripts/test_ncgs_review_record.py` — final blob `cafd548ec0c477374c80d287a2af418bd67862be`.

The candidate provides:
- exact contract_id / contract_revision / spec_hash binding;
- review scope, source requirement IDs, artifact refs and contract-specific SLA reference/due time/escalation target;
- reviewer assignments mapped to the source review-role categories;
- separate finding and recommendation records;
- owner-decision references rather than embedded owner decisions;
- correction artifacts, implementation SHA and verification references;
- closure-basis references and a bounded review-status transition model;
- immutable-snapshot revision linkage through record_ref, record_revision and previous_record_ref;
- record_author_id and author_type, with AI/MIXED provenance required by §24.8 and human-attestation references required before AI/MIXED review completion.

Nested objects reject undeclared properties. Cross-record validation checks duplicate IDs, finding/recommendation/correction links, scope containment, configurable required review roles, optional independent-review policy, owner-decision references before correction, and closure conditions.

## 4. Regression and exact-head CI

Thirty-four new review-record tests pass on final EAX HEAD:
`5e3e5edc298216b463cb10f48c1a19bbd85f806f`.

- Push run [49716233774](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49716233774), job 153148523424: SUCCESS; 768 tests; checkout equals exact HEAD.
- NCGS PR run [49716241353](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49716241353), job 153148548840: SUCCESS; 796 tests. Merge checkout `abf34f52a6f4feacb1cfbd51bc5a3edcf4770cd6`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD `5e3e5edc298216b463cb10f48c1a19bbd85f806f`. PR event base recorded by the workflow: `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat PR validation run [49716241355](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49716241355), job 153148548810: SUCCESS; 796 tests. Analyze job 153148551334: SKIPPED, not PASS.

The 34 new tests include schema validation, strict nested-object rejection, AI/MIXED provenance gates, scope and reference integrity, duplicate IDs, reviewer-role policy, complete lifecycle transitions, owner-decision separation, closure preconditions, revision lineage and malformed-type fail-closed behavior.

## 5. Explicit limits

T-323 is PARTIAL, not complete:
- reviewer_authority_ref, reviewer_attestation_refs and owner_decision_refs are opaque references in this candidate; their actual bytes, trust roots, signatures and authority are not resolved here;
- the candidate does not prove append-only persistence, durable storage, event-store recovery or concurrent writers (T-324);
- record_author_id is only the declared record author; it does not resolve initiator / decision-maker / record-author / persistence-writer / signer separation (T-325 / F-034);
- no live Documents metadata/event records or complete trusted evidence set is available for end-to-end execution;
- no independent auditor verification has been submitted;
- no NCGS acceptance criterion is closed.

No normative Documents source/schema, EAX main, product repository, lifecycle status or owner decision was changed. Issue #159 remains OPEN. MTR remains DRAFT / NOT FROZEN.
