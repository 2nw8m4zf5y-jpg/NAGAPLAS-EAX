# NCVES Rev0.3.3 — DEP-02/DEP-03 Engineering Remediation Report

**Mission:** NCVES-REV033-ENGINEERING-REMEDIATION-001  
**Implementation SHA tested:** `116970806a89b029f398b2fc3bba032c068bbc42`  
**CI:** Run #51, SUCCESS  
**Disposition:** ENGINEERING TESTS PASS / INDEPENDENT AUDITOR VERIFICATION PENDING

## AUD-DEP-01 — Edge-level metadata

The fixture materializer now writes metadata onto each dependency edge rather than relying on graph-level inherited context. Each edge contains:
- edge ID, source node and target node;
- relation type, dependency class and boolean strictness;
- owner, version, rationale, source locator and exit condition;
- test ID;
- exact owner decision record reference and blob SHA;
- source and target source identity plus blob SHA revision.

The adapter validates required fields, unique edge IDs, test/decision bindings, known endpoints, endpoint revision equality and typed strictness. Regression tests remove required fields and alter source revision bindings; the guard rejects them.

**Engineering evidence:** Run #51 regression suite 52/52 PASS; DEP evidence records edge_metadata_validation=PASS.

## AUD-DEP-02 — DEP-03 source-edge provenance

Each original direction is now explicitly mapped to an executable edge ID:
- A→B → `DEP-03-A-TO-B-STRICT`, `CONSTRAINS / HARD_PREREQUISITE`, strict=true.
- B→A → `DEP-03-B-TO-A-INFORMS-OPTIONAL`, `INFORMS / OPTIONAL_RELATIONSHIP`, strict=false.

The validator checks exact direction, count, uniqueness, mapping ID, relation, class and strictness. Ten negative mutations are covered: missing set, missing record, duplicate record, wrong source, wrong target, wrong relation, wrong strictness, unknown edge ID, swapped mappings and unexpected extra record.

**Engineering evidence:** `test_dep03_provenance_rejects_ten_independent_corruptions` PASS in Run #51; DEP-03 evidence records dep03_provenance_validation=PASS.

## AUD-DEP-03 — DEP-02 staged execution

The accepted stage model A0→B→A1 now has an executable transition guard.

- A0 requires pinned source identity, verified minimum interface, persisted evidence and no canonical mutation.
- B requires completed A0, exact A0 source revision and baseline output, and persisted identifiable B outputs.
- A1 requires completed B, exact B output ID/digest, reconciliation evidence and no canonical source mutation.

Nine cases execute:
- valid sequence: PASS;
- B before A0: BLOCKED;
- A1 before B: BLOCKED;
- missing A0 identity: BLOCKED;
- B consumes wrong A0 revision: FAIL;
- B output not persisted: BLOCKED;
- B output digest missing: BLOCKED;
- A1 consumes wrong B output: FAIL;
- A1 attempts canonical source mutation: FAIL.

**Engineering evidence:** `test_dep02_stage_guards_accept_valid_sequence_and_reject_invalid_transitions` PASS in Run #51; DEP-02 evidence records all nine outcomes.

## Evidence

- Commit: `116970806a89b029f398b2fc3bba032c068bbc42`.
- Adapter blob: `33cec53d7cd1767bb423ef389052ae1804cfeaca`.
- Fixture materializer blob: `0b0681e427749ed45aeb533e4fbddcdabd839c7c`.
- Regression test blob: `f7d28f3815d7d9570dfe589c94fb71f683cce26c`.
- CI Run #51: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50252393968
- Artifact ID 17206956743; ZIP SHA-256 `327b1857c06480efec06a4ed4143139c86d2a253e6d5e2fa8f73e796d3085700`.

## Explicit non-claims

These results are Engineering observations. They do not constitute independent Auditor verification, functional acceptance of all 250 cases, semantic acceptance of the locator claims, Phase/Gate closure or NCVES completion. The Auditor must independently retrieve the source revisions and reproduce the results on the exact tested SHA.
