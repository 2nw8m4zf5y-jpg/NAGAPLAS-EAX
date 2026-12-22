# PRR Validation Report

**Revision:** 0.1.0  
**Status:** IMPLEMENTED_CANDIDATE / CODE_AND_REGISTRY_VERIFIED_ON_D04 / UITS_NAMESPACE_APPROVAL_PENDING / CAMPAIGN_IN_PROGRESS / 5 UNIQUE HYPOTHESES / 7 EXECUTED EXPERIMENTS  
**Source base:** `engineering/ncves-uits-core-registry-20261222` @ `f9bf6370ff74982efbdeffd99582edec02223033`  
**Scope:** PRR schemas, deterministic UITS identity adapter, duplicate screening, registry consistency and fail-closed authority checks.

## Validation matrix

| Check | Required | Current result |
|---|---|---|
| JSON parse | All PRR JSON files | PASS (PRR validation workflow) |
| Draft 2020-12 meta-schema | PRR schema | PASS |
| Registry schema validation | All registries | PASS |
| UITS identity recomputation | All registry, method and blocker IDs recomputed with UITS primitive | PASS |
| Cross-registry references | Empty production registries plus populated adversarial fixtures | PASS |
| Duplicate detection | Exact, mechanism/result, similarity review and justified retest | PASS (22 tests) |
| Negative tests | Invalid IDs, identity tampering, malformed SHA, unauthorized verdicts and dependency cycles; stale-repository binding checks remain incomplete | PARTIAL |
| Append-only history | Git commit history and append-only decision entries; runtime immutability enforcement not implemented | PARTIAL |
| NCVES/UITS boundary tests | One-object-type namespace model; no allocator, registration or NCVES status mutation | PASS (candidate scope) |
| Exact-SHA CI | Push and pull_request runs on exact code SHA 228a2b2c56f6d9762798c06455aca5578ff7deb7 | PASS |

## Explicit non-claims

The current PRR campaign contains 5 unique hypotheses, 7 executed Engineering experiments and 7 historical attempts. The 1000 target remains a ceiling, not a completion claim. Independent Auditor verdicts remain 0; trusted Auditor root, NCVES Level-4 acceptance and Owner acceptance are not established.

## 11. Initial exact-SHA CI attempt and correction

- Workflow: NCVES PRR Validation
- Run ID: `51056857385`
- Initial source SHA: `c9b8398958c3a4da51eee0c7a63ddd2d89c349b4`
- Job: `157642809745`
- Schema validation: PASS.
- Python compile: PASS.
- Parent UITS regression suite: 28/28 PASS.
- PRR tests: 18/19 PASS, 1 FAIL.

The failing test incorrectly expected two identical hypothesis inputs to receive different identities. The observed equality is correct UITS deterministic identity behavior, not an implementation defect. The test has been corrected to assert idempotent identity for identical inputs and to create distinct hypothesis inputs when testing dependency-cycle rejection. The cycle test now exercises the full registry validator. A new test covers experiment/evidence cross-link append operations.

The failed run is retained as negative evidence. Later exact-SHA corrective runs are recorded in Sections 14–15; this initial failure does not represent the final branch state.

## 12. Corrective CI result

- Pull-request run: `51057118890`
- Push run: `51057109005`
- Both runs checked exact source SHA: `e3746f8dfaef79a2ce8dc6ecf2ff3c0f45e878fb`
- Pull-request workflow conclusion: SUCCESS.
- Schema validation: PASS.
- Python compile: PASS.
- Parent UITS regression suite: 28/28 PASS.
- PRR tests: 21/21 PASS.
- Initial failing run `51056857385` remains retained as negative evidence; the idempotency/cycle-test correction resolved it.

This report update records the registry, method, decision and blocker IDs as UITS-derived native references. The PRR namespace and source authority remain proposed and unregistered. The final exact-SHA checks are recorded in Sections 14–15.

## 13. UITS metadata fail-closed finding

- Run: `51057899993`
- Source SHA: `852b0443e785483a11348b0e4bfc2be9f2d197d1`
- Result: FAIL_CLOSED during registry validation; compile and tests were correctly skipped.
- Cause: the first method catalogue entry used family label `SOURCE_ANALYSIS`, while the initial UITS reference map used `STATIC_SOURCE`. The resulting `method_id` was omitted by JSON serialization and Draft 2020-12 validation rejected the record.
- Correction: assign the deterministic UITS native reference for the exact `SOURCE_ANALYSIS` native key. The validator also recomputes every registry, method and blocker identity from the UITS primitive, so missing or mismatched IDs remain fail-closed.
- This failure is retained as negative evidence. Exact-SHA CI on the corrected commit remains pending.

