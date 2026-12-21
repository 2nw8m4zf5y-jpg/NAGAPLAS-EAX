# NCVES-L4-SUPREME-REMEDIATION-002 — Work Package v0.6

**Updated UTC:** 2026-12-21T10:15:00Z  
**Status:** ENGINEERING_EVIDENCE_VERIFIED / ADVERSARIAL_COVERAGE_PARTIAL / INDEPENDENT_AUDIT_PENDING / LEVEL4_BLOCKED  
**Mission:** `NCVES-L4-AUDIT017-FULL-REMEDIATION-001`  
**Predecessor:** `NCVES-L4-SUPREME-REMEDIATION-002_WORK_PACKAGE_v0.5.md` (blob `7417a4d05f77d8539fd516045ab769abffb7ee26`).

## 1. Current live state

- EAX feature branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`.
- Current EAX PR #214 HEAD: `278aa38a31ed6155bcb47f3ed44b8991a3345506`; PR OPEN / DRAFT / NOT MERGED.
- Exact code candidate tested by Preflight #411: `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Manifest v2.94 blob: `12d22d1599db6cccc9e421af8283077e46089e43`.
- Source pins against current PR HEAD: 82/82.
- PR #214 base branch HEAD: `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- Documents PR #12 HEAD: `5b5bbc3c40b1554608f7ffe4cc8ce3efe6405dac`; OPEN / DRAFT / NOT MERGED.
- Documents main HEAD: `e7d4cafd95c05fb92c5e0a0e0fd8913ccf53e4c6`; Documents main LATEST still points to REPORT-022.
- Documents PR #12 API last-reported base SHA `5d5fbbc14e29de1a42ccd64293c5a2ae32e22716` differs from live main HEAD; base freshness is NOT VERIFIED. No rebase or merge was performed.

## 2. Exact-SHA CI

- Preflight #411 / `50750970875` / Job `156607604794`: SUCCESS on code SHA `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`.
- Required PR Validation #97 / `50776646583` / Job `156692333432`: SUCCESS on PR head `278aa38a31ed6155bcb47f3ed44b8991a3345506`; merge revision `5a5796e`; Python 280/280, registry 89/89.
- Required PR Validation #94 / `50750977288`: SUCCESS on earlier merge revision `a1090b639745485fbda2b2830bd2caa8e0165fac`.
- F-022 dedicated verifier API tests: 31/31 on Run411.
- Preflight, Level-2 and Level-3: each 250/250 technical checks.
- Artifact #17416910051: SHA-256 `623d2e41d920ba4298c84b3f6397d74a4755319e42137f9a837097fcad6fc75a`, 829 ZIP entries; downloaded and rehashed.
- Evidence hashes 250/250; fixture hashes 250/250.

## 3. Oracle independence and adversarial coverage

The new `NCVES_REV03_DEP01_ORACLE_INDEPENDENCE_MATRIX_v0.1.md` (blob `0e4dc063647f42b7775657674fc519294b18b480`) is the authoritative engineering coverage analysis for this handoff.

Key result:
- SUT uses Tarjan SCC.
- Engineering reference oracle uses pairwise reachability equivalence classes and does not call the production SCC implementation.
- Algorithmic and implementation distinction are achieved.
- Data, execution, organizational, authority, cryptographic and reporting independence are NOT achieved.
- The oracle shares the frozen fixture and owner-decision content, is Engineering-authored, and runs in the same CI environment; it is not an independent Auditor oracle.
- The frozen Master Test Register v0.3.2 remains unchanged and still says NOT EXECUTED / NOT OBSERVED / NOT VERIFIED for independent verification.
- Three non-mocked adapter-boundary regressions passed: dropped input edge, reversed direction, duplicate edge ID.
- The 120 seeded graph differential test covers 90/120 self-loop graphs, 52/120 weakly disconnected graphs and 102/120 directed-cycle graphs. It uses five nodes and is graph-algorithm testing, not 120 full adapter executions.
- Parallel edges with distinct IDs, empty graphs, large graphs and a dedicated DEP-01 malformed-adapter/partial-execution regression are not covered. Geometry-specific repeated-vertex semantics and normalization-collision tests are not applicable to this dependency-edge model/no-normalization path.
- Full original-edge preservation remains NOT_VERIFIED because the adapter projects raw source records to ID/source/target before the SUT call.

**Gate 5 — ADVERSARIAL SUT TESTING: PARTIAL.** The tested projection boundary has real adversarial coverage, but the full requested case matrix and original-record preservation are not established.

## 4. Current findings

| Finding | Engineering status | Closure dependency |
|---|---|---|
| AUD-016-F-001 | OPEN | Owner-authorized merge of Documents PR #12 and exact main INDEX/LATEST readback |
| AUD-016-F-002 | Engineering correction verified; OPEN | Independent Auditor must reproduce manifest v2.94 scope enforcement and issue verdict |
| AUD-022-F-001 | OPEN / NOT_VERIFIED | Complete original source record must be exposed/persisted by the production SUT, or Owner-authorized normative change |
| F-023 | PARTIAL / OPEN | Code Owner Review remains disabled; no CODEOWNERS file; negative main enforcement test not executed |
| Production Auditor trust root | BLOCKED | No externally provisioned key, external registry or independent checkpoint |
| Owner acceptance | NOT_GRANTED | Separate Owner decision required |

## 5. A–Z completion

The operational A–Z file has 306 rows and maps 148 materially affected items. The authoritative release 0.3.25 baseline state snapshot/hash is unavailable; historical states are not reconstructed. No A–Z state transition or acceptance is claimed.

## 6. Final engineering disposition

- DEP-01 execution scope remains `GRAPH_PROJECTION_ONLY`.
- Graph projection checks pass; semantic acceptance remains 0/250.
- Locator semantic support remains 0/17.
- Complete original-edge preservation remains NOT_VERIFIED.
- Independent Auditor verdicts remain pending.
- NCVES Level 4 remains BLOCKED / NOT COMPLETE. NCVES is NOT ACCEPTED. Levels 5–8 remain deferred.
- No main branch, ICM-001, PR merge, repository settings, secrets, keys, trust roots, releases or deployments were changed.
