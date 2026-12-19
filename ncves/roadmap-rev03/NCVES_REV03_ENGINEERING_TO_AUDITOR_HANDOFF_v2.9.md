# NAGAPLAS NCVES Rev0.3 — Engineering-to-Independent-Auditor Handoff v2.9

**Status:** READY FOR READ-ONLY INDEPENDENT REVIEW / NOT AUDITOR ACCEPTANCE  
**Supersedes:** v2.8; preserves all prior evidence, limitations and failed-review history.  
**Mission:** NCVES Rev0.3, CASE 001 / PH-00 continuation  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Engineering branch:** `engineering/ncves-ph00-runner-fix-20261219`  
**Current branch HEAD at this handoff snapshot:** `607dc9adde4cd89aba8823bcbfd7aaf7c6ba0afa`  
**PR:** #165, OPEN / DRAFT / NOT MERGED; current head `607dc9adde4cd89aba8823bcbfd7aaf7c6ba0afa`  
**Functional runner:** v0.3.3, implementation SHA `10ab8769e3e79b4e69ce3fc79a3485098e27db35`; Run #211 SUCCESS  
**Latest NCVES preflight:** Run #214 SUCCESS on oracle-candidate SHA `b424aec80a7252de3115739cfa2b88c14ea44f1f`; 81/81 regression, 89/89 registry integration, 6/6 AC-001 differential tests, 250/250 structural preflight  
**Latest GigaChat bridge validation:** Run #161 SUCCESS on `60806b1cec002ff764fd7c6e0d4e368270887dec`; 317/317 bridge tests  
**Evidence artifacts:** Run #211 artifact ID `17296179965`, SHA-256 `a394ef5ef3ed778e45713a984bf1892c2ed7e401a7024be01f43224f532a210a`; Run #214 artifact ID `17299383140`, SHA-256 `6335eacbe9d082419ebe914394cba631ae1e5c26d29dbf4608b272a1d8b08733`.

## 1. Auditor authority and scope

This handoff requests an independent, skeptical, read-only audit. Engineering reports are evidence to challenge, not an oracle and not an independent verdict.

- Do not modify repositories, branches, commits, pull requests, canonical contracts, frozen registers, owner decisions, publication state or external systems.
- Do not merge PR #165.
- Do not activate Normative Mode or declare PH-00/NCVES complete.
- Do not treat source capture, fixture materialization, control observation, structural preflight, or an Engineering-authored oracle as independent functional PASS.
- Preserve the exact frozen baseline and all prior failure evidence.
- Every conclusion must be classified VERIFIED, REPORTED, INFERRED or UNKNOWN and cite an exact source/artifact.

## 2. Immutable and candidate baselines

| Artifact | Exact identity | Status |
|---|---|---|
| Frozen Master Test Register v0.3.2 | `ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json`, blob `d741c5604ab8c32c03fa821eda8a22b6624bafe9` | FROZEN / unchanged |
| Source Snapshot Manifest v0.2 | blob `caeb6f83adff153a13f049e79f8da8d08ccb73f8` | unchanged |
| Execution Adapter Manifest v2.12 | blob `2bc5c2ebbe81dd1ef1741752c85be60ca1f97e60` | 250 case records, 49 source pins |
| Successor candidate v0.3.3 | blob `5cb356aa93939894d829425c95def3b34e366053` | DRAFT / NOT APPROVED / NOT FROZEN |
| Owner Decision Record 003 | blob `73a920f2729572bf9a59a829b7b83ae72703a522` | scoped decisions only |
| Finding source restoration addendum v0.1 | blob `baf2c481eae7b55a75449cc095d2a36d7bab065b` | successor traceability evidence |

The frozen v0.3.2 register and canonical Documents contracts were not modified. The v0.3.3 successor candidate is not frozen and must not be treated as normative.

## 3. Exact CI and source-provenance evidence

Run #193 was executed on the exact implementation SHA `9a79a8c71dd9a5cb368c633c1d00e13ab30b3dee`.

- Runner job: `155496312112`.
- Hosted runner: `GitHub Actions 1000003625`.
- Label: `ubuntu-latest`.
- Regression suite: **80/80 PASS**.
- Registry integration suite: **83/83 PASS**.
- Frozen-register structural preflight: **250/250 PASS**.
- Source pins: **49/49 exact Git blob matches**, 0 mismatches, 0 workflow path gaps.
- 250/250 case fixtures materialized; 0 missing; 82/82 frozen template references resolved; 0 invalid.
- 250/250 case evidence file hashes and 250/250 case fixture hashes were independently read back from the downloaded artifact and matched the functional report.

Artifact provenance:

- Artifact ID: `17271551880`.
- Downloaded ZIP SHA-256: `5b11a2cff688cd92ff70e851ba588b664923caf15cdab193fcc65aacbdb69f05`.
- 544 archive members; 5,663,676 uncompressed bytes.
- 278 functional-evidence JSON files: 250 case records plus 28 supporting records.
- 252 fixture JSON files: 250 case fixtures plus 2 supplemental owner-decision evidence fixtures.

Generated report hashes:

- Preflight report v0.5: `dfd824204929f1b1068b6e4b78aaa2f587d86f6092de25f7abbb027b7db4c35e`.
- Functional execution report v0.3: `4859c5d9e43e767dcb069d7beea640aa0f991a801b9a27b4457361f18c6cf976`.
- Auditor Review Packet v0.6: `98621b8fbbf7f8c7618f4d5345c26523956d2e550ada06b27c0cd66d78df0c44`.
- Locator Semantic Review v0.3: `3a467fe4141a93e1063151b421aaa4a0caa9a93134da86a2e11d6bab254c7671`.

Evidence record: `ncves/roadmap-rev03/NCVES_REV03_CI_EVIDENCE_RECORD_RUN193_v0.2.json`.

## 3.1 Current branch-head and audit-trigger alignment

