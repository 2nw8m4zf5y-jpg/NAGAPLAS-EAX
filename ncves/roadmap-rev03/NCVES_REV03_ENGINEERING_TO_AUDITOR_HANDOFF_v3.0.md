# NAGAPLAS REV0.3 ENGINEERING → INDEPENDENT AUDITOR HANDOFF v3.0

**Created UTC:** 2026-12-20T07:52:12.563Z  
**Status:** ENGINEERING_VERIFIED · READY_FOR_INDEPENDENT_AUDIT · LEVEL4_NOT_ACCEPTED  
**Mission:** NCVES Level-4 completion, DEP-01 fail-closed integration and Level-3 boundary verification.

## 1. Owner sequence and scope

The Owner's required sequence is: finish Level 4, then Levels 5, 6 and 7, and only then resume Level 8. Level 8 architecture and roadmap remain preserved separately in the open Draft PR #216 and branch `engineering/ncves-level8-autonomous-contract-research-001`; this handoff does not authorize Level-8 execution. Do not start Level 5–8 work until Level 4 has passed its full independent and Owner acceptance gates.

This handoff requests independent review only. It does not claim NCVES or Level 4 completion.

## 2. Exact source identity

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Feature branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Exact engineering-tested source SHA: `318f0ac5081d65943c20fa3b4cf6fa493c1d37e6`
- Base branch: `engineering/ncves-audit015-f022-f023-level4-20261220`
- Integrated base SHA: `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`
- Reconciliation merge commit: `fd161d126446ffab1201f1b736cda86fa3397527`
- PR: #214, OPEN / DRAFT / NOT MERGED
- Active execution manifest: `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.66.json`
- Manifest Git blob SHA: `6348a014f984f16617f03455e5b3dc025b85a5dd`
- Frozen test register: `ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json`
- Frozen register blob SHA: `d741c5604ab8c32c03fa821eda8a22b6624bafe9`
- CI evidence record: `ncves/roadmap-rev03/NCVES_REV03_CI_EVIDENCE_RECORD_RUN333_v0.1.json` (blob `581658088f6b688cde9f2f887f862da6da17e300`)
- Findings register: `ncves/roadmap-rev03/NCVES_REV03_FINDINGS_CORRECTION_REGISTER_v0.7.json` (blob `f598179d832e843752bca757e3b845ab2d798dbf`)
- Level-4 progress ledger: `ncves/roadmap-rev03/NCVES_REV03_LEVEL4_PROGRESS_LEDGER_v0.5.json` (blob `d806ececeab28ebe3a420d040ba70d738944295e`)

## 3. Engineering changes

1. DEP-01 engineering reference oracle separates graph validity from authority acceptance.
2. A verified graph may return `graph_verdict=PASS`, while the overall decision remains `BLOCKED` if Owner authority is not authenticated.
3. Malformed graph inputs fail closed and do not produce missing-key exceptions.
4. Level-3 boundary verifier now validates this exact contract and rejects any promotion to independent verification.
5. Tests reject overall PASS without authority, graph failure, authority promotion, missing authority-gap declaration, missing common-mode risks, or claims of independent verification.
6. Manifest v2.66 preserves the authoritative v2.64 lineage and pins 72 exact blobs: 25 implementation, 17 regression-test, 30 execution-configuration.

## 4. Exact-SHA engineering evidence

- Preflight Run #333: ID `50597941828`, Job `156126151338`, SUCCESS on `318f0ac5081d65943c20fa3b4cf6fa493c1d37e6`.
- Required PR Validation Run #31: ID `50597945027`, Job `156126161936`, SUCCESS on `318f0ac5081d65943c20fa3b4cf6fa493c1d37e6`.
- Python regression: 245/245 PASS.
- Registry integration: 89/89 PASS.
- F-022 adversarial API: 31/31 PASS.
- Frozen cases: 250/250 PASS.
- Level-2 replay: 250/250 PASS.
- Level-3 boundary: 250/250 PASS.
- Source pins: 72/72 exact Git-tree matches.
- Artifact ID: `17354272408`; 829 files; 1,868,279 bytes.
- Downloaded ZIP SHA-256 and GitHub artifact digest: `c815696f231af093accb2a823bd5de7037eb6efed105287df0b0cc17a885e946`.
- Independent readback: 250/250 case-evidence hashes, 250/250 fixture hashes, 31/31 F-022 evidence hashes, and F-022 summary self-hash verified.