## 14. Single-object-type UITS correction and validation follow-up

UITS source inspection established that each namespace catalogue entry binds one `object_type`; the validator rejects mismatches. PRR was corrected to one generic `NCVES_RESEARCH_RECORD` object type, one proposed namespace, and distinct typed scopes. Registry, method and blocker identities now use the same UITS-derived key shape. The formal namespace proposal is recorded in `PRR_UITS_NAMESPACE_PROPOSAL.md`; no UITS source registry was modified.

- Run `51058892951`, source SHA `b5d032a31bffac821035763fb17b31ca4dc41235`: FAIL_CLOSED.
- Failure: the method catalogue schema still required the removed `native_id` property after the data model had moved to `natural_key`.
- Correction: schema now requires `method_id` (UITS ref) and `natural_key`; it no longer requires `native_id` in the catalogue record.
- Earlier successful run `51058068947` validated the prior identity model only and is not accepted as verification of this corrected UITS-compatible model.
- Final exact-SHA validation of the corrected model passed on branch head d04d77348d36e36e0ba729c27700c90260f8190f; push Run #51059860888 and pull_request Run #51059872034 both succeeded.

## 15. Final UITS-compatible implementation verification

**Final tested branch head SHA:** `d04d77348d36e36e0ba729c27700c90260f8190f`  
**PRR implementation code SHA:** `228a2b2c56f6d9762798c06455aca5578ff7deb7`  
**Draft PR:** #224 — `engineering/ncves-prr-research-20261222` → `engineering/ncves-uits-core-registry-20261222`  
**PR state:** OPEN / DRAFT / NOT MERGED.

| Verification | Run | Result |
|---|---:|---|
| Push workflow | `51059860888` | SUCCESS |
| Pull-request workflow | `51059872034` | SUCCESS |
| UITS regression suite | both runs | 28/28 PASS |
| PRR adversarial/duplicate suite | both runs | 22/22 PASS |
| Draft 2020-12 schema + registry consistency | both runs | PASS |
| Python compileall | both runs | PASS |

The final tested identity model uses one proposed UITS namespace and one object type (`NCVES_RESEARCH_RECORD`), with record-specific scopes. This corrects the earlier incompatible multi-object-type design. The proposed authority and namespace are still absent from the pinned UITS catalogues; every identity remains `PENDING_UITS_NAMESPACE_APPROVAL`. No `UITSStore.register_native()`, TEST allocation or PROD allocation was invoked.

## 16. Campaign and Level-4 state

- Registered hypotheses: **3**.
- Unique hypotheses: **3**.
- Executed experiments: **4**.
- Independent verdicts: **0**.
- Completed research batches: **0**.
- The target 1000 remains a ceiling, not a claimed count.
- NCVES Level 4 remains **NOT ACCEPTED**. PRR CI does not alter that state.
- Frozen 250-row classification: 85 SUT_EXECUTED / 17 CONTROL_OBSERVED / 148 SOURCE_CAPTURE_ONLY. The 84 non-DEP-01 SUT cases still require Auditor-authored independent Oracles; DEP-01 is the 85th SUT_EXECUTED case and is tracked separately.
- 148 SOURCE_CAPTURE_ONLY cases still require real execution where feasible and independent semantic review; the current evidence set identifies 138 obligation candidates plus 10 principles.
- 17 CONTROL_OBSERVED cases (ADV-01..17) still require independent functional execution. Their existing semantic-traceability dispositions are 0 PASS, 1 FAIL, 13 PARTIAL and 3 INDETERMINATE.
- DEP-01 engineering runner-local persistence/reload evidence is not production durability or independent acceptance.
- Auditor trust root and Owner acceptance remain blocked/absent.
- Auditor LATEST still points to invalid RDX report 022; Engineering REPORT-031 awaits independent re-audit.

## 17. Historical negative runs retained

- `51056857385`: test incorrectly expected non-idempotent UITS identity for identical input.
- `51057899993` / `51057915339`: method ID omitted because the family key was mismatched.
- `51058882784` / `51058892951`: schema still required obsolete `native_id` after method records moved to `natural_key`.

