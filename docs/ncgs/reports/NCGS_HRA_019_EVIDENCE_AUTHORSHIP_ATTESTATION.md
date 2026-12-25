# HRA-019 — Evidence authorship and mandatory human-attestation false acceptance

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-019
Change request: NCGS-CHG-038
Normative source: Documents PR #4, Rev0.3.2, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d
Source schema: `contracts/NCGS/schemas/evidence-bundle.schema.json`, blob `f80c16400481b1e2ce878da0a720cb0d506785e9`
Status: SOURCE FALSE ACCEPTANCE REPRODUCED / EAX CANDIDATE AND REGISTER VERIFIED / NOT NORMATIVE

## 1. Normative rule

NCGS §24.8 requires every AI-generated or materially AI-assisted contract, patch, evidence bundle or review artifact to record its author type and AI provenance. It further requires a separate human review-attestation record for AI-authored or materially AI-assisted normative artifacts and evidence. The text does not limit this requirement to evidence whose result is PASS.

The evidence schema must therefore distinguish:
- the actor who executed or emitted the evidence (`actor_type`);
- the authorship class of the evidence (`author_type`);
- the required AI provenance;
- the separate human review-attestation reference.

## 2. Source-schema counterexamples

The source schema currently defines `actor_type` as HUMAN / AI / AUTOMATION. It has no `author_type` property. Its conditional rules:
- require `ai_provenance` when `actor_type == AI`;
- require `human_review_attestation_ref` only when `actor_type == AI AND result == PASS`.

Two false-acceptance counterexamples were executed against the exact source schema.

### CE-019-A — AI-authored FAIL evidence without attestation

Input: `actor_type=AI`, `result=FAIL`, valid `ai_provenance`, no `human_review_attestation_ref`.

Observed: the current source Draft 2020-12 schema accepts the evidence bundle.

Violation: §24.8 requires a separate human review attestation for AI-authored evidence without limiting that requirement to PASS results.

### CE-019-B — materially AI-assisted evidence encoded as HUMAN

Input: `actor_type=HUMAN`, materially AI-assisted authorship, no `author_type`, no `ai_provenance`, no `human_review_attestation_ref`.

Observed: the current source schema accepts the evidence bundle because it has no authorship-class field and no AI conditional is triggered.

Violation: §24.8 requires AI/MIXED authorship and provenance for materially AI-assisted evidence.

These are schema-level false acceptances. They establish that the current schema does not enforce the full normative rule; they do not prove that a deployed production gate has accepted such a record.

## 3. Root cause

The source schema conflates the executing actor with the authorship class and gates human attestation on a positive result. This creates a result-dependent omission and makes materially AI-assisted evidence indistinguishable from purely human-authored evidence.

## 4. EAX candidate correction

Added research-only candidate:
`docs/ncgs/candidate/evidence-bundle-ai-attestation-candidate.schema.json`

Candidate rule:
- require `author_type` for every evidence bundle: HUMAN, AI or MIXED;
- require `ai_provenance` and `human_review_attestation_ref` whenever `author_type` is AI or MIXED, regardless of result;
- if `actor_type` is AI, require `author_type` AI or MIXED plus provenance and attestation;
- preserve `actor_type` as the actor/executor field rather than overloading it with authorship semantics.

Added an independent semantic checker:
`.github/scripts/ncgs_evidence_authoring_oracle.py`

Added 16 tests:
`.github/scripts/test_ncgs_evidence_authoring.py`

The semantic checker does not call the JSON Schema validator. It independently checks the author_type / provenance / attestation implication. It does not verify signature cryptography, reviewer identity, authority, attestation content, or durable record storage.

## 5. Exact-head test evidence — E-077

Candidate code HEAD:
`827204079c75cad7be16110a0db3d1a05b2f79e0`

- Push run 49264011186 / job 151564936331: SUCCESS; 489 tests in 5.438s; exact branch HEAD checked out.
- NCGS PR run 49264023145 / job 151564974639: SUCCESS; 517 tests in 4.036s; merge checkout `f1f6f40cdcf9cfbd69d6f32859e63f30d95373c5`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + candidate HEAD.
- GigaChat Runner PR validation run 49264023168 / job 151564975068: SUCCESS; 517 tests in 5.135s; analyze skipped.
- All 16 new evidence-authorship tests passed in all three suites.
- The two source-schema false-acceptance tests passed by reproducing acceptance; the candidate-schema and semantic-oracle rejection/positive tests passed.

## 6. Oracle independence and limitations

ORACLE INDEPENDENCE: ESTABLISHED FOR THE BASIC AUTHORSHIP-POLICY IMPLICATION ONLY. The semantic checker is a separate procedural implementation from JSON Schema evaluation.

ORACLE INDEPENDENCE: NOT ESTABLISHED for:
- authenticity and cryptographic verification of human-review signatures;
- trusted reviewer identity and authority resolution;
- binding the referenced attestation bytes to the exact evidence artifact and reviewed diff;
- durable append-only storage and revocation recomputation.

The candidate requires a non-empty attestation reference but does not prove that the referenced attestation is authentic or actually reviews the evidence bytes. Those are separate obligations already governed by the wider NCGS evidence, identity and persistence model.

## 7. Disposition

- NCGS-F-019: HIGH / REQUIRED.
- Candidate correction: TESTED in EAX research only.
- Documents normative schema: NOT MODIFIED.
- NCGS source revision and spec_hash: unchanged.
- Owner policy/approval: NOT IMPLIED.
- AC-021: NOT SATISFIED; remains NOT EXECUTED end-to-end.
- MTR: T-268..T-271 added under NCGS-CHG-038; MTR remains DRAFT / NOT FROZEN.

The owner must review the candidate's explicit `author_type` field and its requirement on all evidence records before any normative schema migration. No production or Documents adoption is claimed.


## 8. Register synchronization exact-head CI — E-078

The HRA-019 report, finding, change ledger, requirements register and MTR rows T-268..T-271 were committed at EAX HEAD `88c97327cab526ed3950684feca4ab816622e287`. Exact-head push run 49264617428/job 151567007666 passed 489 tests in 6.280s. NCGS PR run 49264632168/job 151567056898 passed 517 tests in 7.440s on merge checkout `35ed3dda4e5ec68a9284779eace7e9f4b34efc1b`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat Runner PR validation 49264632089/job 151567056775 passed 517 tests in 5.485s; analyze skipped. All 16 new tests passed. MTR and HRA-019 synchronization is VERIFIED; candidate remains non-normative and AC-021 remains open.
