# NCVES Rev0.3 — Engineering-to-Auditor Handoff v6.3

**Status:** ENGINEERING PRE-AUDIT PIPELINE PASS ON EXACT CHECKOUT SHA / LEVEL 4 OVERALL NOT COMPLETE  
**Mission:** `NCVES-L4-250-INDIVIDUAL-COMPLETION-001`  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Exact Run #454 checkout SHA:** `c942dcadfafe4327556602abf0ae15fcaf0373b9`  
**SUT implementation source baseline:** `bcb50c93f5d592cfdffeabaedf3e912e7a04e01e`  
**PR:** #214 OPEN / DRAFT / NOT MERGED  
**Frozen register:** v0.3.2, 250 unique Test IDs; no Function ID field exists.  
**Active manifest:** v4.10, blob `83eedac973a7c19a38ee864ccc40294a6fa461fa`.  
**Individual row-level baseline:** v0.3.1, blob `ae15d78d2d56d011b673a9ffd65173130e3161d5` (Run #448 snapshot; retained unchanged).  
**Current Run #454 evidence record:** `ncves/roadmap-rev03/records/NCVES_REV03_CI_EVIDENCE_RECORD_RUN454_v0.1.json`, blob `1fbe36e6a86185ecd0022733d0cff12b95df96ff`.

## 1. Exact-SHA validation

- Automated Source Preflight Run #454 / `50870079317` / Job `157014323516`: SUCCESS on exact checkout SHA `c942dcadfafe4327556602abf0ae15fcaf0373b9`.
- Required PR Validation #156 / `50870092295` / Job `157014367062`: SUCCESS for PR head `c942dcadfafe4327556602abf0ae15fcaf0373b9`; actual checkout was synthetic merge SHA `ec3f26578ad059c9118429248547df0b736e7deb` (head c942dcad... into base 7c1ddf3...).
- Python regression: **302/302 PASS**.
- Registry integration: **89/89 PASS**.
- F-022 adversarial API tests: **31/31 PASS**.
- Preflight: **250/250 PASS**.
- Level-2 replay: **250/250 PASS**.
- Level-3 boundary: **250/250 PASS**.
- Source pins: **85/85 VERIFIED** (26 implementation, 19 regression-test, 40 execution-configuration entries).
- Artifact #17468436348: 829 entries, 1,872,651 bytes; independently recomputed ZIP SHA-256 matches GitHub: `c67e6a468343c4f178cf3a40fdda740658ce8c8a925bd0317e9ec72533641708`.

## 2. Source and branch provenance

The SUT implementation source baseline remains `bcb50c93f5d592cfdffeabaedf3e912e7a04e01e`. Comparing bcb50c... to c935410... showed only the two intermediate individual-baseline JSON files were added. Comparing c935410... to c942dca... showed workflow, manifest, documentation/evidence and regression-test changes; no `ncves/engine/**` or `ncves/roadmap-rev03/adapters/**` implementation source changed. The updated regression suite and execution configuration were rerun on c942... by Run #454.

Do not conflate:
- SUT implementation source baseline: `bcb50c...`;
- exact Run #454 checkout: `c942dca...`;
- PR head: `c942dca...`;
- PR Validation #156 synthetic merge checkout: `ec3f265...`;
- artifact SHA-256: `c67e6a...`.

## 3. Individual 250-case classification

The frozen register contains **250 unique Test IDs**, not 250 distinct Function IDs. It has no `function_id` field. No Function IDs are invented.

| Execution class / disposition | Count | Interpretation |
|---|---:|---|
| SUT_EXECUTED class | 85 | 84 real SUT observations plus one blocked DEP-01 case |
| EXECUTED_PENDING_INDEPENDENT_ORACLE | 84 | Actual SUT observations awaiting an independent Auditor oracle |
| CONTROL_OBSERVED | 17 | Adversarial locator/control observations; not semantic acceptance |
| SOURCE_CAPTURE_ONLY | 148 | 138 NCGS obligation cases and 10 NCGS principle cases; no SUT execution |
| BLOCKED | 1 | DEP-01 overall decision |
| Independent Auditor verdicts | 0/250 | None issued |
| ENGINEERING_COMPLETE | 0/250 | None claimed |
| AUDIT_VERIFIED | 0/250 | None claimed |
| OWNER_ACCEPTED | 0/250 | No Owner acceptance |

The 148 source-only cases are intentionally classified as source capture and structural engineering analysis. The obligation adapter verifies exact pinned source bytes, candidate identity and structural analysis, while explicitly declining to determine normative semantics. The principle adapter verifies exact source and coverage-target structure, while explicitly declining to establish semantic conformance. Their pass oracle requires independent review. Reclassifying these as SUT_EXECUTED would be false.

The 17 control observations comprise source-locator integrity and bounded synthetic control observations. All 17 locator claims have content integrity checked, but independent semantic support remains 0/17.

## 4. Run #454 artifact and per-case integrity

- Artifact ID: `17468436348`.
- Artifact entries: 829.
- Artifact bytes: 1,872,651.
- ZIP SHA-256: `c67e6a468343c4f178cf3a40fdda740658ce8c8a925bd0317e9ec72533641708`.
- Functional report SHA-256: `2c44fa68b6dc898dc8f9397d75929f86232adaef5125de5842fcd2284ec682dd`.
- Level-2 report SHA-256: `3727ddb2193b585ad4300d476f0491fa582a859333a4f778c0de22f57c3b3f1d`.
- Level-3 report SHA-256: `19cc621a063a09c356ad5b98bf0171217b41ba343c795f4dd7993d256010a3a0`.
- Auditor review packet SHA-256: `5f7d4e03e34fa2b6282ef3a96898ae7ee3088772685dae9b5acfca397fc91caf`.
- Locator semantic review SHA-256: `e5ee3f7be26dae33a36d76841fe921aa74d5d3dce8b9b8b7ccf7d7801b7f4ef8`.
- Fixture authority manifest SHA-256: `4e978ddac2f16cf195a57d904ccba37105f987bb58826ee75ef808d60c328218`.

Downloaded artifact inspection independently confirmed:
- 250/250 case evidence files present and SHA-256 matched.
- 250/250 fixture files present and SHA-256 matched.
- Missing files: 0.
- Hash mismatches: 0.

The artifact and its per-case hashes prove byte integrity and read-back, not semantic correctness.

## 5. Latest engineering pipeline results

Run #454 generated 250 fixture payloads; 0 concrete payloads are missing and 0 are invalid. The 82 frozen template references were resolved into concrete source-pinned scenario bundles.

Level-2 reports 250/250 replay cases, 0 failures, and 0 independent acceptance. Level-3 reports 250/250 boundary cases, 85/85 source pins verified, 20 mapped regression-method results, 17 control safe-state observations, and 148 source structural analyses. It reports 1 Engineering reference oracle, 0 independent Auditor-authored/executed/verified oracles, 0 independent verdicts, and 0 Owner acceptance.

The `PASS` values apply to the engineering preflight, replay and boundary checks only. They are not 250 semantic PASS verdicts.

## 6. Findings, trust and acceptance blockers

- `AUD-019-F-001`: Engineering correction is present in immutable NCVES-REPORT-029, which separately identifies the exact Preflight #448 candidate SHA and PR Validation #145 synthetic merge SHA. Independent Auditor re-verification is pending.
- `AUD-016-F-001`: Documents main Engineer-to-Auditor LATEST still points to REPORT-022. REPORT-029 is on an OPEN/DRAFT Documents PR #14 branch. No merge or main read-back was performed.
- `AUD-018-F-001`: Corrected v2.99 manifest provenance is present in REPORT-028; canonical main publication remains pending.
- `AUD-018-F-002` / `AUD-022-F-001`: DEP-01 engineering provenance is verified at the transient function-return boundary. Durable persistence/reload remains NOT TESTED; external Owner authority is not authenticated.
- Auditor trust model: `BLOCKED_NO_VERIFIABLE_TRUST_ROOT`.
- Auditor evidence registry: not provisioned as a separately controlled external registry.
- Independent Auditor-authored oracles: 0/250.
- Independent Auditor-executed oracles: 0/250.
- Independent Auditor-verified oracles: 0/250.
- Independent verdicts: 0/250.
- Locator independent semantic verdicts: 0/17.
- Owner acceptance: 0.

No private key, trust root, external registry, credential, repository setting, protected control, release, deployment, protected branch, or main branch was created or changed.

## 7. Required next action

The next decisive step is an actual independent Auditor pass over the 250 case packet, with a separate Auditor principal, independently authored/executed oracles, exact source and artifact read-back, and durable evidence custody. The trust root and separate registry must be provisioned under Auditor/Owner control; Engineering must not manufacture them or impersonate the Auditor.

The Auditor should:
1. Reproduce the 84 SUT observations with independent oracles.
2. Independently review all 17 control/locator cases and issue or withhold semantic dispositions.
3. Review all 138 NCGS obligation atomization candidates and 10 NCGS principles in context; preserve ambiguity and do not infer missing actors/applicability.
4. Reassess DEP-01 authority and persistence applicability; no durable persistence claim is made.
5. Issue case-specific verdicts and signed evidence only after the external trust boundary is verifiable.

**Final status: NCVES Level 4 remains BLOCKED / NOT COMPLETE. Overall NCVES remains NOT ACCEPTED.**

No protected/default branch was modified or merged.