These failures were not deleted or rewritten. Each correction is recorded in Git history and this report. The later exact-SHA runs above validate the corrected one-object-type model.

## 18. Documentation checkpoint

The final registry-state clarification and this report are validated on exact branch head d04d77348d36e36e0ba729c27700c90260f8190f. The subsequent report/ledger-only commit does not change PRR code, schema, tests, workflow or registry data; it receives a separate PR #224 CI check. NCGS Rev0.3.2 and Master Test Register v0.3.2 remain unchanged.


## 19. Source-pinned historical attempt import and current registry validation

- Historical attempt ledger: `PRR_HISTORICAL_ATTEMPT_LEDGER.json`, revision 0.1.0.
- Historical records imported: **7**; each binds repository ref, commit SHA, path and Git blob SHA.
- Imported classes: DEP-01 fixture-mirror false confidence; DEP-01 transient return-boundary-only evidence; NCGS source-anchor capture without semantic acceptance; ADV synthetic common-fixture reference-only check; PRR infrastructure without a campaign.
- Each record carries a non-repeat rule. These are historical attempts, not hypotheses, experiments or independent verdicts.
- Ledger schema: separate Draft 2020-12 schema; regression test verifies schema, source pins and UITS-native identity recomputation.
- PRR research branch: `research/ncves-prr-history-import-20261222`.
- Exact validated head: `19b62f0d3eea8c2ebbf796b406114aad7f6671b2`.
- Workflow Run #34 / `51066578278`: SUCCESS.
- UITS regression: 28/28 PASS.
- PRR tests: 24/24 PASS, including historical ledger validation and the concurrent-writer experiment.
- Registry validation: PASS, errors=[]; all source refs and identity cross-links validated.
- Earlier failed runs remain in GitHub Actions history. Distinct causes were: historical-ledger test root pointed at the tests directory; concurrent subprocess test used the wrong repository root; generic historical attempt IDs were incorrectly placed in `previous_attempt_ids` (which the validator correctly reserves for prior hypothesis records); and an existing identity test hardcoded a one-hypothesis count after the live registry was populated. Each cause was corrected and the final exact-head run passed. No failure was deleted or re-labelled as success.

## 20. First registered DEP-01 hypothesis and experiment

**Hypothesis:** `native:sha256:c56da8cc5cb0778e5b4ee5705f21dba93e1bfc2ff3cdd72154dc0d839cf1752f` — concurrent SQLite writers preserve independent graph snapshots.

**Experiment:** `native:sha256:f791fa959c118295cafd8a840ee37dda432be1fea3856fa1d59b4e82c2d82104`.

- Exact tested source commit: `1113768b9c7b049ee6660abfa6f4bdf8328eecff`.
- Test file blob: `159adc05afd221136890f917538dec0dff35fba0`.
- Workflow Run #26 / `51065774731`; Job `157673371502`.
- Ten independent rounds, two concurrent writer processes per round.
- 20/20 writes succeeded; 20/20 exact readbacks succeeded; no failed writes and no lost snapshots.
- Result summary file: `PRR_EXPERIMENT_RESULT_DEP01_CONCURRENT_WRITERS_001.json`, blob `49defb026d6b554c9287aef10d0cf1e67c45d2b6`, SHA-256 `867957d59947119c6a9708ce1c5bf563ced571535dd907896edd821d66a826a8`.
- Hypothesis status: **SUPPORTED by Engineering evidence only**. Independent verdict remains PENDING; owner acceptance NOT_REQUESTED.
- Scope limit: runner-local SQLite concurrency. This does not prove host-loss durability, production replication, external trust-root custody, semantic correctness or Level-4 acceptance.

## 21. Campaign counters and strict completion boundary

- Registered / unique hypotheses: **3 / 3**.
- Executed experiments: **4**.
- Independent verdicts: **0**.
- Historical attempt records: **7**.
- Completed 100-hypothesis batches: **0**.
- Campaign target 1000 remains a ceiling. No artificial filler hypotheses were created.
- NCVES Level 4 remains **NOT ACCEPTED**; Level 5 remains closed.


## 22. DEP-01 post-COMMIT abrupt-process-exit experiment

