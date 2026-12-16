# HRA-004 — NCGS relation-edge schema and graph-oracle analysis

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-010
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Source schema blob: f8fdae16428374bb006444b9537bc4e94320e443
Status: CANDIDATE RESEARCH / NOT NORMATIVE / OWNER APPROVAL NOT REQUIRED FOR THIS RESEARCH ARTIFACT

## 1. Normative requirement

§24.2 requires every relation edge to identify a stable relation ID, source/target contract and requirement, target revision, owner, rationale and exit condition. It separately defines ten relation types and six dependency-ordering types. Only HARD_PREREQUISITE edges must form a DAG within a release baseline; other relation cycles are not automatically defects.

The current `contract-record.schema.json` embeds relations under a parent metadata record. It requires relation_id, relation_type, target_id, target_revision, rationale and owner, but omits source_requirement_id, target_requirement_id and exit_condition. The containing metadata record supplies source contract_id and revision, so the candidate treats that parent identity as the edge's source contract/revision. This containment interpretation is explicit in the oracle and must be revisited if edges are ever serialized independently.

## 2. Candidate schema delta

Research candidate: `docs/ncgs/candidate/contract-record-relations-candidate.schema.json`.

Added required non-empty fields:
- `source_requirement_id`
- `target_requirement_id`
- `exit_condition`

Strengthened relation_id to non-empty string, target_id to the existing contract-ID lexical pattern, and target_revision to the existing semantic-version pattern.

Deliberately NOT changed:
- `dependency_type` remains optional. §24.2 says dependency ordering is a separate attribute and defines its vocabulary, but does not state with complete precision whether every edge must carry it or whether non-ordering relations may omit it. Candidate test preserves this ambiguity instead of deciding it.
- `additionalProperties` is not set to false on the nested edge object. F-007 extension policy remains unresolved; this candidate does not silently close the schema.
- No reciprocal relation pairing is imposed. §24.2 says non-reciprocal parent/child links are defects only where reciprocity is required, but the current source does not enumerate which relation types require reciprocity.
- No hard-prerequisite lifecycle readiness/approved-bootstrap rule is implemented in this oracle. That depends on the still unresolved F-013 bootstrap policy and a machine-readable approval artifact.

## 3. Independent graph oracle

Added `.github/scripts/ncgs_relation_oracle.py`. It accepts a finite set of metadata records representing one release-baseline snapshot and an external requirement-ID inventory keyed by exact (contract_id, revision). It checks:
1. global relation_id uniqueness across the supplied records;
2. source requirement existence within the containing source contract/revision;
3. exact target contract/revision existence;
4. target requirement existence within that exact target revision;
5. valid relation/dependency vocabulary;
6. strongly connected components over HARD_PREREQUISITE edges only, including self-loops.

It deliberately does not flag cycles among other relation types. The iterative Kosaraju SCC implementation is separate from the JSON Schema validator and avoids Python recursion-depth limits. This is a research oracle, not production registry code. It does not prove reciprocity rules, full registry persistence, concurrent graph mutation safety or release activation authorization.

## 4. Tests

Added `.github/scripts/test_ncgs_relation_oracle.py` (15 test methods after robustness extension):
- schema meta-validation;
- required endpoint/exit-condition negative cases;
- non-empty value checks;
- exact semantic-version pinning;
- explicit preservation of unresolved optional dependency_type and open extension policy;
- valid graph;
- dangling source and target requirement references;
- exact target revision absence;
- global duplicate relation IDs;
- hard-prerequisite SCC and self-loop detection;
- non-hard cycle non-defect control.

The tests are characterization and candidate checks. They do not assert that the proposed candidate is owner-approved normative policy.

## 5. Verdict

PROVEN FROM SOURCE: current schema cannot represent the three explicit §24.2 edge fields.
VERIFIED IN CANDIDATE: the proposed schema can require and validate those fields without altering the normative Documents source.
PROPOSED: parent metadata contract_id/revision provide source contract/revision context for nested edges.
UNDERSPECIFIED: whether dependency_type is mandatory on every edge; which relation types require reciprocal links; machine-evaluable structure for exit_condition; registry requirement-ID inventory source; bootstrap exception semantics for non-ACTIVE hard prerequisites.
NOT CLAIMED: production readiness, full graph-validator completeness, normative approval or deployment.

No Documents files changed.

## 6. EAX audit workflow correction evidence