The current PR branch head is `e7524f5f6362a2010059dd96e9e5b7e57073874e`, 11 commits ahead of the exact implementation SHA tested by Run #193. A GitHub compare of `9a79a8c71dd9a5cb368c633c1d00e13ab30b3dee...e7524f5f6362a2010059dd96e9e5b7e57073874e` confirms that the NCVES runtime implementation files (`functional_runner.py`, adapters, `run_preflight.py`, and their NCVES test modules) did not change after the tested SHA. The intervening changes are GigaChat bridge/test/workflow updates and NCVES evidence/documentation. Therefore Run #193 remains valid evidence for the unchanged NCVES implementation SHA, but it is not evidence that the later GigaChat bridge changes were tested.

GigaChat invocation status was rechecked:
- GigaChat Issue Runner PR workflow Run #1316 completed SUCCESS on `e47ae13f20e47483dd9a022eca15a09d46b75f20`; its `validate` job passed, while its `analyze` job was SKIPPED because the event was a pull request. No GigaChat API analysis occurred in that run.
- NCVES GigaChat fallback Run #35 completed SKIPPED on `e7524f5f6362a2010059dd96e9e5b7e57073874e`; the triggering commit message did not contain the required `[GIGACHAT-AUDIT #N]` marker. No GigaChat API analysis occurred in that run.
- No GigaChat independent report or case verdicts exist from these runs. GigaChat API use remains NOT EXECUTED; no chargeable API call is claimed.

A current-head preflight was not yet present at the time of this handoff. The exact Run #193 evidence remains bound only to `9a79a8c71dd9a5cb368c633c1d00e13ab30b3dee`.

## 4. Functional execution classes and what each class means

All 250 records are accounted for, but their declared execution classes differ:

| Execution class | Count | Required independent review |
|---|---:|---|
| SUT_EXECUTED | 85 | Independently reproduce or challenge the SUT result using an independent oracle |
| CONTROL_OBSERVED | 17 | Independently verify the control semantics and expected observation |
| SOURCE_CAPTURE_ONLY | 148 | Independently verify source identity, excerpt, context, atomization/candidate mapping and semantic interpretation |

**Important correction:** the 148 SOURCE_CAPTURE_ONLY records are intentionally source-review records under their frozen fixtures. They are not automatically missing SUT adapters.

A scan of all 148 fixture payloads confirms:

- 138 fixtures declare `observation_scope: SOURCE_AND_ENGINEERING_CANDIDATE_CAPTURE_ONLY`.
- 10 fixtures declare `observation_scope: EXACT_SOURCE_CAPTURE_ONLY`.
- All 148 declare `semantic_verdict: NOT_ISSUED`.
- All 148 declare `independent_oracle: INDEPENDENT_AUDITOR_REQUIRED`.

Therefore, do not implement artificial SUT calls or reclassify these records merely to inflate SUT coverage. The required work is an independent source/semantic verdict for each. If the auditor finds a frozen classification defect, report a proposed successor-register change for owner approval; do not alter v0.3.2.

The 85 SUT_EXECUTED records break down as AC 22, COMP 20, DEP 3, FINDING 10, GATE 12, GOV 4, PHASE 14.

- 84 SUT observations await independent oracle review.
- One SUT observation (DEP-01) has an Engineering-authored reference oracle result, but independent verification is still pending.
- 17 control observations await independent semantic review.
- 148 source-capture records await independent source/semantic review.
- Independent verification remains **0/250**. Functional PASS count is 0.

### 4.1 Example source-capture record: NCGS obligation 0001

`NCVES-RM-NCGS-OBL-0001` is explicitly SOURCE_CAPTURE_ONLY.

- Fixture: `fixtures/ncgs-obligations/NCGS-OBL-0001.json`.
- Fixture SHA-256: `0339c9e06a9ee4a1f3e4c37dd3ab35db3f13eb42416b184f5a6488718b3a103f`.
- Evidence SHA-256: `48bacbf823e14f646e3a2c08d0319a37d6dde812aa5c871ea19b1bd9d5352c44`.
- Pinned NCGS source blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- Pinned atomization blob: `418c4b42edc85e9ac9d38497041dd9c3bf74e93f`.
- Exact source line: 10; source-line match is true.
- Engineering candidate disposition: `COMPOUND_REQUIREMENT_SPLIT`.
- Atom IDs: `NCGS-REQ-0002`, `NCGS-REQ-0003`, `NCGS-REQ-0004`.
- Ambiguity flag: true; actor explicitness and applicability remain pending.

The fixture's expected observation explicitly requires source/candidate capture only, no semantic verdict, and an independent auditor. The auditor must assess the atomization, actor, applicability, ambiguity and testability from the pinned source/context. It must not manufacture a SUT PASS.

## 5. Locator review

The generated Locator Semantic Review v0.3 contains 17 locator records:

- Source-content integrity: **17/17 checked**.
- Independent semantic support: **0/17 verified**.
- Independent semantic review pending: **17/17**.
- Navigation excerpt missing: 0.
- Engineering rationale explicitly supplied: 1.
- Engineering rationale not supplied separately: 16. Those 16 are marked `NOT_PROVIDED_SEPARATELY`; the packet preserves the separate `current_candidate_rationale` field and does not invent an engineering rationale.

The crosswalk is `NCVES_REV03_LOCATOR_SEMANTIC_CROSSWALK_v0.6.json`, blob `57ac30b84186660f2d47f8d3dbc636edb520a420`. The engineering crosswalk reports 16 supported-pending-independent and 1 partial-pending-independent; these are not auditor verdicts.

**ADV-01 requires special scrutiny:** the recorded scenario exact-match flag is false and the preliminary candidate support is PARTIAL. The successor candidate includes the owner-scoped scenario correction, but the auditor must independently verify the source, semantics, and authority boundary.

## 6. Required independent audit work