- Hypothesis: `native:sha256:1a8721db6811bc7c3bbf0faecbe0c8fd58e962ffbbca208e9251556fd0ea0283`.
- Experiment: `native:sha256:9ed5a630db613d842bfd2a8b55ca1ad76cfd6b500723f5c09eddad9eaabc76f8`.
- Exact source commit: `15c6deb9f66af45e37d1d0b209c6efa84e90d84d`; test blob `d33dd661c63487557a504bd2e2e9b67e8d368894`.
- Workflow Run #38 / `51066991089`; Job `157677526229`.
- Injected process exit immediately after SQLite COMMIT and connection close, before explicit post-commit fsync: 10/10 expected exit codes.
- Fresh-reader exact snapshot recovery: 10/10.
- Result summary SHA-256: `7bc2eab4ecc125d87c67807b9eeb4b848d5a41b129f7f749dffb9b5a4273cfb6`.
- Hypothesis status: SUPPORTED by Engineering CI only. Independent Auditor verdict remains PENDING.
- Scope boundary: process termination on a CI runner is not a kernel crash, power loss, storage-controller cache loss, host loss or production durability proof.

## 23. DEP-01 synchronized SQLite lock-contention experiment

- This is a second experiment attached to the existing concurrent-writer hypothesis, not a third hypothesis.
- Experiment: `native:sha256:f74d04ca0b196fe950370d8c27e801b9c20e1291971f30c16dcbff01ee02a881`.
- Exact tested source commit: `708b6b6ab950722c87099115c92a35e204d48a61`; test blob `3bb36e03caeafda880b9b00dfbda116daaf28764`.
- Workflow Run #48 / `51067739869`; Job `157680108068`.
- Both writer processes rendezvous immediately before `BEGIN IMMEDIATE`; one holds the acquired transaction for 0.15 seconds.
- 10/10 rounds measured a writer lock wait of at least 0.10 seconds.
- 20/20 graph writes and 20/20 exact readbacks passed; no lost snapshots.
- Result summary SHA-256: `c87775a98e432fee3a35f92218166a68ef7a323de23278fe54bd4d0dcd34de62`.
- This removes the earlier ambiguity about whether writer processes actually overlapped at the transaction boundary. It still proves only SQLite lock serialization on the CI runner filesystem.

## 24. UITS identity validation failures retained

- Runs #46–#47 rejected the second crash-window hypothesis, experiment and evidence records because the hand-authored `native_id` fields did not match the deterministic PRR UITS identity builder.
- Root cause: the UITS-native identity reference was correct for the intended key, but the stored `identity.native_id` value had been copied from the hypothesis/experiment natural-key digest instead of the builder's derived `PRR-REC-` value.
- Correction: all three `identity.native_id` values were recomputed from `build_uits_identity()` semantics and corrected in the registries. No validator was weakened or bypassed.
- The failed runs remain negative evidence. The latest exact-head validation after this correction is pending; do not infer PASS from the earlier run #48 because it preceded the second hypothesis registry updates.

## 25. Current PRR counters

- Registered / unique hypotheses: **2 / 2**.
- Executed experiments: **3**.
- Historical attempt records: **5**.
- Independent verdicts: **0**.
- Completed 100-hypothesis batches: **0**.
- UITS namespace/authority approval: PENDING.
- NCVES Level 4: **NOT ACCEPTED**. Level 5 remains closed.


## 26. 148-case semantic review triage

**Artifact:** `PRR_148_SEMANTIC_REVIEW_TRIAGE_v0.1.json`  
**Schema:** `PRR_148_SEMANTIC_REVIEW_TRIAGE_SCHEMA.json`