On EAX head `1b4c4b5a658940b89a8e088a45283bd907a8efbb`:
- Push run `49170885239`, job `151261169290`: SUCCESS; 241 tests in 0.132s; checked-out SHA equals head.
- PR run `49170891070`, job `151261188192`: SUCCESS; 245 tests in 0.178s; checked-out merge SHA `b9742843b01cd3e743d0905b1f8cbbae195ade92`; PR head `1b4c4b5a658940b89a8e088a45283bd907a8efbb`; PR base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- The new source-identity log step worked in both runs. The script path glob is statically verified in both event filters; an isolated script-only trigger event was not generated.
- These runs precede the HRA-004 relation candidate commit; they do not execute the 14 new relation tests.

## 7. Large-graph robustness correction

Review found that a recursive SCC traversal could exceed Python's recursion limit on a long dependency chain, even when the graph is acyclic. The oracle now uses iterative Kosaraju traversal. A 1,200-node hard-prerequisite chain is added as a regression case; it must complete with no cycle or recursion failure. Required relation strings also reject whitespace-only values using a non-whitespace pattern, not merely `minLength`.

## 9. HRA-004 exact-head CI result

On EAX head `ff3445eda8f47fcf6180abca3ae9c3b8b99b8313`:
- Push run `49171734825`, job `151263880276`: SUCCESS; 256 tests in 0.190s; checked-out SHA equals head.
- PR run `49171742621`, job `151263903260`: SUCCESS; 264 tests in 0.164s; checked-out merge SHA `310eb6561de401fa98cbeff10f3e00778c73c344`; actual merge parents `1301c95df04aa909749b06ac770e5e203fe66951` and `ff3445eda8f47fcf6180abca3ae9c3b8b99b8313`.
- All 15 relation-oracle tests passed in both, including 1,200-node chain.
- The PR merge tree contains eight existing GigaChat test methods absent from branch head.
- PR event payload base SHA `5a913d3b42721c7be047d9f1177a9f023a0c4c2c` differs from actual merge parent `1301c95df04aa909749b06ac770e5e203fe66951`. The timing/cause is not yet proven. Workflow now logs actual merge parents separately from PR_EVENT_BASE_SHA.

## 10. CI parent-identity logging refinement

The first source-identity logging correction on EAX commit `ad1890b7c08ae2753cc8d3356eabec538ea2bba3` emitted the checkout SHA and event base SHA, but `CHECKED_OUT_PARENTS` showed only the checkout SHA because `actions/checkout@v4` defaulted to shallow `fetch-depth: 1`. Regression tests passed (push 256, PR 264), but parent identity was not established. The workflow now uses `fetch-depth: 2`; the next CI run must verify the direct parent list.

## 11. CI source-parent identity verified

The workflow now checks out two commits of history and records:
- `CHECKED_OUT_SHA`
- `CHECKED_OUT_PARENTS` via `git rev-list --parents -n 1 HEAD`
- `PR_HEAD_SHA`
- `PR_EVENT_BASE_SHA` (the event payload snapshot, not assumed to be the merge commit's first parent).

On EAX head `d10f6c503fb86af73df92e63bbc2f71bb361aa60`:
- Push run `49172189230`, job `151265324171`: SUCCESS; 256 tests in 0.201s; checkout d10f6c... with parent ad1890....
- PR run `49172194243`, job `151265340156`: SUCCESS; 266 tests in 0.129s; checkout merge d1202e... with parents 46ffe... + d10f6c....
- Git Data API commit object exactly confirms the two PR merge parents.
- All 15 relation tests passed in both.
- EAX-CI-F-002 and EAX-CI-T-002 are VERIFIED.

## 12. Integrated relation/schema policy candidates

The F-010 relation completeness candidate is now integrated with F-007:
- strict integrated contract-record candidate;
- namespaced-extension integrated contract-record candidate.

Both require source_requirement_id, target_requirement_id and exit_condition, close unknown direct relation fields and preserve AI provenance minLength harmonization. The namespaced candidate allows only `x-*` keys under `extensions`. dependency_type remains optional pending owner resolution.

## 13. F-010 / F-007 integrated candidate CI result

On EAX head `351b65676d360899ce35f766c178e15aa5c996b8`:
- Push run `49177737891`, job `151283061167`: SUCCESS; 341 tests in 0.640s.
- PR run `49177743557`, job `151283078163`: SUCCESS; 351 tests in 0.405s.
- All nine integrated relation policy tests and 15 relation oracle tests passed in both.
- PR merge checkout `24b13dd32b7570a5173d8cd07d7048f23ccc1781`, parents 46ffe... + 351b656..., Git Data API confirms.