1. Independently download and verify artifact ID 17271551880 and all report hashes. Recompute the 250 case evidence hashes and 250 fixture hashes.
2. Independently verify all 49 manifest source pins against the exact Git tree at `9a79a8c71dd9a5cb368c633c1d00e13ab30b3dee`; verify the frozen v0.3.2 register and source snapshot identities.
3. Produce a 250-row verdict matrix. For every record, identify its declared execution class, fixture, source/evidence, expected observation, actual observation, oracle requirement, and independent verdict.
4. Independently evaluate all 85 SUT observations. Do not treat the Engineering reference oracle as independent.
5. Independently reproduce DEP-01 and assess DEP-02/DEP-03 with explicit independent oracles.
6. Review all 17 locators against exact source commits, blobs, line ranges, excerpts, crosswalk entries and candidate roadmap semantics. Issue one independent verdict per locator.
7. Independently review all 148 SOURCE_CAPTURE_ONLY records according to their declared class: 138 source-plus-engineering-candidate atomization reviews and 10 exact-source-capture reviews. Verify source identity, exact excerpts, context, semantic mapping, ambiguity, actor, applicability and testability. Do not demand or fabricate SUT execution for these records. If the frozen classification itself is defective, report a successor proposal; do not modify v0.3.2.
8. Review the 17 CONTROL_OBSERVED records as controls, not SUT passes.
9. Challenge PHASE-00 acceptance, AC-018, ODR-NCVES-002, owner-decision scope, candidate v0.3.3 status, and Normative Mode OFF.
10. Identify false-positive/false-negative risks, counterexamples, missing oracles, and any evidence/report aggregation defects.
11. Return a per-case 250-row matrix, a 17-row locator matrix, a findings register, and a final PH-00 gate verdict.

Each finding must include: ID, severity, category, exact source reference, evidence, affected requirement/test, counterexample, root cause, false-PASS risk, required correction, acceptance condition, and status.

## 7. Acceptance and stop conditions

PH-00 remains OPEN / BLOCKED until all 250 records have an independent verdict appropriate to their declared class and all required engineering, functional, semantic and governance gates are satisfied. A green CI run or successful structural preflight is insufficient.

Do not:
- merge PR #165;
- change the frozen v0.3.2 register;
- modify canonical Documents contracts;
- approve or freeze candidate v0.3.3;
- activate Normative Mode;
- claim any of the 250 cases independently verified without case-specific evidence;
- claim NCVES completion.

The global 306-item A-Z operational ledger remains BLOCKED because its published baseline state file is unavailable. No prior states were reconstructed and no A-Z state transitions were persisted.

Conversation archive: `conversation-archive/bootstrap`, branch head `f4bcaa9ac6d7bde6e4c2d60af8e188ed2e8a38ce`, schema blob `c1a10d5216925c97e435e72671c7f6d31a9f1630`; records 1–183 are contiguous. Records 176–183 were read back; record 183 links to the exact blob of record 182.

**External GigaChat was not invoked.** The two inspected GigaChat workflow runs had their analysis jobs skipped as detailed in §3.1. No independent Auditor verdict is claimed. This handoff remains ready for a separate read-only auditor.

**A–Z completion-control:** the operational ledger `docs/engineering/assistant-completion-status.md` is absent from this branch, and the package-root `COMPLETION-STATUS.md` baseline snapshot is not available in the installed skill resources. No A–Z item state was inferred or changed; ledger persistence remains BLOCKED until the exact published baseline can be recovered.


## 3.2 Current branch and GigaChat bridge verification

The current branch HEAD is `a3e3adc178743ff094ad9e61cf7593e88f5b4ecf`. PR #165 was re-read at this SHA and remains OPEN / DRAFT / NOT MERGED. The exact NCVES runner source blob is `13fc00efcc3234db1792d2c1ab9a7f0d87e8cdcf` (23905 characters, 342 lines) and is unchanged between the earlier GigaChat review commit `31999d326e33b11faa0eac276e2c9a81c07e1491` and current HEAD.

The bounded GigaChat bridge correction is on this feature branch only:
- Commit `8406292e8f1cdd4ca3408a87d1d52ea93af455ab`.
- `.github/scripts/gigachat_issue_runner.py`: Python source extension `.py` added to the allowlist; per-file text cap increased to 30,000 characters.
- `.github/scripts/test_gigachat_issue_runner.py`: regression tests added for Python source selection and sufficient per-file context.
- Fallback Runs #40 and #45 completed SUCCESS; Run #45 is bound to exact HEAD `a3e3adc178743ff094ad9e61cf7593e88f5b4ecf`. All its jobs/steps passed, including “Validate GigaChat bridge syntax and regression tests”.
- These are bridge tests only. They are not NCVES runtime tests and do not change Run #193's tested implementation SHA.

## 3.3 GigaChat review attempts and acceptance status

GigaChat was invoked as an external reviewer, but its reports are not accepted as independent NCVES verdicts:

| Fallback run | Exact commit | Transmitted files | Outcome |
|---|---|---:|---|
| #38 / 50446188070 | `31999d326e33b11faa0eac276e2c9a81c07e1491` | 2 | “NO FINDINGS”; preliminary only, no runtime tests or per-case verdicts |
| #40 / 50446708380 | `a862442aa529b6b7bbce9380a5b9f595f770ec6d` | 4 | “NO FINDINGS” for three specialized adapters; generic assertions without adequate per-function traceability; remaining adapter families not covered |
| #42 / 50446889017 | `c4267c9b3738e12cb410ea04f7e9cd5042f4aa68` | 2 requested | Failed before GigaChat invocation because the issue heading used unsupported “Files for analysis” |
| #43 / 50447030174 | `d8f6e4c7479c4b2fe5325ed3f4eaadbb124965e3` | 2 | GigaChat invoked; output rejected by bridge quality gate: `NO_EXACT_SOURCE_CITATIONS`; diagnostics artifact ID `17292413802`, SHA-256 `716303d3bd1ab19aa8a4fabcd9e0c5be3ee237b75538f71f1be2f951eba41421` |
| #44 / 50447195440 | `e8e6ad24609f67d0c4bf9d9cc7b17b16274ea4b1` | 2 | Report generated with citations but contained contradictory control-flow and aggregation claims; NOT ACCEPTED |
| #45 / 50447303841 | `a3e3adc178743ff094ad9e61cf7593e88f5b4ecf` | 2 | Report generated with citations but repeated the same false `if/elif` interpretation and incorrect adjacent-case semantics; NOT ACCEPTED |

