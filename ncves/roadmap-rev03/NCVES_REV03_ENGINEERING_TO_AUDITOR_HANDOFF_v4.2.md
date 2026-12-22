# NAGAPLAS ENGINEERING → INDEPENDENT AUDITOR HANDOFF v4.2

**Mission:** `NCVES-L4-SUPREME-REMEDIATION-002`  
**Audit response:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Status:** ENGINEERING CI VERIFIED / INDEPENDENT AUDIT PENDING / LEVEL 4 BLOCKED.

## 1. Exact source identity

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Exact code candidate tested: `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`
- Exact code candidate tree SHA: `8eac46a36c5ad6f4b18c3c01654623cd6d51a145`
- PR #214: OPEN / DRAFT / NOT MERGED.
- PR base branch: `engineering/ncves-audit015-f022-f023-level4-20261220`
- PR base SHA: `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`
- Required PR Validation #94 merge commit: `a1090b639745485fbda2b2830bd2caa8e0165fac`
- Active manifest: `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.94.json`
- Manifest revision: `2.94`
- Manifest Git blob SHA: `12d22d1599db6cccc9e421af8283077e46089e43`
- Frozen master register: `NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json`, blob `d741c5604ab8c32c03fa821eda8a22b6624bafe9`; unchanged.

## 2. AUD-016-F-002 — structured binding-level execution scope

Manifest v2.94 requires the DEP-01 binding to declare `execution_scope=GRAPH_PROJECTION_ONLY` in the machine-readable schema. The same binding must declare `execution_class=SUT_EXECUTED`, because production graph functions really are invoked. The scope field is restricted to DEP-01; non-DEP-01 cases cannot declare it.

A formal compatibility policy is present:
- legacy manifests are historical-only and cannot be used for current execution or acceptance;
- missing DEP-01 scope is rejected fail-closed;
- scope inference from explanatory note text is prohibited.

The structured scope is enforced and propagated through:
1. functional runner manifest validation and pre-execution guard;
2. adapter observation and persisted evidence;
3. fixture authority manifest schema 0.2 and its per-fixture/aggregate scope;
4. Level-2 replay binding, observation, evidence, per-case result and aggregate count;
5. Level-3 boundary binding, observation, evidence, per-case result and aggregate count;
6. functional execution report, Auditor review packet and top-level automated preflight summary.

Level-2 and Level-3 use independent validation code rather than trusting a runner-supplied scope result. Missing, unsupported, contradictory, note-only and non-DEP-01 scope declarations have regression coverage.

## 3. AUD-022-F-001 — actual SUT-boundary adversarial verification

The final regression suite includes real, non-mocked adapter-boundary tests:
- removing an input edge changes the production graph projection and the engineering oracle rejects it;
- reversing edge direction changes the production graph projection and the oracle rejects it;
- duplicating an edge identity is not silently normalized and the oracle rejects it;
- a seeded 120-graph test compares the production Tarjan SCC and cyclic-edge projection with a pairwise-reachability reference algorithm that does not import the production SCC implementation.

These tests improve verification of the graph-projection boundary. They do **not** establish full original-edge record preservation.

The production dependency graph API returns SCC/cycle projections only. It does not expose a complete original-edge record or persisted readback. Therefore:
- `execution_scope=GRAPH_PROJECTION_ONLY`;
- `case_decision=null` in the SUT observation;
- the engineering reference oracle computes `BLOCKED`;
- `original_edge_preservation_status=NOT_VERIFIED`;
- Owner authority is not externally authenticated.

The engineering reference oracle has algorithmic separation but shares the frozen fixture and owner-decision content. It is not a role-independent or cryptographically independent Auditor oracle.

## 4. Exact-SHA CI

### Automated preflight Run #411
- Run ID: `50750970875`
- Job ID: `156607604794`
- Exact SHA: `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`
- Conclusion: SUCCESS.
- Python regression: 280/280.
- Registry integration: 89/89.
- F-022 adversarial verifier API tests: 31/31.
- Structural preflight: 250/250.
- Level-2 replay: 250/250.
- Level-3 boundary: 250/250.
- Top-level preflight scope summary: `{"GRAPH_PROJECTION_ONLY":1}`.

### Required PR Validation #94
- Run ID: `50750977288`
- Job ID: `156607624458`
- PR head SHA: `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`
- Merge commit SHA: `a1090b639745485fbda2b2830bd2caa8e0165fac`
- Conclusion: SUCCESS.
- Python regression: 280/280.
- Registry integration: 89/89.

## 5. Independently recomputed artifact and evidence hashes

- Artifact ID: `17416910051`
- Size: 1,871,851 bytes
- ZIP entries: 829
- GitHub SHA-256: `623d2e41d920ba4298c84b3f6397d74a4755319e42137f9a837097fcad6fc75a`
- SHA-256 recomputed from downloaded ZIP bytes: exact match.
- Functional evidence hashes: 250/250 match ZIP contents.
- Fixture hashes: 250/250 match ZIP contents.
- Manifest source pins: 82/82 exact Git tree blob matches (26 implementation, 17 regression, 39 execution configuration; 81 unique paths).