- Frozen-register cases covered: **148/148** (138 NCGS obligation cases + 10 NCGS core-principle cases).
- Exact source bindings: frozen Master Test Register v0.3.2, NCGS atomization v0.4 and canonical NCGS Rev0.3.2 snapshot; each binding includes exact commit and Git blob SHA.
- Current atomization v0.4: 138 source candidates, 281 atoms, 60 candidate ambiguity flags, 64 atom ambiguity flags, 101 atoms with normative strength UNSPECIFIED, 259 atoms whose actor is not explicit in the candidate, 130 obligation cases with review questions, and 281/281 applicability statuses pending independent context review.
- The 148 test procedures are semantic source-review tasks over the NCGS meta-contract. They are **not 148 software SUT functions**. Forcing them through a product-function runner would misclassify the test intent. The triage records explicitly classify them as `SEMANTIC_SOURCE_REVIEW_TASK_NOT_A_SOFTWARE_SUT_FUNCTIONAL_TEST`.
- The artifact is preliminary Engineering triage only. It does not issue PASS/FAIL, normative interpretations, independent semantic verdicts or acceptance. All 148 independent verdicts remain PENDING.
- A stale-baseline discrepancy was found: earlier source-anchor review v0.1 reported 283 atoms / 103 UNSPECIFIED from an older atomization version; current adapter/register uses v0.4 with 281 atoms / 101 UNSPECIFIED. Both source-bound records are retained; current counts are bound to v0.4 blob `3d906d58ecfb42e1aee48a48d3686554c4047d10`.
- Historical attempt ledger now contains **6** records, including the stale atomization baseline finding and its non-repeat rule.
- The new Draft 2020-12 schema and regression test validate all 148 unique test IDs, the 138/10 split, source bindings, review-only classification and zero independent verdicts.

This triage makes the remaining work explicit: the Independent Auditor must perform the 148 semantic reviews from the pinned source, not merely rerun Engineering's parser or fixture generator.


## 27. Final exact-head validation for historical import, DEP-01 experiments and 148-case triage

- Research branch: `research/ncves-prr-history-import-20261222`.
- Exact source head validated: `458459e239d45f70906d05fca89a0f85c18903e1`.
- Push workflow Run #61 / `51068717581`: **SUCCESS**.
- Registry/schema validator: **PASS**, `errors=[]`.
- UITS regression suite: **28/28 PASS**.
- PRR suite: **27/27 PASS**.
- Historical attempt ledger: six records; separate Draft 2020-12 schema test PASS.
- 148-case semantic triage: 148 unique test IDs; 138 obligation + 10 principle cases; exact source bindings; all remain Engineering pre-triage / independent review pending.
- DEP-01 research: 2 unique hypotheses, 3 executed experiments, all Engineering-supported only; independent verdicts 0.
- PR #225 remains OPEN / DRAFT / NOT MERGED, stacked on PR #224.
- NCVES Level 4 remains **NOT ACCEPTED**; Level 5 remains closed.


## 28. Current 250-case exact-head research preflight and trusted-workflow boundary

- Non-normative research workflow: `.github/workflows/ncves-prr-research-preflight.yml`.
- Exact source head for Research Preflight Run #1: `06878fdb4d4c8eaaec861b830a1f9716cf25e43b`.
- Workflow Run #1 / `51070321720`; artifact ID `17550314447`; artifact SHA-256 `ab0c17f8eb4d090686d8df2b72109d5cd82cba27d7d520c0b41cedfd54807778`.
- Structural preflight: **250/250 PASS**, 0 structural failures.
- Functional classes on this exact current run: 85 SUT_EXECUTED (84 pending independent oracle plus DEP-01), 17 CONTROL_OBSERVED, 148 SOURCE_CAPTURE_ONLY.
- Functional independent verdicts: **0**. 17 control semantic reviews remain pending; 148 NCGS semantic reviews remain pending.
- Functional execution report SHA-256: `79436647dd9e1e72f1affcedfdde7fe4bbd8919848cce0a8912e5799c6bb536d`.
- Preflight report SHA-256: `be16faeb9bc6af14a1ed847e57640c82da76ea45ac0b50f27f3ae7a65ad1e247`.
- Level 2 failed closed with `HostContextTrustError`: the GitHub OIDC `workflow_ref` claim did not match the authorized protected preflight workflow. This research-only mirror is not an authorized trusted workflow and cannot issue Level-2 acceptance. Level 3 and the 84-case reference replay were skipped in Run #1.
- The protected `.github/workflows/ncves-rev03-preflight.yml` was restored to its exact pinned Git blob `e9a46dd6833e89c4a3e7ebe8837bf34c9796754c`. The source-pin rejection is recorded as historical attempt 7. No manifest or contract pin was weakened.
- Research Preflight Run #2 moves the non-authoritative 84-case Engineering reference replay before the Level-2 trust gate so candidate oracle results can be captured without bypassing Level 2. Level 2 remains expected to fail closed under the untrusted research workflow identity.
- The new research workflow is an explicit non-normative mirror for Engineering experiments only. It cannot replace the protected workflow or confer trusted host capability.

