# NCVES-L4-SUPREME-REMEDIATION-002 — Work Package v0.5

**Updated UTC:** 2026-12-21T09:50:00Z  
**Status:** ENGINEERING_EVIDENCE_VERIFIED / INDEPENDENT_AUDIT_PENDING / LEVEL4_BLOCKED  
**Mission:** NCVES-L4-AUDIT017-FULL-REMEDIATION-001  
**Predecessor:** `NCVES-L4-SUPREME-REMEDIATION-002_WORK_PACKAGE_v0.4.md` (blob `a26c243ef58eb6c66ebae75dbf027bcbcfc33b47`; its internal title still says v0.3 and its state snapshot is stale). The predecessor remains unchanged.

## 1. Live execution baseline

### NAGAPLAS-EAX

- `main` HEAD: `65627f204275f984e2b133f7a7e912062b7a4a4c`.
- Engineering branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`.
- Branch HEAD before this documentation successor: `8eaf988c41cc0cc2b5d4d2a020eabab6c30b91d0`.
- PR #214: OPEN / DRAFT / NOT MERGED.
- PR base: `engineering/ncves-audit015-f022-f023-level4-20261220`, HEAD `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- Exact code candidate: `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Active manifest v2.94, blob `12d22d1599db6cccc9e421af8283077e46089e43`.

### Documents

- `main` HEAD: `e7d4cafd95c05fb92c5e0a0e0fd8913ccf53e4c6`.
- Engineer branch: `engineer/ncves-level4-remediation-002-20261220`.
- Branch HEAD after REPORT-026 and pointer readback: `5b5bbc3c40b1554608f7ffe4cc8ce3efe6405dac`.
- PR #12: OPEN / DRAFT / NOT MERGED.
- PR API last-reported base SHA: `5d5fbbc14e29de1a42ccd64293c5a2ae32e22716`, while live Documents main HEAD is `e7d4cafd95c05fb92c5e0a0e0fd8913ccf53e4c6`. Treat PR base freshness as NOT VERIFIED; no rebase, retarget, or merge was performed.
- REPORT-026 blob: `4a17c56cbc544fced143f0949e964fbc19bc81a2`; report commit `f658cdf586b8cb1dd7dd3f583e22a3643b6f78af`; INDEX blob `46ace7566090eb2c453be7cd8e7d6254d409d815`; LATEST blob `a8c770331cc145297724b79dda7ddf27297fe847`; metadata commit `5b5bbc3c40b1554608f7ffe4cc8ce3efe6405dac`.

## 2. Work-unit status

| ID | Work | Status |
|---|---|---|
| WP-01 | Recover EAX workstream, inspect live branches/PRs, read AUDIT-017 and source baselines | VERIFIED |
| WP-02 | Structured DEP-01 execution-scope contract in manifest v2.94 and producer-to-consumer enforcement | ENGINEERING_VERIFIED_RUN411_PR94; AUDITOR_PENDING |
| WP-03 | Original-edge record preservation at the production SUT boundary | BLOCKED / NOT_VERIFIED; graph projection only |
| WP-04 | Exact-SHA CI, artifact download, digest and evidence/fixture hash readback | VERIFIED |
| WP-05 | Documents report bridge and metadata correction | REPORT-026, INDEX and LATEST read back on PR #12 branch; main publication pending |
| WP-06 | Defect registers, handoff and changelog synchronization | SUCCESSOR RECORDS PREPARED ON EAX FEATURE BRANCH |
| WP-07 | A–Z completion mapping | 148 canonical items mapped; zero new state transitions; canonical baseline snapshot unavailable |
| WP-08 | F-023 governance | PARTIAL; required status check and Last Push Approval enabled; Code Owner Review disabled |
| WP-09 | Independent Auditor handoff | PREPARED; Auditor has not executed |
| WP-10 | Human authority and Level-4 acceptance | BLOCKED; no merge, independent acceptance or Owner acceptance |

## 3. Exact-SHA engineering evidence

Preflight Run #411 / ID `50750970875` / Job `156607604794`: SUCCESS on exact code SHA `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.

