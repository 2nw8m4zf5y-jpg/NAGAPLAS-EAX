# NCVES Level 8 — Initial Verified Foundation Baseline

- Mission: `NCVES-L8-AUTONOMOUS-CONTRACT-RESEARCH-001`
- Baseline revision: `L8_BASELINE_v0.1`
- Classification: NON-NORMATIVE ENGINEERING BASELINE
- Status: `L8_DEVELOPMENT_IN_PROGRESS_DEPENDENCIES_BLOCKED`
- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Baseline branch: `engineering/ncves-level8-autonomous-contract-research-001`
- Baseline source commit: `e3bcb669516a0c0baffee960bd1f73497ffce58f`
- Baseline commit tree: `eb7f483eec25f21638024d2c23a0924beedfd318`
- Investigation timestamp: 2026-12-20 (UTC)
- Scope: current NAGAPLAS-EAX repository state only; no canonical Documents contract was modified.

## 1. Executive result

The live repository contains an implemented NCVES bootstrap and substantial Level-2/Level-3 test and trust work, plus existing typed registry, dependency-graph, and finding-lifecycle components. It does **not** contain a Level-8 implementation directory or a general autonomous contract ingestion/research/completion engine.

The repository README identifies NCVES as `Research bootstrap / not approved`, keeps Normative Mode OFF, and states that general Phase B is closed. The NCGS Rev0.3.2 pilot is separately bounded and read-only. This Level-8 mission is therefore treated as additive NCVES system development on a dedicated feature branch, not authorization to activate Normative Mode, process an unselected contract, alter canonical contract content, change repository governance, merge, or release.

## 2. Exact repository baseline

| Item | Observed value |
|---|---|
| Repository | `2nw8m4zf5y-jpg/NAGAPLAS-EAX` |
| Default branch | `main` |
| Working branch used as baseline source | `engineering/ncves-audit015-f022-f023-level4-20261220` |
| Exact source HEAD | `e3bcb669516a0c0baffee960bd1f73497ffce58f` |
| Source commit message | `NCVES: correct Level-3 verifier source pin category and count` |
| Source commit tree | `eb7f483eec25f21638024d2c23a0924beedfd318` |
| New isolated Level-8 branch | `engineering/ncves-level8-autonomous-contract-research-001` |
| Repository inventory | 622 blob paths in the recursive tree response; not truncated |
| Existing NCVES engine modules | 14 files under `ncves/engine/` |
| Existing NCVES Level-8 paths | None found in the complete recursive tree inventory |
| Current source-HEAD CI | Run #325, ID `50592984764`, exact HEAD `e3bcb669516a0c0baffee960bd1f73497ffce58f`, conclusion `success` |
| CI workflow | `NCVES Rev0.3 Automated Source Preflight` |
| CI job | `Structural, identity and regression preflight`, conclusion `success` |
| Existing Level-4 PR | PR #210 observed OPEN / DRAFT / NOT MERGED; it is not this Level-8 branch |

CI #325 executed syntax validation, preflight regression tests, registry integration tests, F-022 adversarial verifier API tests, fixture materialization, 250 frozen-record preflight cases, Level-2 replay, Level-3 boundary checks, and report/review-packet upload steps. The run is engineering CI evidence for its configured job only. It is not a Level-8 test, not an independent Auditor verdict, and not owner acceptance.

## 3. Numbering and architecture boundary

The current bootstrap architecture document describes ten numbered *verification layers*: (1) structural, (2) requirement, (3) logical, (4) dependency, (5) lifecycle, (6) authority, (7) evidence, (8) cross-source, (9) regression, and (10) self-conformance.

The repository also has a separately named **NCVES Level 4 progress programme**, with its own 17 exit criteria and trust/governance work. These are not demonstrably the same numbering system. This baseline therefore uses the ten-layer mapping only to describe existing component capabilities and does not silently equate the separate Level-4 programme with architecture layer 4. A future authoritative level-to-layer crosswalk must preserve this distinction.

## 4. Foundation assessment: architecture layers 1–7

The statuses below are primary classifications for the currently documented verification-layer model. They do not declare the separate Level-4 programme complete.