The bridge's citation gate checks citation syntax and transmitted line ranges; it does not establish that the model's reasoning is semantically correct. Therefore, a report that passes the syntax gate is not automatically accepted as an audit.

### 3.3.1 Source-backed control-flow correction

Static review of the unchanged `functional_runner.py` establishes the following; these are code-path calculations, not executed tests:

- `case_decision="FAIL"` takes the first `if` branch and sets `disposition="EXECUTION_FAIL"`. The subsequent `elif oracle_result is not None` does not execute in the same `if/elif` chain.
- `case_decision="BLOCKED"` with an evaluated oracle PASS takes the oracle `elif` branch and results in `EXECUTION_PASS_PENDING_INDEPENDENT_VERIFICATION`. Run #193's DEP-01 evidence demonstrates this exact combination.
- `case_decision="PASS"` with an evaluated oracle FAIL results in `EXECUTION_FAIL`.
- For `case_decision="FAIL"` plus oracle PASS, the result's oracle decision is PASS while its final disposition is EXECUTION_FAIL. The report's `functional_pass_count` is computed from oracle decisions and `functional_fail_count` from final dispositions, so the same row can contribute to both counters. The code defines these calculations, but the normative meaning of “functional_pass_count” is not defined by the supplied artifact-integrity review. This remains UNDERSPECIFIED; no source change is made without an owner-approved metric definition.
- With one `EXECUTION_FAIL`, `--allow-partial` returns exit code 2 even if all 250 observations and evidence files exist.

The GigaChat reports incorrectly stated that both branches of the `if/elif` chain can execute, that BLOCKED necessarily overrides oracle PASS, and that the case_decision FAIL/oracle PASS combination cannot create distinct oracle and final-disposition counts. Those statements are contradicted by the source and are explicitly rejected.

## 3.4 Independent artifact-integrity recheck

The Run #193 artifact was downloaded again from GitHub:
- Artifact ID: `17271551880`.
- ZIP SHA-256 independently recomputed: `5b11a2cff688cd92ff70e851ba588b664923caf15cdab193fcc65aacbdb69f05`.
- ZIP size: 1,408,708 bytes.
- Functional evidence files: 250; report test IDs: 250 unique.
- All 250 evidence-file SHA-256 values match the functional report.
- All 250 fixture-file SHA-256 values match the functional report.
- All 250 evidence records state `NOT VERIFIED; separate independent Auditor execution and evidence are required.`
- Execution classes: 85 SUT_EXECUTED, 17 CONTROL_OBSERVED, 148 SOURCE_CAPTURE_ONLY.
- Oracle status: 249 NOT_REGISTERED, 1 ENGINEERING_REFERENCE_EXECUTED.
- Locator records: 17; independent semantic support verified 0, pending 17.

This independently rechecks artifact integrity and record consistency only. It does not establish semantic correctness, independent oracle sufficiency, or case acceptance.

## 3.5 Current acceptance status

- GigaChat external review: GENERATED / SOURCE-INCONSISTENT / NOT ACCEPTED.
- Independent case verdicts: 0/250.
- Independent locator semantic verdicts: 0/17.
- NCVES runtime implementation remains tested only at `9a79a8c71dd9a5cb368c633c1d00e13ab30b3dee`; Run #193 is not relabelled as a test of the later branch HEAD.
- Frozen register v0.3.2, canonical Documents contracts, `main`, and owner decisions remain unchanged.
- PH-00: OPEN / BLOCKED / NOT ACCEPTED.
- PR #165: OPEN / DRAFT / NOT MERGED.


## 3.6 GigaChat source-only semantic review — NCGS-OBL-0002

### Exact source baseline

- Case: `NCVES-RM-NCGS-OBL-0002`.
- Source candidate: `NCGS-OBL-0002`.
- Proposed atoms: `NCGS-REQ-0005`, `NCGS-REQ-0006`.
- Canonical source: `2nw8m4zf5y-jpg/Documents/contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`.
- Canonical commit: `ecbdbd8784aa63882b3ae900c39596fce8a330b3`.
- Canonical blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- Atomization JSON at the reviewed EAX snapshot: blob `102764477766662cbe225ba687754716d2af9c8d`.

### Engineering source assessment — not an owner or auditor verdict

The canonical §0.1 source line contains two sentences:
1. “NCGS governs the contract system, not the detailed behavior of every product feature.”
2. “It must not duplicate or silently replace ...”

The first is declarative scope wording and contains no uppercase requirement-strength keyword. The second uses lowercase `must not`. NCGS §2 defines uppercase `MUST`, `MUST NOT`, `REQUIRED`, `SHALL`, etc. as requirement-strength keywords and defines `MUST / MUST NOT` as mandatory for conformance. The source does not explicitly state whether lowercase `must not` is case-insensitively equivalent. Therefore the exact normative strength is **UNDERSPECIFIED**, not a proven contradiction.

The two sentences are distinct propositions and a two-atom engineering decomposition is defensible. The source does not itself mandate atomization; that is an engineering method. The source text is preserved, but candidate-level `original_normative_strength=MUST NOT` is not fully supported by the mixed sentence pair and conflicts with both atoms being marked `normative_strength=UNSPECIFIED`. This requires clarification rather than silent normalization.

The pronoun `It` immediately follows `NCGS governs ...` and its grammatical antecedent is NCGS. The subject can be normalized to NCGS. No separate accountable human role is named; `actor=UNSPECIFIED_IN_SOURCE` may remain faithful if the actor field denotes a responsible role rather than grammatical subject.

The atomization metadata explicitly labels `ROADMAP_LOCAL_MAPPING_NOT_MANDATE_SELECTION`. PH-01, ROADMAP-GATE-02 and ROADMAP_LOCAL are engineering mapping candidates, not canonical NCGS mandates.

### GigaChat attempts and disposition

