# NAGAPLAS NCVES REV03 — ENGINEER TO INDEPENDENT AUDITOR HANDOFF v4.4

**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Created UTC:** 2026-12-21T10:15:00Z  
**Status:** ENGINEERING_EVIDENCE_PREPARED / ADVERSARIAL_COVERAGE_PARTIAL / AUDITOR_RETEST_PENDING / LEVEL4_BLOCKED  
**Predecessor:** `NCVES_REV03_ENGINEERING_TO_AUDITOR_HANDOFF_v4.3.md` (blob `48fc568afc953cb4bfdfc78b857b4acd705bbd15`).

## 1. Corrected audit provenance

- Audit: `NCVES-AUDIT-017`.
- Exact source report: `ncves отчеты/аудитор-для-инженера/reports/20261221T065837Z-017_NCVES_REPORT_024_INDEPENDENT_REVIEW.md`.
- Correct Git blob SHA: `ccc6a257fca5191059a543448dffb8ca5bf20835`.
- Incorrect predecessor transcription in REPORT-025/register v0.1: `ccc6a257a8d7e9fbd10d4b8e4a0f1fce4e1b5b13`.
- Corrective Engineer report REPORT-026 blob: `4a17c56cbc544fced143f0949e964fbc19bc81a2`.
- Documents branch HEAD after REPORT-026/INDEX/LATEST readback: `5b5bbc3c40b1554608f7ffe4cc8ce3efe6405dac`.
- Documents PR #12: OPEN / DRAFT / NOT MERGED. Documents main HEAD `e7d4cafd95c05fb92c5e0a0e0fd8913ccf53e4c6`; main LATEST still points to REPORT-022.
- PR #12 API last-reported base SHA `5d5fbbc14e29de1a42ccd64293c5a2ae32e22716` differs from live main HEAD; base freshness is NOT VERIFIED. No rebase or merge occurred.

## 2. Exact engineering identities

- EAX branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`.
- Current PR #214 HEAD: `278aa38a31ed6155bcb47f3ed44b8991a3345506`.
- PR #214: OPEN / DRAFT / NOT MERGED.
- PR base branch: `engineering/ncves-audit015-f022-f023-level4-20261220`, HEAD `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- Exact code candidate: `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Active manifest v2.94 blob: `12d22d1599db6cccc9e421af8283077e46089e43`.
- Source pins rechecked against current PR HEAD: 82/82 matched.
- AUDIT-017 finding register v0.2 blob: `bc84ee579bbe3ea7e2c9b20bb285031e729fd928`.
- General findings register v1.2 blob: `c2b934999e0e57623ce6163285bb3b694ca234ba`.
- Work package v0.6 blob: `65aa81fcdfcc81d6c915e654c2ffcebbcdc59173`.
- Oracle independence matrix v0.1 blob: `0e4dc063647f42b7775657674fc519294b18b480`.

## 3. Exact-SHA CI and artifact

- Preflight #411 / ID `50750970875` / Job `156607604794`: SUCCESS on exact code SHA `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Required PR Validation #97 / ID `50776646583` / Job `156692333432`: SUCCESS on PR head `278aa38a31ed6155bcb47f3ed44b8991a3345506`; merge revision `5a5796e`; Python 280/280 and registry 89/89.
- Required PR Validation #94 / ID `50750977288`: SUCCESS on earlier merge revision `a1090b639745485fbda2b2830bd2caa8e0165fac`.
- F-022 dedicated adversarial verifier tests: 31/31 on Run411.
- Structural preflight, Level-2 replay and Level-3 boundary: each 250/250 technical checks.
- Artifact #17416910051: 1,871,851 bytes, 829 ZIP entries, SHA-256 `623d2e41d920ba4298c84b3f6397d74a4755319e42137f9a837097fcad6fc75a`; downloaded and rehashed.
- Functional evidence hashes 250/250 and fixture hashes 250/250 matched artifact bytes.

## 4. Oracle independence and adversarial coverage

Read `NCVES_REV03_DEP01_ORACLE_INDEPENDENCE_MATRIX_v0.1.md` in full.

