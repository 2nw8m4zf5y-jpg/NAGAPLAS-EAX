# NCVES

**NAGAPLAS Unified Contract Verification & Engineering System**

- **Status:** Research bootstrap / not approved
- **System root:** `NAGAPLAS-EAX/ncves/`
- **Canonical source root:** `Documents/contracts/canonical/` (generic adapter boundary only during Phase A)
- **Working mandate:** [NCVES v2.2 Architecture Mandate](NCVES_Architecture_Mandate_v2.2.md)
- **Bootstrap architecture:** [NCVES Bootstrap Architecture v0.1](architecture/NCVES_BOOTSTRAP_ARCHITECTURE_v0.1.md)
- **Bootstrap requirements:** [NCVES internal requirements](architecture/NCVES_BOOTSTRAP_REQUIREMENTS_v0.1.json)
- **Test catalog:** [29 stable test specifications](tests/TEST_CATALOG_v0.1.json)
- **Architecture decisions:** [Proposed decisions](architecture/NCVES_ARCHITECTURE_DECISIONS_v0.1.md)
- **Deliverable traceability:** [NCVES-001–020 status](architecture/NCVES_DELIVERABLE_TRACEABILITY_v0.1.md)
- **Independent audit handoff:** [Audit request](audit/NCVES_BOOTSTRAP_AUDIT_REQUEST_v0.1.md)

## Phase A boundary

This phase builds and verifies NCVES itself. The implementation and fixtures use synthetic NCVES-owned data only. No individual contract is selected, enumerated, fetched, or analyzed. Phase B remains disabled until the owner explicitly accepts the bootstrap and selects a contract scope.

## Current implementation

- JSON Schema Draft 2020-12 typed registry for source, requirement, dependency, finding, test, evidence, audit, and decision records.
- Deterministic cross-record ID and reference checks.
- Dependency cycle-policy validation.
- Pure finding-lifecycle and actor/evidence guard.
- Ten proposed bootstrap requirements, a 29-entry stable test catalog, synthetic positive fixture, adversarial unit tests, and an empty/skipped-suite fail-closed gate.
- Research-only GitHub Actions workflow with read-only permissions.

## Run locally

```sh
python3 -m pip install -r ncves/requirements-dev.txt
python3 -m ncves.engine.test_gate
python3 -m ncves.engine.cli validate ncves/fixtures/valid/registry.json
```

## Evidence discipline

A schema-valid fixture is not a live source record. A test pass is not independent audit or owner approval. CI must be checked against its exact head SHA. Git commit SHA, Git blob SHA, workflow run ID, and artifact SHA-256 are distinct identities.

No production enforcement, rulesets, repository settings, canonical contract changes, merges, or releases are authorized by this bootstrap.