| Issue / Run | Exact reviewed commit | Result |
|---|---|---|
| #176 / fallback Run #68 (`50450312611`) | `b3202ef3330a4df363c6f46a0c950663f79b2d3b` | Report generated; F01 called lowercase/uppercase distinction CONTRADICTED while F02 called the same distinction UNDERSPECIFIED; other scope claims unsupported. NOT ACCEPTED. |
| #177 / fallback Run #78 (`50450938041`) | `0e2c35b11c98c4837b796f1a055ad3e199e7eb2a` | Report generated; repeated unsupported pronoun, atomization and mapping findings; normative question not resolved. NOT ACCEPTED. |
| #178 / fallback Run #79 (`50451118127`) | `1dfe360de92d81b79757dfbdaacc7f6389436c43` | Report generated; called candidate metadata mismatch a BLOCKER, then marked the same finding UNSUPPORTED in its evidence addendum; incorrectly described the source line as a single sentence with semicolon-separated parts. Did not resolve lowercase normative strength. NOT ACCEPTED. |

All three GigaChat outputs state normative acceptance was NOT ISSUED. A successful bridge/workflow run means only that the report was generated and passed the mechanical transport gate; it does not establish semantic correctness. The engineering assessment above rejects the unsupported findings and preserves the source-level uncertainty.

### GigaChat bridge regression correction

Two observed regressions in the bridge's citation validator were corrected:
- local citation numbers are now checked against four-digit PART line prefixes, not physical file line count;
- the early citation scan defers invalid legacy range reconciliation to the existing append-only finding evidence addendum validator.

Fallback Run #77 (`50450816765`) and Run #79 (`50451118127`) each passed **284/284** GigaChat bridge regression tests. Run #77's GigaChat request later failed with a network/TLS timeout; Run #79 generated a report but the semantic report remains NOT ACCEPTED.

### Current case status

- NCGS-OBL-0002 semantic verdict: **NOT ISSUED / INDEPENDENT ACCEPTANCE PENDING**.
- GigaChat report status: **GENERATED / SOURCE-INCONSISTENT / NOT ACCEPTED**.
- No canonical NCGS text, frozen register v0.3.2, or NCVES runtime code was modified.
- No case is counted toward the independent 250-case verdicts.
- At the v2.4 snapshot, independent case verdicts were 0/250; see v2.5 for the NCGS-OBL-0001 verdict. Locator semantic verdicts remain 0/17.
- PH-00 remains OPEN / BLOCKED / NOT ACCEPTED.
- PR #165 remains OPEN / DRAFT / NOT MERGED; current head `7e02692bcb29d4ca53362e0998ee8f82989f9b63`.


## 5. GigaChat independent case verdict — NCGS-OBL-0001

### 5.1 Exact run and provenance

- Audit issue: #175.
- GigaChat fallback Run #80: `50451136902`.
- Exact source commit: `6e533d1bec6d11aab8d2f157f5cdc9e872d416f7`; this equals the workflow run's `head_sha`.
- Report comment: `7861904872`.
- Files transmitted: `PART-001.md` and `PART-002.md`.
- Both source packets are pinned to the same canonical NCGS Rev0.3.2 source revision. PART-001 contains the candidate clause and exact local context; PART-002 contains further exact canonical excerpts from NCGS §§0, 5, 24, 26, 27, 28 and 29.
- Bridge regression tests: 284/284 passed in the corresponding validated bridge run sequence. Run #80 completed SUCCESS.

### 5.2 GigaChat verdict

**NCVES-RM-NCGS-OBL-0001: SUPPORTED (with limitations).**

GigaChat marked all five challenged findings SUPPORTED:
- C02-B01: the three-atom decomposition does not contradict the source's three distinct normative clauses.
- C02-M02: `UNSPECIFIED_IN_SOURCE` faithfully records that the clause does not name a responsible actor.
- C02-M03: applicability is to the NCGS Meta-Contract; the NCVES case ID and source-candidate ID are not separate contracts.
- C02-M04: the conditional phrase is explicitly present in the normative-effect notice.
- C02-M05: ROADMAP_LOCAL / PH-01 / ROADMAP-GATE-02 are engineering mapping metadata, not canonical normative mandates.

The report states `Normative acceptance: NOT ISSUED`. This is not an NCVES-wide acceptance and does not claim that the source-only case was executed by the SUT. It is one GigaChat independent semantic verdict about source fidelity and atomization.

### 5.3 Evidence limitation

The report's individual finding citations point to the relevant PART-001 source/context lines (including 0036, 0042-0044, 0059-0060 and 0068). Its PART-002 source-coverage addendum cites only PART-002 local lines 0001-0010, which are header/provenance lines rather than the substantive canonical excerpts. Therefore no claim is made that GigaChat independently analyzed the additional PART-002 excerpt ranges. The SUPPORTED verdict is accepted only to the extent of the specific PART-001 quotations cited by each finding.

### 5.4 Updated completion counts

- GigaChat independent case verdicts: **1/250** (`NCVES-RM-NCGS-OBL-0001 = SUPPORTED`).
- NCVES case acceptance: **0/250**; no normative acceptance or PH-00 acceptance has been issued.
- Locator semantic verdicts: **0/17**.
- 148 SOURCE_CAPTURE_ONLY cases remain pending independent semantic review, including the separate NCGS-OBL-0002 case.
- The NCGS-OBL-0002 GigaChat reports in Issues #176-#178 remain NOT ACCEPTED; the engineering assessment records a potential lowercase `must not` versus uppercase `MUST NOT` normative-strength ambiguity for owner review. No canonical change has been made.

### 5.5 Runtime and governance boundaries

- Run #193 remains the only NCVES functional preflight evidence for implementation SHA `9a79a8c71dd9a5cb368c633c1d00e13ab30b3dee`.
- No NCVES runtime test was run by GigaChat Run #80.
- No changes were made to `main`, frozen register v0.3.2, canonical Documents contracts, or the NCGS atomization register.
- PH-00 remains OPEN / BLOCKED / NOT ACCEPTED.
- PR #165 remains OPEN / DRAFT / NOT MERGED; current head at this handoff is `77db618fd5eb3a68d63ce9e471cdf191ab5e84ca`.

## 6. NCGS-OBL-0002 semantic_case_review mode attempt