| Layer | Capability | Primary status | Verified facts and limits |
|---|---|---|---|
| 1 | Structural | `EXISTING_AND_VERIFIED` | Draft 2020-12 registry schema, closed typed record shapes, deterministic structural/cross-reference validation and fail-closed test gate exist. Current-HEAD CI #325 passed its configured syntax, preflight and registry integration steps. This verifies the configured structural slice, not all future schemas or production use. |
| 2 | Requirement | `PARTIALLY_IMPLEMENTED` | Typed requirement records, source locations, revision/blob binding and a pilot-specific NCGS requirement-analysis implementation exist. No general multi-format document ingestion and normative requirement extraction engine was found. |
| 3 | Logical | `PARTIALLY_IMPLEMENTED` | NCGS conformance and requirement-analysis code plus Level-3 boundary/oracle checks exist. A general natural-language contradiction, ambiguity, satisfiability and semantic-consistency engine is not established by the current architecture description or inspected engine inventory. |
| 4 | Dependency | `PARTIALLY_IMPLEMENTED` | Deterministic strongly-connected-component analysis, cycle-edge classification, typed registry references and a bounded edge-metadata validator exist. A general provenance-rich, typed, version-aware dependency graph covering the full Level-8 relationship model is not established. |
| 5 | Lifecycle | `PARTIALLY_IMPLEMENTED` | Finding-specific append-only JSONL event writing, hash chaining, evidence byte read-back, fsync and replay checks exist. The inspected module does not establish a general multi-entity transactional event store, concurrency-safe compare-and-append, leases/fencing, or repository-backed crash recovery. |
| 6 | Authority | `PARTIALLY_IMPLEMENTED` | Software role guards, owner-event checks and GitHub Actions OIDC host-context verification code exist. Production Auditor key custody, externally pinned production trust root, independently controlled registry/checkpoint and owner acceptance remain unprovisioned or unverified. |
| 7 | Evidence | `PARTIALLY_IMPLEMENTED` | Typed source/commit/blob bindings, artifact SHA-256 checks, CI evidence and per-case artifact records exist. A general automatic change-impact invalidation engine and independently controlled production evidence registry/WORM custody are not established. |

### Classification notes

- `EXISTING_AND_VERIFIED` is limited to the precise tested structural slice and exact CI run above.
- `PARTIALLY_IMPLEMENTED` means code or schemas exist, but the full capability requested by Level 8 is not established.
- No layer is classified complete merely because a file, schema, test, workflow, or historical report exists.
- Independent verification and owner acceptance remain separate axes.

## 5. Separate Level-4 programme reconciliation

The current branch contains `ncves/roadmap-rev03/NCVES_REV03_LEVEL4_PROGRESS_LEDGER_v0.4.json` (blob `c72cac64293bf686759d046872477a9354eca279`). It records:

- `IN_PROGRESS_NOT_ACCEPTED`;
- exact-SHA Run #317 PASS on candidate SHA `2be636b87f8a2c37831b79cf49a2c0683376971f`, not the current source HEAD in this baseline;
- F-023 only partially addressed;
- independent Auditor retest pending;
- production trust and owner acceptance pending;
- `owner_acceptance = NOT_GRANTED`;
- `ncves_acceptance = NOT_ACCEPTED`.

The current-branch Level-4 trust-provisioning specification (blob `40018f01ab749744e53bdea1beb1beac180486bc`) explicitly says production trust is not provisioned and requires an independently controlled Auditor principal/key, separate evidence registry, external trust-root digest, and independent verification of ACL/key custody.

The Level-4 ledger is historical state evidence, not proof of the current HEAD's full Level-4 acceptance. CI #325 on the current HEAD does not close the missing production trust or independent Auditor gates. The 250-case historical classifications remain unchanged: 85 `SUT_EXECUTED`, 17 `CONTROL_OBSERVED`, 148 `SOURCE_CAPTURE_ONLY`. The historical independent-oracle target discrepancy (84 target versus 85 SUT-classified records) must remain explicitly unresolved until the authoritative case mapping is revalidated; no category is silently changed.

## 6. Existing implementation inventory

| Component | Current path | Observed implementation boundary |
|---|---|---|
| Typed registry schema | `ncves/schemas/registry.schema.json` | One Draft 2020-12 schema with eight record families; current fixture is synthetic. |
| Registry validator | `ncves/engine/registry.py` | Schema validation, duplicate-ID checks, typed references, source revision/blob binding, authority-event checks and cycle policy. |
| Dependency graph | `ncves/engine/dependency_graph.py` | Deterministic SCC detection and one bounded metadata validator. |
| Finding lifecycle | `ncves/engine/lifecycle.py` | Finding-specific JSONL append/replay, hash chain and evidence byte read-back. |
| NCGS conformance | `ncves/engine/ncgs_conformance.py` | Pilot-specific conformance checks; missing external trust verifiers fail closed. |
| NCGS requirement analysis | `ncves/engine/ncgs_requirement_analysis.py` | NCGS Rev0.3.2 pilot-oriented requirement-analysis code; not a general parser for all supported formats. |
| Test gate | `ncves/engine/test_gate.py` | Non-empty suite, no skips/expected failures/unexpected successes. |
| Existing test coverage | `ncves/tests/`, `ncves/roadmap-rev03/test_*.py` | Registry, conformance, trust, replay, Level-2/3 and adapter-focused tests. |
| Evidence/trust specification | `ncves/roadmap-rev03/NCVES_REV03_LEVEL4_AUDITOR_TRUST_PROVISIONING_v0.1.md` | Production trust provisioning explicitly outstanding. |

