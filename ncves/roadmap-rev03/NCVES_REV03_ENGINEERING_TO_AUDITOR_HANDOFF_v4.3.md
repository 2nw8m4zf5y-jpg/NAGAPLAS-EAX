# NAGAPLAS NCVES REV03 — ENGINEER TO INDEPENDENT AUDITOR HANDOFF v4.3

**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Created UTC:** 2026-12-21T09:50:00Z  
**Status:** ENGINEERING_EVIDENCE_PREPARED / AUDITOR_RETEST_PENDING / LEVEL4_BLOCKED  
**Predecessor:** `NCVES_REV03_ENGINEERING_TO_AUDITOR_HANDOFF_v4.2.md` (blob `b96555ed03e029baf2c8c806308ba9c9b40032ff`).

## 1. Exact source and publication identities

- Independent audit: `NCVES-AUDIT-017`.
- Exact source report path: `ncves отчеты/аудитор-для-инженера/reports/20261221T065837Z-017_NCVES_REPORT_024_INDEPENDENT_REVIEW.md`.
- Correct Auditor report Git blob SHA: `ccc6a257fca5191059a543448dffb8ca5bf20835`.
- Erroneous SHA preserved in REPORT-025 and register v0.1: `ccc6a257a8d7e9fbd10d4b8e4a0f1fce4e1b5b13`.
- Corrective Engineer report: `NCVES-REPORT-026`, blob `4a17c56cbc544fced143f0949e964fbc19bc81a2`, Documents creation commit `f658cdf586b8cb1dd7dd3f583e22a3643b6f78af`.
- Documents INDEX blob: `46ace7566090eb2c453be7cd8e7d6254d409d815`.
- Documents LATEST blob: `a8c770331cc145297724b79dda7ddf27297fe847`.
- Documents pointer metadata commit and branch HEAD: `5b5bbc3c40b1554608f7ffe4cc8ce3efe6405dac`.
- Documents PR #12: OPEN / DRAFT / NOT MERGED. Documents main HEAD `e7d4cafd95c05fb92c5e0a0e0fd8913ccf53e4c6`; main LATEST still points to REPORT-022. PR API last-reported base SHA `5d5fbbc14e29de1a42ccd64293c5a2ae32e22716` differs from live main HEAD; no rebase/merge was performed, and merge readiness is not claimed.

## 2. Engineering repository state

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`.
- Main HEAD: `65627f204275f984e2b133f7a7e912062b7a4a4c`.
- Feature branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`.
- PR #214: OPEN / DRAFT / NOT MERGED.
- PR base branch: `engineering/ncves-audit015-f022-f023-level4-20261220`, HEAD `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- PR head before this successor record: `8eaf988c41cc0cc2b5d4d2a020eabab6c30b91d0`.
- Exact tested code candidate: `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Manifest v2.94 blob: `12d22d1599db6cccc9e421af8283077e46089e43`.
- Master Test Register v0.3.2 blob: `d741c5604ab8c32c03fa821eda8a22b6624bafe9`, unchanged.
- Audit-017 remediation register successor v0.2: `ncves/roadmap-rev03/records/NCVES_REV03_AUDIT017_FINDING_REMEDIATION_REGISTER_v0.2.json`, blob `bc84ee579bbe3ea7e2c9b20bb285031e729fd928`.
- General findings register successor v1.2: `ncves/roadmap-rev03/records/NCVES_REV03_FINDINGS_CORRECTION_REGISTER_v1.2.json`, blob `c2b934999e0e57623ce6163285bb3b694ca234ba`.
- Work package v0.5: `ncves/roadmap-rev03/NCVES-L4-SUPREME-REMEDIATION-002_WORK_PACKAGE_v0.5.md`, blob `7417a4d05f77d8539fd516045ab769abffb7ee26`.

## 3. DEP-01 scope enforcement

The DEP-01 binding has structured `execution_scope=GRAPH_PROJECTION_ONLY`. Runner, manifest validation, replay and Level-3 boundary consumers reject missing/unsupported/contradictory scope and do not infer scope from free text. The exact candidate's source pins were rechecked 82/82 against the live branch tree.