## 29. Current counters after protected-workflow finding

- Unique hypotheses: **5**.
- Executed experiments: **7**.
- Historical attempt records: **7**.
- Independent verdicts: **0**.
- NCVES Level 4: **NOT ACCEPTED**; Level 5 remains closed.


## 30. Exact-head 84-case Engineering reference oracle replay

- Hypothesis: `native:sha256:defe650dc0b62b6da415fabb805c7e001632b016cf1fdd536ee74c337154d638`.
- Experiment: `native:sha256:bc5b02ea6a335e1594180205c0a0fdd3da750fec09fe935ac3e4769a11f37f17`.
- Exact source commit: `f9f75122cc26771e7686af73a623ae2995deb495`.
- Workflow Run #2 / `51070591910`; Job `157689864031`.
- Artifact ID `17551649927`; ZIP SHA-256 `8d2266f9be6c1209321b559a5e69f85be388e7af9324f4dcc798e0cd55b57356`.
- Functional execution report SHA-256 `41d339f4cb407630a6cdc9b568c95d0c67bec83ea63b62ebb646141df3174b5f`.
- Exact Engineering reference oracle source: `l4_reference_oracle.py`, Git blob `70f1068d6d51b220c510917e541e2f8f7e9db6e6`; it imports neither the production engine nor the functional adapter.
- Results: **84/84 Engineering reference matches**, 0 mismatches, 0 validation errors.
- Family coverage: PHASE 14, GATE 12, AC 22, DEP 2, FINDING 10, COMP 20, GOV 4.
- Committed result: `PRR_84_ENGINEERING_ORACLE_REPLAY_v0.1.json`, blob `f12d92841ed0002bff00554ebf16546ccd89267a`, SHA-256 `0ed4109e2ae88921d05b9faa330aac867dd73ea4d4d802579f0370dbe3a24b3b`.
- The replay uses the same source-pinned fixtures and SUT observations as the Engineering runner. It is an Engineering differential cross-check, **not an Independent Auditor oracle**. Independent verdicts remain 0/84; all 84 require Auditor-authored or Auditor-approved expected results and independent reproduction.
- The new Draft 2020-12 schema and regression test validate all 84 unique case records, family counts, exact source pins and the fail-closed independence boundary.
- Exact PRR validation head `448c491f1ddc8e0f3a93a2dbe1c32c80cd810d19`, Run #78 / `51071693732`: SUCCESS; UITS 28/28 PASS; PRR 28/28 PASS; registry validator errors=[].

## 31. Current research counters and acceptance boundary

- Registered / unique hypotheses: **3 / 3**.
- Executed experiments: **4**.
- Historical attempt records: **7**.
- Engineering reference oracle replayed: **84/84**.
- Independent functional/semantic verdicts: **0**.
- Level 2: NOT ACCEPTED under the non-authoritative research workflow identity.
- NCVES Level 4: **NOT ACCEPTED**; Level 5 remains closed.


## 32. Exact-head 249-case Engineering reference replay

- Research branch: `research/ncves-prr-history-import-20261222`.
- Exact source SHA: `3617b3829f53c7d368fdd8ca2fb7099f0729683d`.
- Workflow Run #9 / `51082609991`; Job `157731443747`: **SUCCESS**.
- Artifact ID: `17557226554`; ZIP SHA-256: `de251d703f550d7d48cbca0a572f5ebce874a921dc9f1f1e6f6aaaadf8f03d16`.
- Functional report SHA-256: `d8d7e68b5d4c20d15bb987795593eb4ee970f2f524200a087c8f0597e11b4a68`.
- Replay output: `NCVES_REV03_ENGINEERING_REFERENCE_REPLAY_249_v0.1.json`; SHA-256 `ede13399df949153035d97767c869c64815360ce9269d6a8de763de0d8adc1e5`.
- Results: **249/249** candidate matches, 0 mismatches: 84 SUT reference comparisons, 17 control safe-state comparisons, 138 obligation structural checks and 10 principle structural checks.
- Draft 2020-12 schema validation: PASS.
- Independent verdicts: **0**. Engineering reference remains common-mode and non-independent; 17 checks do not prove locator semantics, and 148 checks do not prove normative semantic correctness or applicability.
- Level 2 expected fail-closed on untrusted `workflow_ref`; Level 3 expected blocked because no Level-2 report was issued. Neither gate was bypassed.

