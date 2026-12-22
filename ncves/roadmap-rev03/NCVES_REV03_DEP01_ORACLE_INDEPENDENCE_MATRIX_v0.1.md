# NCVES REV03 DEP-01 — Oracle Independence and Adversarial Coverage Matrix v0.1

**Created UTC:** 2026-12-21T10:15:00Z  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Status:** ENGINEERING_REFERENCE_ORACLE_ALGORITHMICALLY_DISTINCT / NOT_INDEPENDENT_ACCEPTANCE / GATE-5-PARTIAL  
**Scope:** DEP-01 graph-projection boundary only. This document does not modify the frozen Master Test Register or any normative contract.

## 1. Exact source identities

| Role | Path | Git blob SHA |
|---|---|---|
| Production graph engine | `ncves/engine/dependency_graph.py` | `2089a798faccb2f06e47727a6e43220bde11933d` |
| DEP-01 adapter | `ncves/roadmap-rev03/adapters/dep01.py` | `305543ce2e118ba201f6ba51b15c8697e5d445dd` |
| Engineering reference oracle | `ncves/roadmap-rev03/dep01_independent_oracle.py` | `8295f1bbcc87dd2ee42d0d28e10d99d691afab0b` |
| Functional runner | `ncves/roadmap-rev03/functional_runner.py` | `3657f39eceecd72074957e765b7d01e8a4215f70` |
| Level-2 replay verifier | `ncves/roadmap-rev03/verify_level2_artifact_replay.py` | `58f0c4c1c333cf284057700b0b7511567c08179e` |
| Level-3 boundary verifier | `ncves/roadmap-rev03/verify_level3_oracle_boundary.py` | `9d15097fab4cd737ada04698c83dd5dad9260a3b` |
| DEP-01 adversarial tests | `ncves/roadmap-rev03/test_dep01_independent_oracle.py` | `fcb78d188fa6b78ee5b685c90f0dbc9b45bdb81a` |
| Frozen DEP-01 fixture | `ncves/roadmap-rev03/fixtures/dependencies/NCVES-RM-DEP-01.json` | `6b67e8ec432cc374c6d002c7f3cea7a34726b937` |
| Delegated decision content | `ncves/roadmap-rev03/NCVES-REV033-OWNER-DECISION-RECORD-003.md` | `73a920f2729572bf9a59a829b7b83ae72703a522` |
| Frozen Master Test Register | `ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json` | `d741c5604ab8c32c03fa821eda8a22b6624bafe9` |
| Active manifest | `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.94.json` | `12d22d1599db6cccc9e421af8283077e46089e43` |

Pinned source baselines in the frozen test register:
- NCVES Rev0.3 roadmap blob: `26466bc925c9cf2a4781671024bd00344413a4fe` (the roadmap identifies itself as a non-normative candidate; approval is not inferred).
- NCGS Rev0.3.2 blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- The register remains frozen and unchanged. Its DEP-01 entry still records `execution_status=NOT EXECUTED`, `result_status=NOT OBSERVED`, and `independent_verification_status=NOT VERIFIED`. Engineering CI evidence is separate evidence and does not rewrite those frozen fields.

## 2. Production SUT data path

1. The frozen fixture contains complete dependency relation records, including relation ID, nested source/target identities, relation semantics, strictness, owner, rationale, locator, exit condition and revision metadata.
2. The adapter constructs a new `graph_edges` list containing only `id`, `source_node`, and `target_node`.
3. The production graph engine receives that reduced projection. Its SCC routine uses Tarjan's algorithm; `cyclic_edges` returns the edge dictionaries it receives, sorted by ID.
4. The adapter emits SCCs, cycle presence and cyclic edge IDs. It does not emit or persist complete original relation records.
5. Adapter metadata validation is explicitly identified as Engineering validation of fixture-derived normalized records, not a production SUT result.
6. The adapter labels the boundary `GRAPH_PROJECTION_ONLY` and sets complete original-edge preservation to `NOT_VERIFIED`.

**Consequence:** the graph engine can preserve the reduced edge dictionaries it receives, but the adapter has already discarded source-record fields before the graph engine call. No complete source-record output or persisted readback is exposed in this inspected production path. Complete original-edge preservation therefore remains **NOT_VERIFIED**.