Engineering has a materially distinct algorithmic reference implementation: production Tarjan SCC versus pairwise-reachability equivalence classes. It is not an independent Auditor oracle:
- shared fixture and expected edge data;
- shared pinned owner-decision content;
- same repository, CI environment and report pipeline;
- Engineering authorship and execution;
- Owner authority not externally authenticated;
- no external Auditor key, trust root, registry or independent checkpoint.

The frozen Master Test Register v0.3.2 remains unchanged and continues to state NOT EXECUTED / NOT OBSERVED / NOT VERIFIED for independent verification. Engineering must not rewrite those fields or declare independent acceptance.

Three non-mocked DEP-01 adapter-boundary regressions passed: dropped input edge, reversed direction and duplicate edge ID. The 120 seeded graph differential test passed; it covers self-loops, disconnected components and cycles at graph-algorithm level, not 120 adapter executions.

The matrix records untested or inapplicable cases, including parallel edges with distinct IDs, empty and large graphs, and a dedicated DEP-01 malformed-adapter regression. The functional runner catches adapter exceptions and persists a fail-closed error record, but this exact malformed-input path lacks a dedicated DEP-01 regression.

The adapter reduces raw relation records to `id`, `source_node`, `target_node` before graph analysis. The graph engine only returns projections for those reduced inputs. No complete original source record or persisted record readback is exposed. Therefore:
- `execution_scope=GRAPH_PROJECTION_ONLY`;
- graph projection technical checks: PASS;
- complete original-edge preservation: NOT_VERIFIED;
- DEP-01 overall decision: BLOCKED;
- AUD-022-F-001: OPEN.

## 5. F-023 live governance

Ruleset `NAGAPLAS-MAIN-GOVERNANCE` ID `30025420` is active on EAX main. Required status check `NCVES required PR validation` (integration ID `15368`) and Last Push Approval are enabled. One PR approval, stale-approval dismissal and review-thread resolution are enabled. Deletion/non-fast-forward are blocked; bypass actors are empty; current identity cannot bypass.

Code Owner Review remains disabled; no CODEOWNERS file was found. Strict up-to-date checks are disabled. No effective negative enforcement test against main was executed. No settings were changed. F-023 remains PARTIAL / OPEN.

## 6. Finding matrix

| Finding | Evidence | Current status |
|---|---|---|
| AUD-016-F-001 | REPORT-026 and INDEX/LATEST readback on Documents PR #12 branch | OPEN pending authorized merge and exact main readback |
| AUD-016-F-002 | Manifest v2.94 structured scope; Run411 and PR #97 SUCCESS | OPEN pending Independent Auditor reproduction/verdict |
| AUD-022-F-001 | Three real adapter-boundary adversarial tests; complete source-record output absent | OPEN / NOT_VERIFIED |
| F-023 | Required check and Last Push Approval enabled; Code Owner review disabled | PARTIAL / OPEN |
| Production Auditor trust root | No external key, registry or checkpoint provisioned | BLOCKED |
| Owner acceptance | No Owner acceptance event | NOT_GRANTED |

## 7. Required Independent Auditor actions

1. Independently retrieve exact code SHA `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`, manifest v2.94 and all 82 source pins.
2. Independently reproduce the producer-to-consumer execution-scope contract.
3. Independently author or reproduce a graph oracle without importing the production graph algorithm or reusing Engineering fixture generation; preserve raw inputs and outputs.
4. Challenge the untested cases identified in the matrix only where the actual domain contract permits them.
5. Do not upgrade complete original-edge preservation without actual production source-record output or persisted readback.
6. Issue independent verdicts for AUD-016-F-001, AUD-016-F-002 and AUD-022-F-001. Engineering has not closed any of them.
7. Keep algorithmic distinction separate from data, execution, organizational, authority and cryptographic independence.

## 8. A–Z and authority

The operational A–Z file has 306 rows and maps 148 materially affected canonical items. The authoritative release 0.3.25 baseline snapshot/hash is unavailable; historical states are not reconstructed. No A–Z state transition or acceptance is claimed.

No protected main branch, ICM-001, PR merge, settings, secrets, credentials, signing keys, trust roots, releases or deployments were changed. NCVES Level 4 remains BLOCKED / NOT COMPLETE; NCVES is NOT ACCEPTED; Levels 5–8 remain deferred.