A dedicated `semantic_case_review` mode was introduced for one-case source-only reviews. Its first bounded run did not produce an accepted verdict:

- Issue #179: `[GigaChat] Semantic case review mode — NCGS-OBL-0002`.
- Bridge implementation commit: `0a207a4ea26150af34c3b3a9348f2cc17dbbbf57`.
- Fallback Run #86: `50451770735`.
- Exact run head: `74f6f33bba75e430e605e07f4dd59b5392b61362`.
- GigaChat bridge regression tests: **284/284 PASS**.
- GigaChat response: **REJECTED BY SEMANTIC_CASE_REVIEW_QUALITY_GATE**; workflow failure is a report-quality failure, not a NCVES runtime test failure.

The exact quality-gate errors were:
- `SEMANTIC_CASE_ATOM_STATUS_MISSING`
- `SEMANTIC_CASE_LIMITATIONS_MISSING`
- `SEMANTIC_CASE_EMPTY_SEVERITY_NOT_EXPLICIT:BLOCKER`
- `SEMANTIC_CASE_EMPTY_SEVERITY_NOT_EXPLICIT:MAJOR`
- `SEMANTIC_CASE_EMPTY_SEVERITY_NOT_EXPLICIT:MINOR`
- `SEMANTIC_CASE_EMPTY_SEVERITY_NOT_EXPLICIT:OBSERVATION`

A corrective bridge commit `77db618fd5eb3a68d63ce9e471cdf191ab5e84ca` now normalizes empty severity sections without inventing findings, accepts Russian atom-status/limitation phrasing, and tightens the semantic-case output contract. Run #87 (`50451964120`) completed SKIPPED because it had no audit issue marker; the corrective mode has not yet been re-run against Issue #179. Therefore NCGS-OBL-0002 remains NOT ISSUED / NOT ACCEPTED.

## 7. EAX transcript continuity

The current user turn and complete visible assistant response were appended and read back:
- Conversation: `conv-20261216-engineer-activate-8c31d7f2`.
- User record sequence 195: `rec-20261219-ncves-gigachat-continue-user-0195`, blob `4689a9dc36b46f22fefaed90ec6e916b57e6dba7`.
- Assistant record sequence 196: `rec-20261219-ncves-gigachat-continue-assistant-0196`, blob `8d903e8fe80892ee734b17cd6f3aebcac793ca73`.
- Archive commit: `24a83925ec645cccba2c536af28277705f13b9ec`.
- Read-back: 2/2 exact content matches; predecessor chain verified.

## 8. Functional runner v0.3.3 — exact-SHA execution evidence

The functional runner was repaired and exercised independently of the older structural-only preflight.

- Runner implementation SHA: `10ab8769e3e79b4e69ce3fc79a3485098e27db35`.
- Runner version: `0.3.3`.
- Execution Adapter Manifest: `v2.16`, blob `e6938ab2a176c7b64ae36e59b8962635aa2a1547`.
- Workflow Run #211: `50457191623`, SUCCESS on the exact implementation SHA.
- Functional-runner regression tests: **81/81 PASS**.
- NCVES registry integration tests: **83/83 PASS**.
- Frozen records with adapter observations: **250/250**.
- Individual evidence JSON records persisted: **250/250**.
- Source pins verified: **49/49**, mismatches 0.
- Recursive expected-observation comparison is now enforced; missing fields, nested mismatches and list mismatches fail closed.

The frozen execution classification is unchanged:
- **85 SUT_EXECUTED**.
- **17 CONTROL_OBSERVED**.
- **148 SOURCE_CAPTURE_ONLY** (138 source-plus-engineering-candidate capture cases and 10 exact-source capture cases).

This is not 250 SUT executions. The 85 SUT observations comprise one Engineering-authored DEP-01 reference-oracle result and 84 cases awaiting independent oracles. The 17 control observations still require their prescribed semantic review. The 148 source-only cases are not SUT executions and require independent source/semantic review.

### 8.1 Evidence preservation and integrity

- GitHub Actions artifact ID: `17296179965`.
- Artifact size: 1,414,682 bytes.
- ZIP SHA-256: `a394ef5ef3ed778e45713a984bf1892c2ed7e401a7024be01f43224f532a210a`.
- Post-download checks: 250/250 evidence files present; 250/250 evidence SHA-256 values match the report; 250/250 fixture SHA-256 values match the report; 0/250 expected-observation mismatches.
- Persistent Library copy: `/NAGAPLAS/NCVES/NCVES_Run_211_Evidence_Artifact_17296179965.zip`.
- Original Actions artifact retention expires 2026-12-26. The Library copy is the preserved user-accessible copy; a permanent repository copy of the individual JSON files remains outstanding.

## 9. GigaChat semantic review progress

### 9.1 Accepted generated source-only semantic reviews

The existing NCGS-OBL-0001 review remains the first accepted GigaChat source-fidelity/atomization verdict:
- Issue #175; Run #80 (`50451136902`); exact source commit `6e533d1bec6d11aab8d2f157f5cdc9e872d416f7`.
- GigaChat verdict: `SUPPORTED_WITH_LIMITATIONS`.
- Five findings C02-B01/C02-M02/C02-M03/C02-M04/C02-M05 were SUPPORTED.
- Normative acceptance: NOT ISSUED.

