# HRA-022 — Immutable evidence correction-link completeness

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-022
Change request: NCGS-CHG-041
Normative source: Documents PR #4, Rev0.3.2, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d
Source schema: `contracts/NCGS/schemas/evidence-bundle.schema.json`, blob `f80c16400481b1e2ce878da0a720cb0d506785e9`
Status: SOURCE SCHEMA CANNOT EXPRESS CORRECTION LINK / EAX CANDIDATE AND ORACLE TESTED / NOT NORMATIVE

## 1. Normative requirement

NCGS §24.5 states that evidence bundles are immutable and that corrections create a new evidence ID linked to the replaced record. The evidence item itself is required to conform to `evidence-bundle.schema.json`, whose root schema is closed to undeclared properties.

## 2. Source-schema gap

The source evidence-bundle schema has no field for:
- record kind (original versus correction);
- the evidence ID of the record being corrected.

Because undeclared properties are rejected, an evidence-bundle record cannot carry the correction link required by §24.5. A corrected record can be submitted as an ordinary new evidence item without a machine-verifiable link to its predecessor.

This is a schema expressiveness gap. It does not prove that a deployed registry has already lost a correction link; no production evidence registry was found.

## 3. EAX candidate correction

Added research-only candidate:
`docs/ncgs/candidate/evidence-bundle-correction-link-candidate.schema.json`

It extends the already-tested HRA-019 candidate so that AI authorship/attestation requirements remain intact. It adds:
- required `record_kind`: ORIGINAL or CORRECTION;
- `replaces_evidence_id`;
- a conditional rule requiring `replaces_evidence_id` for CORRECTION and prohibiting it for ORIGINAL.

Added a separate semantic oracle:
`.github/scripts/ncgs_evidence_correction_link_oracle.py`

The oracle checks:
- unique evidence IDs;
- valid record kind;
- required correction target;
- target existence;
- no self-replacement;
- no cycles in the correction graph.

It accepts acyclic correction chains. It does not verify signature authenticity, artifact bytes, durable immutability or owner policy.

## 4. Exact-head test evidence — E-086

Candidate code HEAD:
`6aa92627294056cb970feca07eeb86b878b780ec`

- Push run 49268092890 / job 151578968640: SUCCESS; 527 tests in 6.196s; exact branch HEAD checked out.
- NCGS PR run 49268105437 / job 151579011320: SUCCESS; 555 tests in 4.917s; merge checkout `a52337b85f0435454e98efa7c6d212ecbac00677`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + candidate HEAD.
- GigaChat Runner PR validation run 49268105433 / job 151579011708: SUCCESS; 555 tests in 3.267s; analyze skipped.
- All 12 new correction-link tests passed in all three suites.

## 5. Oracle independence and limitations

ORACLE INDEPENDENCE: ESTABLISHED FOR CORRECTION-LINK GRAPH STRUCTURE ONLY. The procedural oracle is separate from JSON Schema validation.

NOT ESTABLISHED for:
- cryptographic authenticity of source and replacement records;
- proof that artifact bytes are retained unchanged;
- cross-repository or distributed registry uniqueness;
- transactional atomicity of writing a correction and its predecessor link;
- long-term append-only storage and rollback resistance.

The candidate does not change or delete the original record. It records only the reference relationship.

## 6. Disposition

- NCGS-F-022: MEDIUM / REQUIRED.
- Candidate correction: TESTED in EAX research only.
- Documents normative schema: NOT MODIFIED.
- NCGS source revision and spec_hash: unchanged.
- MTR: T-281..T-284 added under NCGS-CHG-041; MTR remains DRAFT / NOT FROZEN.
- No separate acceptance criterion is declared closed by this work.

The candidate's `record_kind` field is a proposed representation of the distinction between original and corrected evidence. It requires owner review before normative adoption.


## 7. Register synchronization — E-087

HRA-022 and its MTR/evidence/finding/ledger synchronization at EAX HEAD `efd6674add7b838fddd059626b5b9d5c79b8bb3b` passed push run 49268703696/job 151581058707 (527 tests in 7.594s), NCGS PR run 49268720006/job 151581117451 (555 tests in 5.246s), and GigaChat Runner validation 49268719921/job 151581117566 (555 tests in 3.816s). Exact push and PR identities were confirmed. E-087 verifies the HRA-022 registry synchronization.