## 3. Oracle algorithm and common-mode dependencies

### Algorithmic distinction actually achieved

- Production SUT: Tarjan strongly-connected-component algorithm in `ncves/engine/dependency_graph.py`.
- Engineering reference oracle: pairwise reachability closure and mutual-reachability equivalence classes in `dep01_independent_oracle.py`.
- The oracle module does not import or call the production SCC implementation.
- It independently derives SCC membership from the input edge direction and checks the frozen strict-edge set, semantic classification, cycle disposition and cyclic edge IDs.
- The 120-case seeded differential test compares the production graph algorithm with a separate pairwise-reachability implementation.

This is a materially distinct algorithmic reference implementation. It is not a fully independent Auditor oracle.

### Independence dimensions

| Dimension | Achieved state | Evidence / limitation |
|---|---|---|
| Algorithmic | PARTIAL / DISTINCT | Tarjan in SUT versus pairwise reachability in Engineering oracle. |
| Implementation | PARTIAL / DISTINCT | Separate source modules and code paths; oracle does not call production SCC code. |
| Data | NOT INDEPENDENT | Same frozen fixture, expected edge identities/semantics and pinned owner-decision content are shared. No independent source-data custodian. |
| Execution | NOT INDEPENDENT | Same repository, GitHub Actions environment, workflow and execution evidence chain. |
| Organizational | NOT INDEPENDENT | Oracle authored and executed by Engineering; no independent Auditor execution is present. |
| Authority | NOT INDEPENDENT | Owner-decision content is pinned and checked, but Owner authority is not externally authenticated. |
| Cryptographic | NOT INDEPENDENT | No externally provisioned Auditor key, independent trust root, external registry or independent checkpoint. |
| Reporting | NOT INDEPENDENT | Functional runner and report generator are part of the same Engineering pipeline; Level-2/Level-3 validate replay/provenance boundaries, not independent semantic truth. |

The oracle's own output declares: `ALGORITHMIC_ONLY; NOT ROLE-INDEPENDENT OR OWNER-AUTHORITY-AUTHENTICATED`. The functional report records independent semantic acceptance as 0/250. No claim of full oracle independence or acceptance is permitted.

### Common-mode dependencies

- Same GitHub repository and source retrieval.
- Same frozen DEP-01 fixture and expected edge set.
- Same owner-decision record and blob identity.
- Same interpretation of the pinned NCVES Rev0.3 and NCGS Rev0.3.2 sources.
- Same Engineering authorship and CI execution environment.
- Same runner/report pipeline.
- No separate Auditor-authored oracle, independent data custodian, external trust root or authenticated Owner/Auditor signature.

## 4. Adversarial coverage and explicit gaps

