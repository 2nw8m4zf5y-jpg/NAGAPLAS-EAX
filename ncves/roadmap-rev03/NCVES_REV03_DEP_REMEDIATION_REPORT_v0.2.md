# NCVES Rev0.3.3 — DEP-02 / DEP-03 Engineering Remediation Report v0.2

Mission: NCVES-REV033-POST-AUDIT-REMEDIATION-001
Classification: NON-NORMATIVE ENGINEERING REMEDIATION RECORD
Status: IMPLEMENTED IN TESTED SUT / INDEPENDENT AUDITOR VERIFICATION PENDING

## AUD-DEP-01 — Dependency edge metadata

The edge validator now rejects:
- missing edge-level fields;
- non-object edges and malformed node bindings;
- empty or non-string required metadata;
- unknown NCGS relation types and dependency classes;
- non-boolean strictness;
- unknown endpoints;
- endpoint revisions that do not exactly match the pinned node source identity/blob;
- wrong test ID;
- wrong owner identity;
- wrong decision-record reference or blob SHA;
- duplicate edge IDs and malformed Git blob identities.

DEP-02 requires both stage edges to be CONSTRAINS / HARD_PREREQUISITE / strict=true.
DEP-03 requires A->B to be CONSTRAINS / HARD_PREREQUISITE / strict=true and B->A to be INFORMS / OPTIONAL_RELATIONSHIP / strict=false.

## AUD-DEP-02 — DEP-03 source-edge provenance

Each provenance record now explicitly binds:
- original source and target direction;
- original relation type;
- original dependency class;
- original strictness;
- mapped relation semantics;
- mapped executable edge ID;
- exact owner decision ID;
- exact owner decision record blob SHA.

The validator verifies exact record shape, both directions, unique executable edge IDs, correct edge direction, relation/class/strictness consistency, and owner-decision binding. Fourteen deliberate corruption variants are rejected, including missing/duplicate/reversed directions, wrong relation/class/strictness, unknown or swapped edge mapping, wrong decision reference/blob and extra records.

## AUD-DEP-03 — DEP-02 stage execution

The staged sequence is executed as A0 -> B -> A1 with actual temporary-file writes, read-back and SHA-256 checks.

Nineteen scenarios are present:
- 1 valid complete sequence;
- 6 blocked prerequisite/evidence scenarios;
- 12 fail-closed tampering, ordering, digest or canonical-source mutation scenarios.

The valid path confirms persisted read-back at A0, B and A1. Negative scenarios are not treated as successful execution.

## Verification

Run #64:
- Exact implementation SHA: 912e090eecbb541343820d626b380c62d18a1c3c.
- Regression tests: 57/57 PASS.
- Registry integration: 80/80 PASS.
- Structural preflight: 250/250 PASS.
- DEP-02 edge metadata: PASS.
- DEP-03 edge metadata: PASS.
- DEP-03 provenance: PASS.
- DEP-02 stage scenarios: 19/19 evaluated against expected safe-state outcomes.

No independent Auditor verdict is claimed. Engineering implementation status does not equal independent closure.

## Preserved authority boundaries

These DEP decisions and tests are synthetic fixtures only. They do not create production dependency assertions, amend NCGS, authorize Normative Mode, open General Phase B, or permit PR merge/release.