### Exact-SHA CI

- Preflight #411 / ID `50750970875` / Job `156607604794`: SUCCESS on `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Required PR Validation #94 / ID `50750977288` / Job `156607624458`: SUCCESS; merge commit `a1090b639745485fbda2b2830bd2caa8e0165fac`.
- Python regression 280/280; registry integration 89/89; F-022 adversarial tests 31/31.
- Structural preflight 250/250; Level-2 250/250; Level-3 250/250.
- Artifact #17416910051, 1,871,851 bytes, 829 entries, SHA-256 `623d2e41d920ba4298c84b3f6397d74a4755319e42137f9a837097fcad6fc75a`.
- Downloaded ZIP SHA recomputed and matched. Functional evidence 250/250 and fixture hashes 250/250 matched the downloaded bytes.

### SUT boundary

The non-mocked production graph-boundary tests for dropped input edge, reversed edge direction and duplicate edge identity passed. The seeded randomized differential test passed 120 graphs. Test-double corruption tests that patch imported functions are not counted as production SUT execution.

The adapter reduces source edges to `id`, `source_node`, and `target_node` before graph analysis. The SUT exposes SCC and cyclic-edge projections, not complete source records or a persistence readback. Therefore `complete_original_edge_preservation=NOT_VERIFIED`. Graph projection PASS is not semantic acceptance.

## 4. Current F-023 readback

Live ruleset ID `30025420` is active on EAX main. Required status check `NCVES required PR validation` (integration ID `15368`) and Last Push Approval are enabled. One PR approval, stale-approval dismissal and review-thread resolution are enabled. Deletion/non-fast-forward are blocked; bypass actors are empty; current identity cannot bypass.

Code Owner Review remains disabled; no CODEOWNERS file was found. Strict required-check freshness is disabled. No effective negative merge-protection test against main was executed. No settings were changed. F-023 remains PARTIAL / OPEN.

## 5. Finding matrix

| Finding | Engineering evidence | Current status |
|---|---|---|
| AUD-016-F-001 | REPORT-026, INDEX and LATEST read back on Documents PR #12 branch | OPEN until authorized merge and Documents main readback |
| AUD-016-F-002 | Manifest v2.94 structured scope; Run411 and PR94 SUCCESS | OPEN pending Independent Auditor reproduction/verdict |
| AUD-022-F-001 | 3 real SUT adversarial tests + 120 differential graphs; no complete record API | OPEN / original-edge preservation NOT_VERIFIED |
| F-023 | Required status check and Last Push Approval enabled; Code Owner review disabled | PARTIAL / OPEN |
| Production Auditor trust root | No external key, registry, or checkpoint provisioned | BLOCKED |
| Owner acceptance | No Owner acceptance event | NOT_GRANTED |

## 6. Required Independent Auditor actions

1. Re-fetch exact code SHA `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`, manifest v2.94 and all 82 source pins independently.
2. Reproduce the structured execution-scope contract across manifest validation, runner, evidence, Level-2 replay, Level-3 boundary and report output.
3. Independently inspect the three non-mocked SUT-boundary tests and randomized differential oracle; distinguish test-double tests from real production graph calls.
4. Challenge the graph-projection/original-record boundary. Do not upgrade original-edge preservation from NOT_VERIFIED without a real production record output or persisted readback.
5. Independently issue finding verdicts for AUD-016-F-001, AUD-016-F-002 and AUD-022-F-001. Engineering has not closed any of them.
6. Keep organizational independence, Owner authority, production trust-root and external-registry limitations separate from algorithmic oracle independence.

## 7. A–Z and authority

The operational A–Z file has 306 rows and maps 148 materially affected canonical items. The authoritative release 0.3.25 baseline snapshot/hash is unavailable; historical states are not reconstructed. No A–Z state transition or acceptance is claimed.

No protected main branch, ICM-001, PR merge, settings, secrets, credentials, signing keys, trust roots, release or deployment were changed. NCVES Level 4 remains BLOCKED / NOT COMPLETE; NCVES is NOT ACCEPTED; Levels 5–8 remain deferred.