Required PR Validation #94 / ID `50750977288` / Job `156607624458`: SUCCESS; PR head SHA `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`; merge commit `a1090b639745485fbda2b2830bd2caa8e0165fac`.

- Python regression: 280/280.
- Registry integration: 89/89.
- F-022 adversarial verifier API tests: 31/31.
- Structural preflight: 250/250.
- Level-2 replay: 250/250.
- Level-3 boundary: 250/250.
- Source pins: 82/82 (26 implementation, 17 regression, 39 execution configuration).
- Artifact #17416910051: 1,871,851 bytes; 829 ZIP entries; SHA-256 `623d2e41d920ba4298c84b3f6397d74a4755319e42137f9a837097fcad6fc75a`, downloaded and independently rehashed.
- Functional evidence: 250/250 hashes match; fixture files: 250/250 hashes match.

The three non-mocked DEP-01 input-boundary regressions passed: dropped input edge, reversed edge direction and duplicate edge identity. A deterministic randomized differential test passed for 120 graphs with seed `20261221`. Tests that patch imported graph functions are test-double corruption tests and are not represented as production SUT executions.

## 4. DEP-01 preservation boundary

The production adapter reduces source edges to `id`, `source_node`, and `target_node` before graph analysis. The graph engine exposes SCC and cyclic-edge projections; no complete source-edge record or persisted record readback is exposed in the inspected production path. Therefore:

- `execution_scope=GRAPH_PROJECTION_ONLY`;
- graph verdict: PASS for the tested projection;
- overall decision: BLOCKED;
- complete original-edge preservation: NOT_VERIFIED;
- owner authority authentication: false.

The frozen Master Test Register v0.3.2 and its DEP-01 requirement remain unchanged. No source-edge preservation capability was invented and no requirement was weakened.

## 5. F-023 live governance

Ruleset `NAGAPLAS-MAIN-GOVERNANCE` ID `30025420` is active on EAX main:

- required PR approval: 1;
- stale approvals dismissed on push: yes;
- Last Push Approval: enabled;
- review-thread resolution: enabled;
- required status check: `NCVES required PR validation`, integration ID `15368`;
- deletion and non-fast-forward blocked;
- bypass actors: none; connected identity cannot bypass;
- Code Owner Review: disabled;
- no `CODEOWNERS` file found;
- strict up-to-date check: disabled;
- effective negative test against main: not executed.

No settings were changed. F-023 remains PARTIAL / OPEN.

## 6. Finding disposition

| Finding | Current engineering disposition | Status |
|---|---|---|
| AUD-016-F-001 | REPORT-026 is on Documents PR #12 branch; main still points to REPORT-022 | OPEN pending authorized merge and main readback |
| AUD-016-F-002 | Structured execution scope enforced and exact-SHA CI passed | OPEN pending independent Auditor verdict |
| AUD-022-F-001 | Graph projections verified; complete original-edge record preservation absent | OPEN / NOT_VERIFIED |
| F-023 | Required check and Last Push Approval enabled; Code Owner review disabled | PARTIAL / OPEN |
| Production Auditor trust root | No externally provisioned key, registry or checkpoint | BLOCKED |
| Owner acceptance | No Owner acceptance event | NOT_GRANTED |

## 7. A–Z and acceptance boundary

The operational ledger contains 306 rows and maps 148 materially affected canonical items. The authoritative release 0.3.25 baseline snapshot/hash is unavailable; historical states are not reconstructed. Imported counts remain imported only. No A–Z state transition or acceptance is claimed.

**NCVES Level 4 remains BLOCKED / NOT COMPLETE. NCVES is NOT ACCEPTED.** Independent semantic acceptance remains 0/250; locator support 0/17; Owner acceptance is not granted. Levels 5–8 remain deferred.

## 8. Safety and authority

No protected `main`, ICM-001, PR merge, repository settings, rulesets, permissions, secrets, credentials, signing keys, trust roots, releases or deployments were changed. The Independent Auditor remains the only actor that can issue an independent finding verdict. Owner merge and acceptance authority remain separate.
