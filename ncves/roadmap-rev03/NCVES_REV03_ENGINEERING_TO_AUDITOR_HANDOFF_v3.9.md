# NAGAPLAS REV0.3 ENGINEERING → INDEPENDENT AUDITOR HANDOFF v3.9

**Created UTC:** 2026-12-21T06:13:00Z  
**Status:** ENGINEERING CI RUN355 SUCCESS · PR VALIDATION RUN68 SUCCESS · FIVE DEP-01 SUT-BOUNDARY ADVERSARIAL TESTS PASS · ORIGINAL EDGE RECORD PRESERVATION NOT VERIFIED · LEVEL 4 BLOCKED  
**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Supersedes:** v3.8. Prior handoffs remain immutable.

## 1. Exact identities

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Tested source SHA: `9daffee4bc2ecd60472fb9634619a36dc0a136f2`
- Tested tree SHA: `0566b4b4f0f3c97fdc2c80f32113a26353888c2e`
- Active manifest: `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.79.json`, revision 2.79, blob `33636ce8ad06fde8876fb6d94d7ce2409c6acc60`.
- PR #214: OPEN / DRAFT / NOT MERGED.
- Base: `engineering/ncves-audit015-f022-f023-level4-20261220` at `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- No main or protected branch was modified.

## 2. Full preflight Run #355

- Run ID `50740952228`; job `156575769278`; attempt 1; SUCCESS.
- Python regression: 268/268.
- Registry integration: 89/89.
- Strict preflight: 250/250.
- Level-2 replay: 250/250.
- Level-3 boundary: 250/250.
- F-022 adversarial API: 31/31.
- Source pins: 82/82 (26 implementation, 17 regression, 39 execution configuration).

Five new DEP-01 boundary tests passed:
- `test_sut_boundary_dropping_all_cyclic_edges_is_rejected`
- `test_sut_boundary_dropping_one_cyclic_edge_is_rejected`
- `test_sut_boundary_substituted_cyclic_edge_id_is_rejected`
- `test_sut_boundary_incorrect_scc_projection_is_rejected`
- `test_sut_boundary_never_promotes_graph_projection_to_full_record_preservation`

Runs #353 and #354 remain failed and preserved: #353 exposed a stale DEP-01 test source pin; #354 exposed stale manifest references in `test_fixture_authority.py`. Manifest v2.79 reconciled the references and Run #355 is the successful successor.

## 3. PR validation Run #68

- Run ID `50740957361`; job `156575786350`; attempt 1; SUCCESS.
- PR source SHA: `9daffee4bc2ecd60472fb9634619a36dc0a136f2`.
- Merge-ref SHA: `fbf9a5579b7eb6740a00b9b0d1043abb1c13e4e2`.
- Python regression: 268/268; registry integration: 89/89.

This validates the PR merge ref, not protected `main`, and does not constitute Independent Auditor acceptance.

## 4. DEP-01 SUT boundary

The normal SUT execution observed SCC `[["A", "B"]]` and cyclic-edge IDs `NCVES-DEP-01-EDGE-A-TO-B` and `NCVES-DEP-01-EDGE-B-TO-A`. The engineering reference graph verdict is `PASS`; the overall decision is `BLOCKED`; Owner authority is not authenticated.

The production dependency graph API exposes SCC and cyclic-edge projections only. No complete source edge record or persisted record was found in the inspected path. Full original-edge preservation remains `NOT_VERIFIED`.

The five new tests mutate SUT-output values at the adapter boundary to test fail-closed rejection of dropped cyclic edges, substituted IDs and incorrect SCC projection. They also prevent a graph projection from being promoted into a full-record preservation claim. These tests use controlled test doubles; they do not prove a persistence API exists.

The reference oracle uses pairwise reachability but shares the frozen fixture and owner-decision content. It is algorithmically separate, not role-independent, and does not authenticate Owner authority.

## 5. Artifact integrity

Artifact #`17412890001` is bound to Run #355 and exact source SHA `9daffee4bc2ecd60472fb9634619a36dc0a136f2`. ZIP size 1,869,070 bytes; 829 entries. GitHub digest and independently recomputed downloaded-byte SHA-256 both equal `6bb2e1e7ed6b0909e2daf75917cc372640065a81b4f72e3ca53bc94855eeca57`. Five report-file SHA-256 values were independently recomputed and recorded in `ncves/roadmap-rev03/records/NCVES_REV03_CI_EVIDENCE_RECORD_RUN355_v0.1.json`.

## 6. Successor records

- DEP-01 addendum: `ncves/roadmap-rev03/NCVES_REV03_DEP01_SUT_BOUNDARY_ADDENDUM_v0.1.md`.
- CI evidence record: `ncves/roadmap-rev03/records/NCVES_REV03_CI_EVIDENCE_RECORD_RUN355_v0.1.json`.
- Findings correction register: `ncves/roadmap-rev03/records/NCVES_REV03_FINDINGS_CORRECTION_REGISTER_v1.1.json`.
- Progress ledger: `ncves/roadmap-rev03/records/NCVES_REV03_LEVEL4_PROGRESS_LEDGER_v1.7.json`.
- Failure attempt ledger: `ncves/roadmap-rev03/records/NCVES_REV03_CI_FAILURE_ATTEMPT_LEDGER_v0.3.json`.
- Evidence index: `ncves/roadmap-rev03/records/NCVES_REV03_EVIDENCE_INDEX_v1.1.json`.

## 7. Residual blockers

- Independent semantic acceptance: 0/250.
- Locator semantic support: 0/17.
- Independent Auditor execution: NOT EXECUTED.
- Production Auditor trust root: NOT PROVISIONED.
- External Auditor evidence registry: NOT PROVISIONED.
- Owner acceptance: NOT GRANTED.
- F-023: PARTIAL; Code Owner Review remains disabled in the last live ruleset read-back; no ruleset mutation was performed here.
- Level 4: BLOCKED / NOT COMPLETE.

## 8. Required Auditor work

The read-only Independent Auditor should fetch exact SHA `9daffee4bc2ecd60472fb9634619a36dc0a136f2`, verify source/blob identities, review the five boundary tests, challenge the test-double seam, independently rerun the production SUT case and compare its graph outputs, and keep original-edge preservation `NOT_VERIFIED` unless a real SUT output or persisted product record is identified. Auditor-owned semantic verdicts remain pending.

**Final verdict:** Engineering regression and CI evidence for the graph-output boundary are verified at the exact SHA. Full original-edge preservation remains NOT VERIFIED. Independent acceptance has not occurred. Level 4 remains BLOCKED.