## 7. Level-8 capability inventory at baseline

| Requested capability | Primary status | Baseline reason |
|---|---|---|
| General multi-format source ingestion with immutable raw-byte custody | `MISSING` | No Level-8 ingestion subsystem or Level-8 source-document records found. |
| General normative extraction and atomic requirement decomposition | `PARTIALLY_IMPLEMENTED` | Pilot-specific analysis and typed requirement schema exist; no general parser/extractor with completeness metrics. |
| Stable, versioned requirement registry for large contracts | `PARTIALLY_IMPLEMENTED` | Typed registry and stable IDs exist; no demonstrated large-document registry service, migration or concurrency model. |
| Typed provenance-rich dependency graph | `PARTIALLY_IMPLEMENTED` | Graph primitives exist; Level-8 relationship coverage/provenance semantics are not complete. |
| General contradiction and ambiguity engine | `MISSING` | No general implementation identified. |
| Parallel research orchestration | `MISSING` | No bounded worker queue, leases, fencing, retries, dead-letter handling or deterministic aggregation subsystem identified. |
| Finite work-package engine | `MISSING` | No Level-8 work-package registry/engine identified. |
| Generic requirement lifecycle | `PARTIALLY_IMPLEMENTED` | Finding-specific lifecycle exists; no unified requirement lifecycle implementation. |
| Change-impact and stale-result invalidation | `MISSING` | No automatic source/dependency/test/evidence invalidation engine identified. |
| Evidence/trust integration | `PARTIALLY_IMPLEMENTED` | Hash/provenance and trust code exist; production trust infrastructure is blocked. |
| Independent Auditor integration | `PARTIALLY_IMPLEMENTED` | Separate Auditor boundary is specified; production trust provisioning and independent retest are pending. |
| Persistent Level-8 state and cross-chat recovery | `MISSING` | No Level-8 persistent records or recovery protocol artifacts exist in the baseline tree. |
| Capacity and semantic-quality benchmark system | `MISSING` | No Level-8 controlled 120/500/1,000/5,000 requirement benchmark suite identified. |

## 8. Blocking dependencies and safe continuation

1. **Production trust:** external Auditor trust root, key custody, separate evidence registry and independently pinned monotonic checkpoint are not provisioned. Production trust promotion and Level-8 independent-verification integration remain BLOCKED.
2. **Level-4 acceptance:** Level-4 programme remains not accepted; exact current-HEAD reconciliation and independent Auditor retest are pending.
3. **Numbering crosswalk:** the repository's ten verification layers and separately named Level-4 programme must not be conflated. Level-8 work must identify which model it extends.
4. **Normative boundary:** NCVES remains research/bootstrap and not approved; Normative Mode remains OFF. No individual contract may be selected or substantively processed without the owner-controlled selection gate.
5. **Architecture decision compatibility:** existing AD-NCVES-001 proposes one versioned registry schema for the eight record families; AD-NCVES-003 defers durable general event-store architecture; AD-NCVES-004 requires synthetic-only Phase-A fixtures; AD-NCVES-005 limits workflow to research-only read-only permissions. Level 8 must reconcile with these decisions rather than silently create duplicate infrastructure or broaden authority.

Safe Level-8 architecture and isolated synthetic-fixture development may proceed. Production integration, independent trust promotion, normative contract processing and final acceptance remain gated.

## 9. Baseline acceptance and non-claims

- Repository identity, branch, exact HEAD and recursive inventory were read from GitHub.
- Current-HEAD CI run #325 was read and its exact `head_sha` matched this baseline HEAD.
- The Level-4 ledger and trust-provisioning specification were read from the current branch; their historical or explicitly blocked claims remain bounded as stated above.
- Existing registry, graph, lifecycle and test source files were inspected.
- This baseline does not claim that all Levels 1–7 are complete.
- This baseline does not claim Level 8 implementation, operational integration, independent verification, or owner acceptance.
- This baseline does not amend NCGS, ADR-006, canonical Documents contracts, frozen registers, branch protection, rulesets, credentials, or protected branches.

**Baseline conclusion:** `L8_DEVELOPMENT_IN_PROGRESS_DEPENDENCIES_BLOCKED`.

Next authorized increment: produce a Level-8 architecture and compatibility decision package that reuses the existing registry, graph and lifecycle foundations, explicitly handles the Level-numbering crosswalk, and keeps production-trust integration fail-closed.
