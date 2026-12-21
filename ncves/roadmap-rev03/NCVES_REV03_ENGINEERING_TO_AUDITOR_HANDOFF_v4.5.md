# NAGAPLAS NCVES REV03 — ENGINEER TO INDEPENDENT AUDITOR HANDOFF v4.5

**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Created UTC:** 2026-12-21T10:25:00Z  
**Status:** ENGINEERING_EVIDENCE_PREPARED / ADVERSARIAL_COVERAGE_PARTIAL / AUDITOR_RETEST_PENDING / LEVEL4_BLOCKED  
**Predecessor:** `NCVES_REV03_ENGINEERING_TO_AUDITOR_HANDOFF_v4.4.md` (blob `fd5df02eae8cb7a987337e9dc99e6d3e1c9c106a`). This revision corrects the A–Z baseline interpretation; prior handoff remains immutable.

## 1. Corrected AUDIT-017 source provenance

- Audit: `NCVES-AUDIT-017`.
- Exact source report: `ncves отчеты/аудитор-для-инженера/reports/20261221T065837Z-017_NCVES_REPORT_024_INDEPENDENT_REVIEW.md`.
- Correct Git blob SHA: `ccc6a257fca5191059a543448dffb8ca5bf20835`.
- Incorrect predecessor transcription in REPORT-025/register v0.1: `ccc6a257a8d7e9fbd10d4b8e4a0f1fce4e1b5b13`.
- Corrective Engineer report REPORT-026 blob: `4a17c56cbc544fced143f0949e964fbc19bc81a2`.
- Documents branch HEAD after current LATEST/INDEX refresh: `3db3589fc098e67b8f33a1bd5ccc8ca63cd17b2a`.
- Documents PR #12: OPEN / DRAFT / NOT MERGED. Documents main HEAD `e7d4cafd95c05fb92c5e0a0e0fd8913ccf53e4c6`; main LATEST still points to REPORT-022.
- PR #12 API last-reported base SHA `5d5fbbc14e29de1a42ccd64293c5a2ae32e22716` differs from live main HEAD; GitHub reports mergeable=true / mergeable_state=clean, but base freshness remains NOT VERIFIED. No rebase or merge occurred.

## 2. Exact engineering identities

- EAX branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`.
- Current PR #214 HEAD at this snapshot: `35f56c5d5f1aed86da75caba5a870f196de3ac7d`.
- PR #214: OPEN / DRAFT / NOT MERGED.
- PR base branch HEAD: `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- Exact code candidate: `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Active manifest v2.94 blob: `12d22d1599db6cccc9e421af8283077e46089e43`.
- Source pins on PR HEAD: 82/82 matched.
- AUDIT-017 finding register v0.2 blob: `bc84ee579bbe3ea7e2c9b20bb285031e729fd928`.
- General findings register v1.2 blob: `c2b934999e0e57623ce6163285bb3b694ca234ba`.
- Work package v0.7 blob: `6be051eb8787d58f2dab75f2b1f17b68fb4e36c7`.
- Oracle independence matrix v0.1 blob: `0e4dc063647f42b7775657674fc519294b18b480`.

## 3. Exact-SHA CI and artifact

- Preflight #411 / ID `50750970875` / Job `156607604794`: SUCCESS on exact code SHA `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Required PR Validation #98 / ID `50777873231` / Job `156696471169`: SUCCESS on PR HEAD `35f56c5d5f1aed86da75caba5a870f196de3ac7d`; merge revision `91639aec9ac7d194990f5735bd1c346feaf8e136`; Python 280/280 and registry 89/89.
- Earlier Required PR Validation #97 / ID `50776646583`: SUCCESS on merge revision `5a5796e`.
- F-022 dedicated adversarial verifier API tests: 31/31 on Run411.
- Structural preflight, Level-2 replay and Level-3 boundary: each 250/250 technical checks.
- Artifact #17416910051: 1,871,851 bytes, 829 ZIP entries, SHA-256 `623d2e41d920ba4298c84b3f6397d74a4755319e42137f9a837097fcad6fc75a`; downloaded and rehashed.
- Functional evidence hashes 250/250 and fixture hashes 250/250 match artifact bytes.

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

Parallel edges with distinct IDs, empty/large graphs and a dedicated DEP-01 malformed-adapter regression remain untested. Geometry-specific repeated-vertex semantics and normalization-collision tests are not applicable to this dependency-edge model/no-normalization path. Gate 5 remains PARTIAL.

