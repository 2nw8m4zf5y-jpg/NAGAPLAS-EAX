# NCVES

**NAGAPLAS Unified Contract Verification & Engineering System**

- **Status:** Research bootstrap / not approved
- **System root:** `NAGAPLAS-EAX/ncves/`
- **Canonical source root:** `Documents/contracts/canonical/` (read-only NCGS Rev0.3.2 research pilot)
- **Working mandate:** [NCVES v2.2 Architecture Mandate](NCVES_Architecture_Mandate_v2.2.md)
- **Bootstrap architecture:** [NCVES Bootstrap Architecture v0.1](architecture/NCVES_BOOTSTRAP_ARCHITECTURE_v0.1.md)
- **Bootstrap requirements:** [NCVES internal requirements](architecture/NCVES_BOOTSTRAP_REQUIREMENTS_v0.1.json)
- **Test catalog:** [31 stable test specifications](tests/TEST_CATALOG_v0.1.json)
- **Architecture decisions:** [Proposed decisions](architecture/NCVES_ARCHITECTURE_DECISIONS_v0.1.md)
- **Deliverable traceability:** [NCVES-001–020 status](architecture/NCVES_DELIVERABLE_TRACEABILITY_v0.1.md)
- **Independent audit handoff:** [Audit request](audit/NCVES_BOOTSTRAP_AUDIT_REQUEST_v0.1.md)

## Research and authority boundary

- General Phase B remains CLOSED.
- ODR-NCVES-004 authorizes one bounded, non-normative research pilot for **NCGS Rev0.3.2 only**, pinned to Documents commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3` and blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- No other individual contract is selected. The NCGS source remains read-only; NCVES research does not approve or activate NCGS.
- The pinned NCGS lifecycle state remains UNKNOWN / NOT VERIFIED because its required metadata sidecar and append-only lifecycle-event records are not present in the pinned source tree.
- Research outputs for this pilot are restricted to `ncves/research-mode/ncgs-rev0.3.2/`; see [the research artifact index](research-mode/ncgs-rev0.3.2/NCGS_REV0.3.2_RESEARCH_ARTIFACT_INDEX_v0.1.json). Evidence paths marked `PLANNED_NOT_MATERIALIZED` are not evidence. The roadmap and test-register artifacts remain non-normative engineering records and do not replace the NCGS source.
- Normative Mode remains OFF. No production enforcement, merge, release or owner acceptance is implied.

## Current implementation

- JSON Schema Draft 2020-12 bootstrap registry for source, requirement, dependency, finding, test, evidence, audit, and decision records.
- NCGS-aligned conformance engine for exact spec/meta/event hashes, append-only lifecycle transitions, separate typed relationships and dependency classes, contract index and baseline projections, evidence revocation, delegation verification, and AI/human review controls. These are derived research implementations, not approval or activation of NCGS.
- Deterministic cross-record ID and reference checks.
- Dependency cycle-policy validation.
- Pure finding-lifecycle and actor/evidence guard.
- Ten proposed bootstrap requirements, a 31-entry stable test catalog, synthetic positive fixture, adversarial unit tests, and an empty/skipped-suite fail-closed gate.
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


### NCGS package validation

Run `python -m ncves.engine.ncgs_cli package.json --spec C-1@1.0=contracts/C-1.md --artifact evidence/E-1=path/to/evidence.bin`. The CLI is fail-closed: it does not invent an authority verifier, signature trust root, or authenticated human identity. Packages requiring those checks return BLOCKED until a trusted verifier is supplied by the host integration.


## Rev0.3 successor test specification

- Source snapshot manifest v0.2 pins the supplemental Phase/Gate acceptance specification; that specification remains DRAFT / NOT APPROVED.
- Frozen register v0.3.2 remains unchanged. Successor register v0.3.4 is a DRAFT candidate only.
- Candidate readiness matrix v0.8 moves specified-but-unverified phase/Gate and governance cases to auditor review; this does not execute them or create PASS.
- Auditor packet v0.4 distinguishes source-identity preflight from functional execution and independent semantic verification.