| Requested case | Current evidence | Boundary / disposition |
|---|---|---|
| Duplicate edge identifiers | Duplicate-ID insertion and edge-ID substitution are rejected. | COVERED at fixture/oracle and shared metadata-validation levels; duplicate-ID real adapter mutation also fails. |
| Parallel edges with distinct identities | The randomized generator enumerates each ordered node pair once; no parallel pair with distinct IDs is generated. | NOT TESTED. DEP-01 domain does not define geometric edges; do not relabel this as a geometric test. |
| Reversed edge direction | Real adapter-boundary mutation changes projection and oracle rejects it. | COVERED, 1 deterministic adversarial case. |
| Self-loops | Seeded graph generator includes self-loops in 90/120 cases. | COVERED at graph-algorithm differential level, not through the DEP-01 adapter. |
| Disconnected components | 52/120 generated graphs contain more than one weakly connected component. | COVERED at graph-algorithm differential level, not as full-record preservation. |
| Cycles | Frozen A↔B negative control; 102/120 generated graphs contain directed cycles. | COVERED at graph-algorithm differential level. |
| Repeated vertices | The dependency graph uses node IDs and relation endpoints, not geometric polylines or vertex sequences. | Geometric repeated-vertex semantics are NOT APPLICABLE to this DEP-01 model. Repeated node use across relations is intrinsic to graph topology. |
| Degenerate/invalid records | Shared metadata validator rejects missing required fields, invalid types, invalid revisions and unknown endpoints. | PARTIAL. The exhaustive shared-validator test iterates DEP-02/DEP-03 fixtures; DEP-01 adapter-specific malformed raw-record coverage is not equivalent. |
| Missing endpoints | Shared validator rejects unknown endpoint IDs. | PARTIAL. No dedicated real DEP-01 adapter test for a missing nested endpoint object. |
| Malformed metadata | DEP-01 semantic mutation is rejected by the oracle; shared validator tests missing/invalid fields and metadata types. | PARTIAL; metadata validation is not full original-record preservation. |
| Normalization collisions | DEP-01 adapter does not perform case-folding or identifier normalization. | NOT APPLICABLE to the inspected path; no normalization stage exists to collide. |
| Projection changes | Dropped input edge, reversed edge direction and duplicate-ID input mutations change the real adapter projection and are rejected by the oracle. | COVERED, 3 non-mocked production graph-boundary tests. |
| Rejected records / unknown edge insertion | Unknown edge insertion and malformed graph oracle cases are rejected. | COVERED at fixture/oracle boundary. |
| Partial execution / adapter exception | Functional runner catches adapter exceptions and persists a fail-closed `ADAPTER_EXECUTION_ERROR` record. | IMPLEMENTED BY CODE INSPECTION; no dedicated DEP-01 malformed-adapter regression is present in the current suite. |
| Empty graph | The randomized generator produced 0/120 cases with no edges; adapter metadata validation requires non-empty nodes/edges. | NOT TESTED as a real adapter-boundary case. |
| Large graph | Randomized differential tests use five nodes per graph. | NOT TESTED. |

The 120-case coverage counts above are derived by replaying the exact seeded generator (`random.Random(20261221)`) and its five-node/0.24 edge-probability loop. They are graph-algorithm differential coverage, not 120 SUT adapter executions.

## 5. Exact execution evidence

- Exact code candidate: `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Manifest v2.94: `12d22d1599db6cccc9e421af8283077e46089e43`.
- Source pins on current PR branch HEAD `278aa38a31ed6155bcb47f3ed44b8991a3345506`: 82/82 matched.
- Preflight #411 / ID `50750970875` / Job `156607604794`: SUCCESS; 250/250.
- Required PR Validation #97 / ID `50776646583` / Job `156692333432`: SUCCESS on merge revision `5a5796e` (PR head `278aa38a31ed6155bcb47f3ed44b8991a3345506` into base `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`); Python 280/280 and registry 89/89.
- Earlier Required PR Validation #94 / ID `50750977288`: SUCCESS on merge revision `a1090b639745485fbda2b2830bd2caa8e0165fac`.
- F-022 dedicated adversarial verifier API tests: 31/31 on Run411.
- Artifact #17416910051: 1,871,851 bytes, 829 ZIP entries, SHA-256 `623d2e41d920ba4298c84b3f6397d74a4755319e42137f9a837097fcad6fc75a`; downloaded and rehashed.
- Functional evidence hashes 250/250 and fixture hashes 250/250 match downloaded artifact bytes.

## 6. Auditor requirements and verdict

The Independent Auditor must independently retrieve the pinned source, independently author or reproduce a separate oracle without importing the production graph implementation or reusing the Engineering fixture generator, preserve raw inputs/outputs, and issue its own verdict. It must distinguish algorithmic independence from data, execution, organizational, authority and cryptographic independence.

Until that occurs:
- `independent_oracle_authored_count=0` for the external Auditor role;
- `independent_oracle_executed_count=0`;
- `independent_verdicts_issued_count=0`;
- `independent_semantic_acceptance=0/250`;
- `complete_original_edge_preservation=NOT_VERIFIED`;
- DEP-01 overall decision remains `BLOCKED`;
- AUD-022-F-001 remains OPEN.

**Engineering verdict:** the reference algorithm is materially distinct from the SUT algorithm, but it is only an Engineering reference oracle with algorithmic independence. Full independent verification and complete original-edge preservation are not established. Gate 5 is PARTIAL, not passed.