The adapter reduces raw relation records to `id`, `source_node`, `target_node` before graph analysis. No complete original source record or persisted record readback is exposed. Therefore `execution_scope=GRAPH_PROJECTION_ONLY`, complete original-edge preservation is NOT_VERIFIED, DEP-01 overall decision is BLOCKED, and AUD-022-F-001 remains OPEN.

## 5. F-023 live governance

Ruleset `NAGAPLAS-MAIN-GOVERNANCE` ID `30025420` is active on EAX main. Required status check `NCVES required PR validation` (integration ID `15368`) and Last Push Approval are enabled. One PR approval, stale-approval dismissal and review-thread resolution are enabled. Deletion/non-fast-forward are blocked; bypass actors are empty; current identity cannot bypass.

Code Owner Review remains disabled; no CODEOWNERS file was found. Strict up-to-date checks are disabled. No effective negative enforcement test against main was executed. No settings were changed. F-023 remains PARTIAL / OPEN.

## 6. A–Z operational ledger — corrected baseline status

The earlier v0.6/v4.4 statement that the baseline snapshot was unavailable was inaccurate and is superseded here. The operational ledger contains the imported baseline provenance:
- private plugin release `0.3.25`, release ID `splugrel_6b26cf5026288191b3cd86f81dcf65f0`;
- imported source file `COMPLETION-STATUS.md`;
- embedded baseline checkpoint `0.3.8`;
- historical SHA-256 `385ee421a21d4751b2d7a1bc3e05c536b126e5413acfb629fe1f8d2317182474`, carried from prior evidence and not recomputed this turn.

The current operational file was read and reconciled against the canonical 306-item A–Z registry:
- 306 rows, 306 unique IDs, 306 canonical IDs;
- no missing, extra or duplicate IDs;
- exact wording mismatches: 0;
- current states: DONE 24; IMPLEMENTED_NOT_VERIFIED 2; BLOCKED 3; NOT_STARTED 277; NOT_APPLICABLE 0;
- H02 and H03 are present and BLOCKED, with append-only NOT_STARTED → BLOCKED transitions dated 2026-12-20;
- the current AUDIT-017 work mapping contains 148 unique canonical IDs;
- no A–Z state transition occurred in this remediation turn.

The original release snapshot bytes were not independently re-fetched/rehashed in this session. The imported baseline is available in the operational ledger; fresh source-file hash verification is not claimed.

## 7. Finding matrix

| Finding | Evidence | Current status |
|---|---|---|
| AUD-016-F-001 | REPORT-026 and INDEX/LATEST readback on Documents PR #12 branch | OPEN pending authorized merge and exact main readback |
| AUD-016-F-002 | Manifest v2.94 structured scope; Run411 and PR #98 SUCCESS | OPEN pending Independent Auditor reproduction/verdict |
| AUD-022-F-001 | Three real adapter-boundary adversarial tests; complete source-record output absent | OPEN / NOT_VERIFIED |
| F-023 | Required check and Last Push Approval enabled; Code Owner review disabled | PARTIAL / OPEN |
| Production Auditor trust root | No external key, registry or checkpoint provisioned | BLOCKED |
| Owner acceptance | No Owner acceptance event | NOT_GRANTED |

## 8. Required Independent Auditor actions

1. Independently retrieve exact code SHA `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`, manifest v2.94 and all 82 source pins.
2. Independently reproduce the producer-to-consumer execution-scope contract.
3. Independently author or reproduce a graph oracle without importing the production graph algorithm or reusing Engineering fixture generation; preserve raw inputs and outputs.
4. Challenge untested cases identified in the matrix only where the actual domain contract permits them.
5. Do not upgrade complete original-edge preservation without actual production source-record output or persisted readback.
6. Issue independent verdicts for AUD-016-F-001, AUD-016-F-002 and AUD-022-F-001. Engineering has not closed any of them.
7. Keep algorithmic distinction separate from data, execution, organizational, authority and cryptographic independence.

## 9. Final authority boundary

No protected main branch, ICM-001, PR merge, settings, secrets, credentials, signing keys, trust roots, releases or deployments were changed. NCVES Level 4 remains BLOCKED / NOT COMPLETE; NCVES is NOT ACCEPTED; Levels 5–8 remain deferred.