## 5. Acceptance boundary — explicitly not satisfied

The functional execution report classifies 85 SUT_EXECUTED, 17 CONTROL_OBSERVED and 148 SOURCE_CAPTURE_ONLY. The detailed disposition remains 84 EXECUTED_PENDING_INDEPENDENT_ORACLE, 17 CONTROL_OBSERVED_PENDING_ORACLE, 1 BLOCKED and 148 SOURCE_CAPTURE_ONLY.

- Independent semantic acceptance: 0/250.
- Independent locator semantic verdicts: 0/17.
- Protected Auditor trust root: `BLOCKED_NO_VERIFIABLE_TRUST_ROOT`.
- Auditor evidence records: 0.
- Independent oracle authored/executed/verified/verdict counts: 0.
- Owner acceptance: 0 / `NOT_GRANTED`.
- Production acceptance: `NOT_GRANTED`.

The Auditor-side note `ncves/отчет аудитора/NCVES_DEP01_INDEPENDENT_VERIFICATION.md` (blob `1fcc5a317fb182016b0de3b96ed7fc02dc989756`) reviews the graph-method/fixture identity but explicitly states that current SUT execution and independent SUT-vs-oracle comparison were NOT EXECUTED / NOT VERIFIED. It must not be treated as acceptance.

## 6. Findings and governance

- F-022: 31/31 engineering CI tests pass; independent Auditor retest pending; not closed.
- F-023: ruleset `NAGAPLAS-MAIN-GOVERNANCE`, ID `30025420`, is active but partial. It has deletion and non-fast-forward protections and a one-approval pull-request rule. Required status checks are absent; Code Owner review and last-push approval are disabled; bypass actors are empty; current user bypass is `never`. Classic branch-protection endpoint returned 403. No settings were changed.
- F-035: source-pin provenance drift corrected; v2.66 pins the actual required PR workflow blob; 72/72 verified.
- F-036: Level-3 decision-contract mismatch corrected; 250/250 boundary checks pass while overall DEP-01 authority remains BLOCKED.

## 7. Required independent Auditor work

The Auditor must independently retrieve the exact source SHA `318f0ac5081d65943c20fa3b4cf6fa493c1d37e6` from GitHub. Do not rely on this handoff, the Engineer's summaries, or generated claims as proof.

1. Re-fetch the feature branch, PR #214, base integration merge, manifest chain v2.64 → v2.65 → v2.66, frozen register, and all 72 source pins.
2. Independently inspect the DEP-01 oracle and Level-3 verifier. Confirm that graph PASS never becomes overall acceptance without authenticated Owner authority.
3. Independently execute the 245 Python regression tests, 89 registry integration tests, 31 F-022 adversarial tests, frozen 250-case checks, Level-2 replay and Level-3 boundary suite on the exact source SHA.
4. Independently retrieve artifact #17354272408 and verify its SHA-256, all 250 case-evidence hashes, all 250 fixture hashes, all 31 F-022 evidence hashes, and the summary self-hash.
5. Independently review the Level-3 report's zero independent-oracle counts, zero Owner acceptance, zero locator semantic verdicts and blocked trust-root status. Do not reinterpret a successful boundary check as semantic acceptance.
6. Independently inspect the live ruleset ID 30025420 and distinguish ruleset evidence from classic branch protection, whose endpoint was not readable by the current integration.
7. Review F-035 and F-036; identify any missed defect, missing test, incorrect claim or provenance gap. Assign stable IDs only for confirmed findings.
8. Return an evidence-backed Auditor report with exact SHA, paths, line ranges, test IDs, run IDs, artifact digests, pass/fail/blocked distinctions, residual risks and explicit acceptance decision.

## 8. Auditor restrictions

- Read-only by default. Do not modify source, workflows, branches, rulesets, permissions, secrets or evidence.
- Do not merge PR #214 or PR #211.
- Do not create Owner acceptance or provision trust credentials on the Owner's behalf.
- Do not claim independent acceptance from engineering-authored tests or shared fixtures.
- Preserve all historical failed runs and artifacts.
- If any source or artifact cannot be independently retrieved, mark it UNKNOWN/BLOCKED rather than infer.

## 9. Next sequence

Complete independent Level-4 review and Owner-controlled trust/governance prerequisites first. Only after Level 4 is formally accepted may work proceed to Level 5, then 6, then 7, and finally resume the preserved Level-8 program.
