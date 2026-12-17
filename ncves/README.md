# NCVES

**NAGAPLAS Unified Contract Verification & Engineering System**

- **Status:** Research bootstrap / not approved
- **System root:** `NAGAPLAS-EAX/ncves/`
- **Canonical source root:** `Documents/contracts/canonical/` (generic adapter boundary only during Phase A)
- **Working mandate:** [NCVES v2.2 Architecture Mandate](NCVES_Architecture_Mandate_v2.2.md)
- **Bootstrap architecture:** [NCVES Bootstrap Architecture v0.1](architecture/NCVES_BOOTSTRAP_ARCHITECTURE_v0.1.md)
- **Persistence recovery design:** [NCVES Durable Event Store Design v0.2](architecture/NCVES_DURABLE_EVENT_STORE_DESIGN_v0.2.md)
- **Current persistence architecture review:** [NCVES Bootstrap Remediation Architecture Review v0.2](architecture/NCVES_BOOTSTRAP_REMEDIATION_ARCHITECTURE_REVIEW_v0.2.md)
- **Storage trust boundary:** [NCVES Storage Trust Boundary Review v0.2](architecture/NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.2.md)
- **Persistence traceability:** [Persistence Remediation Traceability Addendum v0.1](architecture/NCVES_DELIVERABLE_TRACEABILITY_REMEDIATION_ADDENDUM_v0.1.md)
- **Final CI evidence:** [Persistence Recovery CI Evidence Addendum v0.1](architecture/NCVES_PERSISTENCE_RECOVERY_CI_EVIDENCE_ADDENDUM_v0.1.md)
- **Bootstrap requirements:** [NCVES internal requirements](architecture/NCVES_BOOTSTRAP_REQUIREMENTS_v0.1.json)
- **Test catalog:** [108 test specifications reconciled against discovered test methods; exact-SHA run #101 passed 108/108](tests/TEST_CATALOG_v0.1.json)
- **Architecture decisions:** [Proposed decisions](architecture/NCVES_ARCHITECTURE_DECISIONS_v0.1.md)
- **Deliverable traceability:** [NCVES-001–020 status](architecture/NCVES_DELIVERABLE_TRACEABILITY_v0.1.md)
- **Independent audit handoff:** [Current Audit Request v0.2](audit/NCVES_BOOTSTRAP_AUDIT_REQUEST_v0.2.md)
- **Persistence engineering report:** [NCVES Persistence Recovery Remediation Report v0.3](%D0%BE%D1%82%D1%87%D0%B5%D1%82%20%D0%B0%D1%83%D0%B4%D0%B8%D1%82%D0%BE%D1%80%D0%B0/NCVES_PERSISTENCE_RECOVERY_REMEDIATION_ENGINEERING_REPORT_v0.3.md)
- **Independent Auditor handoff:** [NCVES Persistence Recovery Auditor Handoff v0.2](%D0%BE%D1%82%D1%87%D0%B5%D1%82%20%D0%B0%D1%83%D0%B4%D0%B8%D1%82%D0%BE%D1%80%D0%B0/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDITOR_HANDOFF_v0.2.md)
- **Prior bootstrap remediation handoff:** [NCVES Bootstrap Remediation Handoff v0.1](%D0%BE%D1%82%D1%87%D0%B5%D1%82%20%D0%B0%D1%83%D0%B4%D0%B8%D1%82%D0%BE%D1%80%D0%B0/NCVES_BOOTSTRAP_REMEDIATION_HANDOFF_v0.1.md)
- **Historical audit report:** [Independent Audit Report v0.1](отчет%20аудитора/NCVES_BOOTSTRAP_INDEPENDENT_AUDIT_REPORT_v0.1.md), preserved unchanged

## Phase A boundary

This phase builds and verifies NCVES itself. The implementation and fixtures use synthetic NCVES-owned data only. No individual contract is selected, enumerated, fetched, or analyzed. Phase B remains disabled until the owner explicitly accepts the bootstrap and selects a contract scope.

## Current implementation

- JSON Schema Draft 2020-12 typed registry for source, requirement, dependency, finding, test, evidence, audit, and decision records.
- Deterministic cross-record ID and reference checks.
- Dependency cycle-policy validation.
- Pure finding-lifecycle guard requiring authenticated actor identity; GitHub Actions identity checks are read-only and fail closed. Auditor authority remains blocked until an owner-approved independent identity source exists.
- Typed resolution for nested history evidence, source supersession, requirement lineage, dependency, test, finding, audit, decision and evidence references.
- Actual-byte SHA-256 verification API and CLI; matching metadata digest strings alone never establish VERIFIED.
- Generic read-only GitHub source adapter requiring an exact commit SHA and returning the resolved blob SHA.
- Read-only EAX archive adapter verifies immutable record blob SHA, schema blob SHA, conversation ID, sequence and predecessor chain; it does not write or modify raw transcripts.
- Dependency-aware evidence freshness recomputation; stale or invalidated evidence cannot support authority promotion. Recomputed freshness can now be persisted as an immutable, source-revision-bound event.
- SQLite-backed append-only event store with per-stream SHA-256 hash chains, WAL and synchronous FULL commits, atomic event-plus-projection transactions, expected-version compare-and-swap, global event-ID idempotency, schema identity checks, database-level event UPDATE/DELETE triggers, read-only verification and projection recovery. Creation is explicit (`create_new` / `event-store-create`); opening, verification and recovery never initialize existing files. Local persistent filesystem required; multi-host storage is not supported.
- `NCVESRuntimeService` is the authoritative runtime entry point for registry validation, finding transitions and evidence-freshness persistence. The public `validate` CLI requires an existing `--event-store`; create it explicitly before runtime validation. Pure registry validation helpers remain offline/non-mutating utilities.
- Eleven proposed bootstrap requirements, a 108-test catalog reconciled against discovered test methods, synthetic positive fixtures, independent-oracle counterexamples, and a public-entry-point fail-closed test gate.
- Research-only GitHub Actions workflow with read-only permissions.

## Run locally

```sh
python3 -m pip install -r ncves/requirements-dev.txt
python3 -m ncves.engine.test_gate
python3 -m ncves.engine.cli event-store-create --db /persistent/path/ncves.sqlite3
python3 -m ncves.engine.cli validate ncves/fixtures/valid/registry.json --event-store /persistent/path/ncves.sqlite3
python3 -m ncves.engine.cli event-store-verify --db /persistent/path/ncves.sqlite3
```

## Evidence discipline

A schema-valid fixture is not a live source record. A test pass is not independent audit or owner approval. CI must be checked against its exact head SHA. Git commit SHA, Git blob SHA, workflow run ID, and artifact SHA-256 are distinct identities.

No production enforcement, rulesets, repository settings, canonical contract changes, merges, or releases are authorized by this bootstrap.
