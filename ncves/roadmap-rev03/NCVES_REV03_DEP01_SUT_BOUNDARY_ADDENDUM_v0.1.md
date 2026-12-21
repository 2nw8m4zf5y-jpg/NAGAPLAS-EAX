# NCVES DEP-01 SUT Boundary Adversarial Test Addendum v0.1

**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Created UTC:** 2026-12-21T06:13:00Z  
**Classification:** ENGINEERING CI EVIDENCE · INDEPENDENT AUDITOR REVIEW PENDING  
**Tested source SHA:** `9daffee4bc2ecd60472fb9634619a36dc0a136f2`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**PR:** #214, OPEN / DRAFT / NOT MERGED

## Scope

Five adversarial regressions were added at the DEP-01 SUT-to-adapter observation boundary. The normal adapter calls the production dependency-graph API and captures only its SCC and cyclic-edge projections. The API does not expose or persist complete source edge records. Full original-edge preservation therefore remains `NOT_VERIFIED`.

## Added adversarial cases

The tests inject corrupted return values at the adapter's SUT-output seam and verify that the engineering reference oracle rejects them:

1. `test_sut_boundary_dropping_all_cyclic_edges_is_rejected`
2. `test_sut_boundary_dropping_one_cyclic_edge_is_rejected`
3. `test_sut_boundary_substituted_cyclic_edge_id_is_rejected`
4. `test_sut_boundary_incorrect_scc_projection_is_rejected`
5. `test_sut_boundary_never_promotes_graph_projection_to_full_record_preservation`

The mutation tests use controlled test doubles at the production API boundary. They validate fail-closed handling of dropped or substituted SUT outputs; they do not prove a production persistence layer exists.

## Exact CI results

Full preflight Run #355: run `50740952228`, job `156575769278`, exact SHA `9daffee4bc2ecd60472fb9634619a36dc0a136f2`, SUCCESS.
- Python regression: 268/268 PASS.
- Registry integration: 89/89 PASS.
- Frozen preflight: 250/250 PASS.
- Level-2 replay: 250/250 PASS.
- Level-3 boundary: 250/250 PASS.
- F-022 adversarial API: 31/31 PASS.
- Source pins: 82/82 (26 implementation, 17 regression, 39 execution configuration).

PR validation Run #68: run `50740957361`, job `156575786350`, PR #214 source SHA `9daffee4bc2ecd60472fb9634619a36dc0a136f2`, merge-ref SHA `fbf9a5579b7eb6740a00b9b0d1043abb1c13e4e2`, SUCCESS; regression 268/268 and registry 89/89.

## DEP-01 observed result

- SUT execution: `SUT_EXECUTED`.
- SCC: `[["A", "B"]]`.
- Cyclic-edge IDs: `NCVES-DEP-01-EDGE-A-TO-B`, `NCVES-DEP-01-EDGE-B-TO-A`.
- Engineering reference graph verdict: `PASS`.
- Overall decision: `BLOCKED`.
- Owner authority authenticated: `false`.
- Full original-edge preservation: `NOT_VERIFIED`.
- Independent Auditor verification: `NOT VERIFIED`.

The oracle is algorithmically separate through pairwise reachability, but shares the frozen fixture and owner-decision content. It is not role-independent and does not authenticate Owner authority.

## Artifact integrity

Run #355 artifact ID `17412890001`, ZIP size 1,869,070 bytes, 829 entries. GitHub digest and SHA-256 recomputed from downloaded bytes both equal `6bb2e1e7ed6b0909e2daf75917cc372640065a81b4f72e3ca53bc94855eeca57`.

Five report hashes were recomputed from downloaded artifact bytes and recorded in `ncves/roadmap-rev03/records/NCVES_REV03_CI_EVIDENCE_RECORD_RUN355_v0.1.json`:
- `generated-preflight/NCVES_REV03_AUTOMATED_PREFLIGHT_REPORT_v0.5.json`: `3e1780799b3ab84b478f15a0985f9fe1f3e761022fc01a1c70f8514598207c38`
- `generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json`: `ea1f35ef2664c7db726843cc687c58d389d360b54691fdafc2a7f650eba993d9`
- `generated-preflight/NCVES_REV03_LEVEL2_REPLAY_REPORT_v0.1.json`: `d956d168f884bd6827fdbb2f74f95f0bb3923c31d2404e9c7bcd15d01dddb678`
- `generated-preflight/NCVES_REV03_LEVEL3_ORACLE_BOUNDARY_REPORT_v0.1.json`: `fd0b1190d9b8aa5ff0d36fccba49d026ea1d7b2bb3ad936ce7e4d61f3595fb0f`
- `generated-preflight/f022-api-evidence/SUMMARY.json`: `e58bd4e37d98acbf668c3e296d70a07047fce4fe30f2a24c4163548b4dad934f`

## Preserved failed attempts and non-claims

- Run #353 (`50740552158`) failed on a stale DEP-01 test-source pin.
- Run #354 (`50740751499`) failed on stale active-manifest references in `test_fixture_authority.py`.
- Both failures remain recorded. Manifest v2.79 reconciled source pins and active references; Run #355 is the successful successor.
- Independent semantic acceptance: 0/250. Locator semantic acceptance: 0/17.
- Production Auditor trust root and external registry: NOT PROVISIONED.
- Owner acceptance: NOT GRANTED. F-023: PARTIAL. Level 4: BLOCKED.
- PR #214 remains OPEN / DRAFT / NOT MERGED. No protected branch, secret, key or governance setting was changed.