A second source-only semantic review was generated for CG-04:
- Issue #184; GigaChat fallback Run #147 (`50462469485`).
- Exact reviewed commit: `6b4831700a57e8dde1920c1986c98b462ee015d0`.
- Exact packet: `ncves/roadmap-rev03/sources/PART-007.md`, blob `8a10c4b2ac69e5b0437b21bd01f91d8b773013e9`.
- Required citation: `PART-007.md:0009-0009`.
- GigaChat-2 verdict: **CG-04 SUPPORTED**.
- Bridge regression suite on that exact commit: **316/316 PASS**.
- Report comment: [Issue #184 comment 7863492938](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/184#issuecomment-7863492938).
- Persistent report: `ncves/roadmap-rev03/evidence/NCVES_REV03_GIGACHAT_SEMANTIC_REVIEW_CG04_v0.1.md`.
- Normative/owner acceptance and NCVES case acceptance: NOT ISSUED.

The CG-04 report classifies the sentence as a normative governance requirement. Its packet contains the principle heading and the exact principle sentence, but not the NCGS normative-keyword definitions. That is a recorded limitation; the generated SUPPORTED result is not owner acceptance.

### 9.2 Rejected semantic review attempts — no verdict issued

- NCGS-OBL-0002 (Issue #179 / Run #86): previously rejected; remains NOT ISSUED.
- NCGS-OBL-0003 (Issue #182 / Runs #129, #130 and #136): rejected by strict semantic quality gates for citation range, unresolved applicability and ambiguous six-item atomization. No verdict issued.
- CG-01 (Issue #183 / Runs #140 and #143): rejected because the model did not provide the required exact atom review and did not isolate the second-sentence qualifier from the first-sentence MUST clause. No verdict issued.
- CG-04 (Issue #184 / Run #147): generated successfully and passed the semantic output quality gate.

The GigaChat bridge was hardened without weakening acceptance criteria:
- fixed-label normalization for localized status/citation fields;
- safe normalization of principle/control atom IDs and heading titles;
- rejection of ambiguous "attributes or sub-obligations" classifications when marked SUPPORTED;
- issue-scoped fail-closed handling for unresolved applicability;
- explicit sentence-scope validation;
- extraction of citations that GigaChat appends to duplicate quote lines.
The latest bridge regression suite passed 316/316 in Run #147 on the exact reviewed commit.

### 9.3 Current independent-review counts

- GigaChat source-only semantic reviews generated and accepted by the output quality gate: **2/148** (NCGS-OBL-0001 and CG-04); **146/148 pending**.
- Independent SUT oracles: **0/84**; the one Engineering reference oracle is not independent.
- Control semantic reviews: **0/17**.
- Locator semantic verdicts: **0/17**.
- GigaChat semantic case verdicts across the 250-record register: **2/250**.
- Formal NCVES case acceptances: **0/250**.
- Normative/owner acceptance: **NOT ISSUED**.

## 10. Current delivery and governance boundary

- PR #165 remains **OPEN / DRAFT / NOT MERGED**.
- Current branch head at this handoff snapshot: `8000611b1bc9fb8bcc736f1743cb5c3682aa0ca7` (the ledger v2.2 commit).
- `main`, the canonical Documents NCGS contract, the frozen Master Test Register v0.3.2 and normative requirements were not modified.
- NCVES remains **OPEN / BLOCKED / NOT ACCEPTED**.
- The authoritative 306-item A–Z baseline state file remains unavailable. The A–Z completion ledger remains BLOCKED; no prior states or transitions are inferred or persisted.
- The 250-case evidence ZIP is preserved in the user's Library. Permanent repository copies of the 250 individual evidence JSON files are still outstanding.
- The next required engineering work is to establish independent oracles for the remaining 84 SUT cases, perform the 17 prescribed control reviews, complete the remaining 146 source-only semantic reviews, and issue all 17 locator semantic verdicts. A generated GigaChat report is not a formal NCVES acceptance.


## 11. First independent SUT oracle candidate — AC-001

A separate reference oracle and differential test suite were added without changing the production SUT or frozen register.

- Oracle: `ncves/independent_oracles/ac001_contract_index.py`.
- Tests: `ncves/tests/test_ac001_independent_oracle.py`.
- Registry: `ncves/roadmap-rev03/NCVES_REV03_INDEPENDENT_ORACLE_REGISTRY_v0.2.json`.
- Evidence: `ncves/roadmap-rev03/evidence/NCVES_AC001_INDEPENDENT_ORACLE_v0.2.md`.
- Review packet: `ncves/roadmap-rev03/sources/PART-008.md`.

### 11.1 Computational result

NCVES preflight Run #214 (`50462909102`) succeeded on code SHA `b424aec80a7252de3115739cfa2b88c14ea44f1f`:
- Preflight regression tests: **81/81 PASS**.
- Registry integration tests: **89/89 PASS**, including the six AC-001 differential-oracle tests.
- Frozen structural preflight: **250/250 PASS**. This is not 250 SUT executions.
- AC-001 differential result: **MATCH**, 6/6 tests.

The oracle imports no production code and uses sorted grouping plus Counter aggregation, while the SUT uses a seen-pair set and a per-contract increment loop.

### 11.2 Independent read-only review and unresolved mapping

GigaChat Issue #185 / fallback Run #161 (`50463734753`) completed on exact commit `60806b1cec002ff764fd7c6e0d4e368270887dec`.
- GigaChat bridge regression tests: **317/317 PASS**.
- Read-only implementation review generated; output quality gate passed.
- Report: [Issue #185 comment 7863668052](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/185#issuecomment-7863668052).
- GigaChat confirms that the oracle and SUT both implement the multiple-current-revision branch and that the supplied differential tests match.
- GigaChat leaves algorithmic independence as a hypothesis and the source mapping of `MULTIPLE_CURRENT_REVISIONS` as UNDERSPECIFIED.
- GigaChat explicitly did not issue a per-case oracle verdict.

The source ambiguity is material:
- NCGS-AC-001 states unique stable ID and revision.
- NCGS-AC-002 states one current lifecycle state.
- NCGS §8.1 says exactly one current lifecycle state.
- NCGS §11.2 lists current revision and lifecycle state in the contract index but does not explicitly say exactly one current revision.

A current revision and a current lifecycle state are distinct. The existing AC-001 test method combines duplicate ID+revision validation with a multiple-current-revision assertion. No unsupported invariant is silently accepted or removed. Owner clarification or a separate acceptance-criterion mapping is required.

**AC-001 current disposition:** computational MATCH; source-semantic mapping INSUFFICIENT; per-case oracle verdict NOT ISSUED; NCVES acceptance NOT ISSUED.

## 12. Updated counts and delivery boundary

- SUT_EXECUTED: 85 total; one Engineering reference-oracle result; 84 independent-oracle verdicts still required. One AC-001 oracle candidate is implemented and computationally matched, but remains semantically insufficient and not accepted.
- CONTROL_OBSERVED: 17; prescribed semantic reviews still pending, 0/17.
- SOURCE_CAPTURE_ONLY: 148; two GigaChat source-only semantic reviews generated (NCGS-OBL-0001 and CG-04), 146/148 pending.
- Locator semantic verdicts: 0/17.
- GigaChat source-only semantic verdicts: 2/148.
- Formal NCVES case acceptances: 0/250.
- Normative/owner acceptance: NOT ISSUED.
- PR #165 remains OPEN / DRAFT / NOT MERGED.
- Current branch head at this handoff snapshot: `90edfc29250633db85a0d1311b7657090f6a6894`.
- `main`, the canonical Documents NCGS contract and frozen Master Test Register v0.3.2 remain unchanged.
- The authoritative 306-item A–Z baseline remains unavailable; no prior state transitions are inferred or persisted.



## 13. Current canonical NCVES roadmap alignment

The current NCVES roadmap source was revalidated from the Documents repository:
- Repository: `2nw8m4zf5y-jpg/Documents`.
- Branch: `roadmaps/contract-roadmaps-bootstrap-20261217`.
- Path: `дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.3.md`.
- Revision: 0.3.3.
- Commit: `f0c25332fbb29bcbea381e39d7840e3740464ab7`.
- Blob: `8744b28b6f9d0a246e82a2b40c255fb685d7ab6a`.
- PR #8 remains OPEN / DRAFT / NOT MERGED.
- Status: DRAFT / NOT APPROVED / NOT CANONICAL ON MAIN / NORMATIVE EFFECT NONE.

The current work remains limited to the owner's explicit NCVES remediation request: functional runner, adapter observations, evidence integrity, independent-oracle candidates, source/control semantic reviews and handoff. No general Phase B approval, normative activation, owner acceptance or frozen-register change is inferred.

## 14. Control and source-anchor secondary evidence

### 14.1 Seventeen control observations

`NCVES_REV03_17_CONTROL_REFERENCE_ORACLE_CROSSCHECK_v0.1.md` reports **17/17 expected safe-state matches**, but it is classified as an ENGINEERING-SIDE SECONDARY REFERENCE CHECK:
- Tested SHA: `1efd9b2f16b018897499b025e88eceeeb4c83be0`.
- Run #66: `50256663272`.
- This is historical engineering evidence on an earlier SHA.
- It is not a current independent semantic verdict and does not close any CONTROL_OBSERVED case.
- Current independent control semantic reviews remain **0/17**.

### 14.2 138 NCGS source anchors

`NCVES_REV03_138_NCGS_SOURCE_ANCHOR_REVIEW_v0.1.md` reports:
- Exact candidate source lines: 138/138.
- Exact context lines: 1,739/1,739.
- Atom IDs: 283.
- Normative strength UNSPECIFIED: 103/283.
- Ambiguity flag: 64/283.
- Ambiguous candidates: 60.

This is an engineering-side source-anchor integrity review, not independent semantic acceptance. The 148 SOURCE_CAPTURE_ONLY cases remain separate from SUT execution. Two GigaChat source-only semantic reviews have been generated (NCGS-OBL-0001 and CG-04); 146 remain pending.

## 15. AC-001 independent oracle candidate disposition

- Oracle module: `ncves/independent_oracles/ac001_contract_index.py`.
- Differential tests: `ncves/tests/test_ac001_independent_oracle.py`.
- CI Run #214: 6/6 differential tests PASS; computational result MATCH.
- GigaChat Issue #185 / Run #161 generated a read-only implementation review; output quality gate passed; bridge suite 317/317.
- GigaChat confirms that the oracle and SUT both implement the multiple-current-revision branch and that the supplied differential tests match.
- GigaChat leaves algorithmic independence as a hypothesis and the source mapping of `MULTIPLE_CURRENT_REVISIONS` as UNDERSPECIFIED. It did not issue a per-case oracle verdict.
- Current disposition: COMPUTATIONAL MATCH / SOURCE-SEMANTIC MAPPING INSUFFICIENT / PER-CASE ORACLE VERDICT NOT ISSUED / NCVES ACCEPTANCE NOT ISSUED.
- Evidence registry v0.2: `ncves/roadmap-rev03/NCVES_REV03_INDEPENDENT_ORACLE_REGISTRY_v0.2.json`.
- Evidence report v0.2: `ncves/roadmap-rev03/evidence/NCVES_AC001_INDEPENDENT_ORACLE_v0.2.md`.
- GigaChat review report: `ncves/roadmap-rev03/evidence/NCVES_AC001_GIGACHAT_IMPLEMENTATION_REVIEW_v0.1.md`.

## 16. A–Z completion-control persistence boundary

The canonical 306-item A–Z registry was read. The exact published baseline state snapshot is unavailable in the installed skill resources, and `docs/engineering/assistant-completion-status.md` is absent at this branch head. Therefore:
- A valid 306-row operational ledger cannot be seeded without inventing prior states.
- No A–Z item state was bulk-initialized or transitioned.
- A–Z operational-ledger persistence is **BLOCKED**.
- Proposed touched item IDs are recorded in the engineering completion ledger v2.4 only as scope mapping, not as durable A–Z state transitions.
- The NCVES completion ledger is not a substitute for the 306-item A–Z operational ledger.

## 17. Final counts at this handoff snapshot

- SUT_EXECUTED: 85 total; one Engineering-authored reference-oracle result; 84 still require independent oracle verdicts. One AC-001 candidate is computationally matched but semantically insufficient and not accepted.
- CONTROL_OBSERVED: 17; independent semantic reviews 0/17.
- SOURCE_CAPTURE_ONLY: 148; GigaChat source-only semantic reviews generated 2/148; 146 pending.
- Locator semantic verdicts: 0/17.
- Formal NCVES case acceptances: 0/250.
- Normative/owner acceptance: NOT ISSUED.
- PR #165: OPEN / DRAFT / NOT MERGED.
- `main`, canonical NCGS, frozen Master Test Register v0.3.2 and normative requirements: unchanged.