## 33. Exact NCGS source excerpt reconstruction

- Hypothesis: `native:sha256:c05545aa71211ca8f73cd6a240c3cf5f522243dd508cb3fd5803be1a3ff9a551`.
- Experiment: `native:sha256:5a0e98669436313c9761d9f1d8dd60d05a582d340a9e25718a81a6d236a8ba22`.
- Exact source SHA: `3617b3829f53c7d368fdd8ca2fb7099f0729683d`.
- NCGS source blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`; atomization v0.4 blob: `3d906d58ecfb42e1aee48a48d3686554c4047d10`.
- Generated report: `NCVES_REV03_NCGS_EXACT_EXCERPT_RECONSTRUCTION_v0.1.json`; SHA-256 `ae737d38ca17634bbe929af35fc9433c91e3d3d27f5bada703414e713f70912a`.
- Results: 138/138 candidate source lines exact; 113/113 explicit normative-keyword source lines covered; 281/281 atom IDs unique; 281/281 excerpt alignments unique; 64 excerpts restored from exact source bytes; 0 unresolved.
- Examples corrected: `ATRISK` → `AT_RISK`; `spechash` → `spec_hash`; `DERIVESFROM` → `DERIVES_FROM`; `submitforreview` → `submit_for_review`; `metahash` → `meta_hash`.
- v0.4 was not modified. The reconstruction is a separate non-normative candidate overlay; no normative interpretation was changed.
- Dedicated tests: 5/5 PASS; full Run #9 also passed 567 roadmap tests, 89 PRR tests and 250 Level-4 acceptance tests.
- Remaining semantic gaps: 259 actor fields remain unspecified; 281 applicability statuses remain pending; independent semantic verdicts remain 0. The source-fidelity correction does not itself accept any of the 148 cases.


## 34. Exact-head PRR registry and evidence validation after 249-case replay and NCGS excerpt correction

- Exact branch head validated: `70b7459b5a0422f9aa5ec0b2d13fdba3189a5a6f`.
- PRR Validation Run #108 / `51085371696`: **SUCCESS**.
- Job: `157741051558`.
- Registry/Draft 2020-12 validation: **PASS**, `errors=[]`.
- UITS regression suite: **28/28 PASS**.
- PRR adversarial/duplicate suite: **33/33 PASS**.
- Python module compilation: PASS.
- Validated state: 4 unique hypotheses, 6 executed experiments, 7 historical attempts, 0 independent verdicts.
- New hypothesis #4, both new experiments, both evidence records, UITS-derived identity references and duplicate-index entry passed registry consistency and identity recomputation.
- PR #225 remains OPEN / DRAFT / NOT MERGED. The PRR validation does not confer Auditor trust, independent verdicts, UITS namespace approval or Level-4 acceptance.


## 35. Exact-head 148-case Independent Auditor semantic review packet

- Hypothesis: `native:sha256:d696ae8647a997ab1d8158bc8c96e63496c597062e36ed50af3875c317a58983`.
- Experiment: `native:sha256:591734a2d13f06685656e99d5f7869b1ce10a8dbe1ae769677fcc954ac3aaa4b`.
- Exact source SHA: `4b69da97803802c4c790e280365fb8fef8cf1ef2`.
- Research Preflight Run #11 / `51086963879`; Job `157746603209`: **SUCCESS**.
- Artifact ID: `17560185103`; ZIP SHA-256: `65897341677638e9d0e643a50c99cd35d47994bd3c6bf62bc7949bd203f9584b`.
- Generated packet: `NCVES_REV03_148_SEMANTIC_REVIEW_PACKET_v0.1.json`; SHA-256 `6c0c82dd5020aaf143342dec673f2851c29d7548d298f330f2bccfc2cf836bfd`.
- Packet coverage: 148/148 unique cases, 138 obligations, 10 principles, 281/281 unique atom records, 64 corrected excerpts, 0 unresolved mappings.
- All 148 semantic verdicts remain `PENDING_INDEPENDENT_AUDITOR`; 259 actor fields remain unspecified and 281 applicability statuses remain pending.
- Draft 2020-12 schema validation: PASS; dedicated packet regression tests: 5/5 PASS.
- This is a complete review handoff packet, not semantic execution or acceptance. It does not change the frozen register or issue any independent verdict.
