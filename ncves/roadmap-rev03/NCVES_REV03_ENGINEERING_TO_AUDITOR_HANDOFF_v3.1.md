# NAGAPLAS REV0.3 ENGINEERING → INDEPENDENT AUDITOR HANDOFF v3.1

**Created UTC:** 2026-12-20T07:54:36.764Z  
**Status:** ENGINEERING_VERIFIED · READY_FOR_INDEPENDENT_AUDIT · LEVEL4_NOT_ACCEPTED  
**Mission:** NCVES Level-4 completion, DEP-01 fail-closed integration and Level-3 boundary verification.

## 1. Owner sequence

Finish Level 4 first, then Levels 5, 6 and 7, and only then resume Level 8. Level-8 architecture remains preserved separately in open Draft PR #216 and branch `engineering/ncves-level8-autonomous-contract-research-001`; this handoff does not authorize Level-8 execution.

## 2. Exact source identity

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Feature branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Exact engineering-tested source SHA: `318f0ac5081d65943c20fa3b4cf6fa493c1d37e6`
- Documentation checkpoint before this handoff: `c732cf666e5fa8fc10e0c20096e518c7ce5c176d`
- Base branch: `engineering/ncves-audit015-f022-f023-level4-20261220`
- Integrated base SHA: `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`
- Reconciliation merge commit: `fd161d126446ffab1201f1b736cda86fa3397527`
- PR #214: OPEN / DRAFT / NOT MERGED
- Active manifest v2.66 blob: `6348a014f984f16617f03455e5b3dc025b85a5dd`
- Frozen register blob: `d741c5604ab8c32c03fa821eda8a22b6624bafe9`
- Active CI evidence record v0.2 blob: `fdef93708d5ba7fb58a61d904022163e7d9541de`
- Superseded evidence record v0.1 blob: `581658088f6b688cde9f2f887f862da6da17e300` (preserved; do not use its five report-file hash literals)
- Findings register v0.8 blob: `5386e1d3a77eca2bd4c1c623eb2c79735456d6b6`
- Level-4 progress ledger v0.6 blob: `2429bcafb6153139cb4ce12d0a91d735f38601b0`

## 3. Engineering implementation and exact-SHA results

DEP-01 now distinguishes graph validity from authority acceptance: `graph_verdict=PASS` may coexist with overall `decision=BLOCKED` while Owner authority is unauthenticated. Level-3 boundary verification accepts this correct fail-closed behavior and rejects any promotion to independent verification.

On exact source SHA `318f0ac5081d65943c20fa3b4cf6fa493c1d37e6`:
- Preflight Run #333 / ID `50597941828` / Job `156126151338`: SUCCESS.
- Required PR Validation Run #31 / ID `50597945027` / Job `156126161936`: SUCCESS.
- Python regression 245/245; registry integration 89/89; F-022 31/31.
- Frozen cases 250/250; Level-2 replay 250/250; Level-3 boundary 250/250.
- Manifest pins 72/72 (25 implementation, 17 regression, 30 execution configuration).
- Artifact #17354272408: 829 files, 1,868,279 bytes, ZIP SHA-256 `c815696f231af093accb2a823bd5de7037eb6efed105287df0b0cc17a885e946`.

## 4. Corrected artifact hash readback — F-037

Evidence record v0.1 was found to contain five incorrect per-report hash literals. It is retained as historical evidence but superseded by v0.2. The actual report hashes recomputed directly from the downloaded artifact are:

- Preflight report: `e771bff9c193e5063e42544d321089952614296f0119d229b504cdc5cc92ac6d`
- Functional execution report: `e1a7e69e47238b8e5d72847669d913970f1089d0ed4227bbb98e6f5888a577b6`
- Level-2 replay report: `4a3b013fdb4d941a59f907fac07cba88b4469933ed1fbceeffd803bf78486471`
- Level-3 boundary report: `1ecbb9b2a401dcb2d1196c34843bd2c794e412a00ea89e4c4cedf4afb7e230ff`
- F-022 summary file: `f53a6a6de068b85784787da80b0d82a5dd478c819f6a72a09621ae7795d6b17c`

Independent container readback confirmed 250/250 case-evidence hashes, 250/250 fixture hashes, 31/31 F-022 evidence hashes and the F-022 summary self-hash `3d3b4d559d85d8b0fc7a256b70b3799bcf3baa95569c207de3a793c60390d3c2`. Artifact ZIP digest also matches GitHub metadata.

## 5. Acceptance boundary — NOT ACCEPTED

- Independent semantic acceptance: 0/250.
- Independent locator semantic verdicts: 0/17.
- Protected Auditor trust root: `BLOCKED_NO_VERIFIABLE_TRUST_ROOT`.
- Auditor evidence records: 0.
- Independent oracle authored/executed/verified/verdict counts: 0.
- Owner acceptance: 0 / `NOT_GRANTED`.
- Production acceptance: `NOT_GRANTED`.

The Auditor-side DEP-01 note (blob `1fcc5a317fb182016b0de3b96ed7fc02dc989756`) explicitly says current SUT execution and independent SUT-vs-oracle comparison were NOT EXECUTED / NOT VERIFIED.

## 6. Findings

- F-022: 31/31 engineering tests pass; independent Auditor retest pending.
- F-023: active but partial ruleset ID 30025420; required status checks absent, Code Owner review disabled, last-push approval disabled; classic branch-protection endpoint 403. No settings changed.
- F-035: source-pin provenance drift corrected; 72/72 pins verified.
- F-036: Level-3 graph-versus-authority decision contract corrected; boundary 250/250 pass.
- F-037: evidence-record report-hash transcription error corrected in v0.2; v0.1 retained and superseded.

## 7. Required independent Auditor work

Independently fetch exact source SHA `318f0ac5081d65943c20fa3b4cf6fa493c1d37e6`, PR #214, the v2.64→v2.65→v2.66 manifest chain, frozen register and all 72 source pins. Independently run the regression, registry, F-022, Level-2 and Level-3 suites. Retrieve artifact #17354272408 and verify its ZIP digest, five report hashes, 250 case-evidence hashes, 250 fixture hashes, 31 F-022 evidence hashes and summary self-hash. Review F-035–F-037, the fail-closed DEP-01 contract, F-023 live ruleset state, and the zero independent/Owner acceptance counters.

The Auditor must issue a read-only, evidence-backed report with exact SHA, paths and line ranges, test IDs, run IDs, artifact digests, PASS/FAIL/BLOCKED distinctions, residual risks and explicit acceptance decision. Do not rely on this handoff as proof.

## 8. Auditor restrictions

Read-only by default. Do not modify source, workflows, branches, rulesets, permissions, secrets or evidence. Do not merge PR #214 or PR #211. Do not provision trust credentials or create Owner acceptance. Do not treat engineering-authored tests or shared fixtures as independent semantic acceptance. Preserve all failed attempts and artifacts. Mark inaccessible evidence UNKNOWN/BLOCKED.

## 9. Next sequence

Complete independent Level-4 review and Owner-controlled trust/governance prerequisites. Only after Level 4 is formally accepted may work proceed to Level 5, then 6, then 7, and finally resume the preserved Level-8 program.