Report SHA-256 values recomputed from the downloaded artifact:
- Automated preflight: `2b31c49fc9e3cbecb68fd6d32cf11b7d6983a15f80a65749b976fe432df538e0`
- Functional execution: `332701715542921bb196b70b200d108e7ef59280db094ded9da93ae110659ac6`
- Level-2 replay: `8b2967fbb8d730e7c892a673f8f0fefbd13da420d4c2360fb497e7467c9f1620`
- Level-3 boundary: `26c71fa5c5c1e53a2bf6f3b803a5469becedf47b57dd05c96eff6fad52412118`
- Fixture authority: `255be9ce2eb17efd1c668c2bcacc9881f7a4a79db2752dd1853baeef5a4d0dff`
- Auditor review packet: `85feb7bb85b044e17d19d19558419c3aaa6cccb449cd87a8244f1f619bda9e0f`
- Locator semantic review: `e5ee3f7be26dae33a36d76841fe921aa74d5d3dce8b9b8b7ccf7d7801b7f4ef8`
- F-022 summary: `eadf06432b4679ef779f12bd0f45f41d93b4f82cf88cafbf1df2086b4b2ed3dd`

## 6. Exact interpretation of the generated reports

Functional report:
- 250 cases; completion status `NOT COMPLETE`.
- 85 `SUT_EXECUTED`, 17 `CONTROL_OBSERVED`, 148 `SOURCE_CAPTURE_ONLY`.
- 84 cases are executed pending independent oracle; one case is BLOCKED.
- `execution_scope_counts={"GRAPH_PROJECTION_ONLY":1}`.
- functional pass count 0; functional fail count 0.
- independent oracle authored/executed/verified counts 0.
- independent verdicts 0; independent acceptance 0/250; Owner acceptance 0.

Level-2 and Level-3:
- each reports 250/250 technical replay/boundary checks PASS;
- both carry `execution_scope_counts={"GRAPH_PROJECTION_ONLY":1}`;
- neither reports independent semantic acceptance;
- Level-3 trust status remains `BLOCKED_NO_VERIFIABLE_TRUST_ROOT`.

Locator review:
- 17 locator claims; independent semantic support 0/17.

## 7. Preserved unsuccessful iterations

The append-only CI failure ledger v0.4 records:
- Preflight #407: manifest schema syntax error (missing comma).
- Preflight #408: DEP-01 regression fixture omitted required scope.
- Preflight #409: negative test accidentally supplied the scope it intended to omit.
- PR validation #90–#92: matching failures on the respective merge refs.
- Preflight #410 and PR validation #93: successful intermediate v2.93 candidate.
- Preflight #411 and PR validation #94: final v2.94 candidate passed.

Failed attempts and their GitHub artifact IDs/digests are retained. The #407–#409 small failure artifacts are recorded as GitHub-retained and not independently downloaded/rehashed; the final #411 artifact was downloaded and rehashed.

## 8. Findings and closure boundaries

- **AUD-016-F-001 — HIGH / OPEN:** Documents PR #12 metadata and Engineer-to-Auditor pointers are being updated on the feature branch. Documents main remains unchanged until authorized merge and exact main-branch INDEX/LATEST readback. Auditor does not merge.
- **AUD-016-F-002 — MEDIUM / ENGINEERING CORRECTION VERIFIED, AUDITOR REVIEW PENDING:** structured binding-level scope and all identified consumers are now enforced; exact-SHA CI and artifact evidence pass. Keep OPEN until independent Auditor reproduction and verdict.
- **AUD-022-F-001 — OPEN:** actual graph-projection boundary has new non-mocked adversarial tests and randomized differential tests. Complete original-edge record preservation remains NOT_VERIFIED. Do not close without a real production API/persisted readback or an Owner-authorized change to the normative requirement.
- F-023 remains a separate partial governance blocker.
- Independent semantic acceptance remains 0/250; locator support 0/17; Owner acceptance NOT GRANTED.
- Level 4 remains BLOCKED / NOT COMPLETE. Levels 5–8 remain deferred.

## 9. Requested independent Auditor work

1. Re-fetch exact candidate SHA `51ed50d841963978d61bc2e90d7b9e4673b4b9fc` and manifest v2.94.
2. Independently verify all 82 source pins and the final artifact digest.
3. Inspect the structured binding schema and all execution-scope consumers.
4. Independently run the real SUT-boundary adversarial tests and randomized graph oracle tests.
5. Challenge common-mode risks and the shared fixture/authority assumptions.
6. Confirm full original-edge preservation remains NOT_VERIFIED unless new production evidence exists.
7. Review Documents PR #12 metadata and keep AUD-016-F-001 open until main-branch readback.
8. Issue separate verdicts for each finding; do not infer Owner acceptance from engineering CI.

## 10. Governance

- PR #214 remains OPEN / DRAFT / NOT MERGED.
- No `main` or ICM-001 changes.
- No protected ruleset, repository settings, secrets, keys or trust roots changed.
- No Owner acceptance, Level-4 acceptance, release or deployment is claimed.
