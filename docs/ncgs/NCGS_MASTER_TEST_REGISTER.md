# NCGS Master Test Register

Register ID: NCGS-MTR-001
Revision: 0.2.0
Scope: holistic research tranche HRA-001 — document-control coherence, schema strictness, date/time formats, acceptance-ID integrity, relation model, approval artifacts and lifecycle bootstrap
Status: DRAFT / NOT FROZEN

| Test ID | Class | Finding | Fixture / action | Expected result | Oracle | Result / execution scope |
|---|---|---|---|---|---|---|
| NCGS-T-001 | MANDATORY | F-002 | Exhaust state × defined event × target combinations | Only the 19 §24.3 rows pass | Independent literal transition matrix | PASS — EAX local exact-content run; schema row matrix also PASS in Documents CI |
| NCGS-T-002 | MANDATORY | F-002 | DRAFT / approve / ACTIVE | Rejected by schema and semantic oracle | JSON Schema + semantic oracle | PASS — EAX local and Documents CI |
| NCGS-T-003 | MANDATORY | F-003 | INITIALIZE null→DRAFT, sequence 1, no parent hash | Accepted only under candidate policy | Schema + oracle | PASS — EAX local and Documents CI |
| NCGS-T-004 | MANDATORY | F-003 | INITIALIZE null→ACTIVE | Rejected | Schema + oracle | PASS — EAX local and Documents CI |
| NCGS-T-005 | MANDATORY | F-003 | TRANSITION_REJECTED ACTIVE→DRAFT | Rejected; state remains ACTIVE | Schema + oracle | PASS — EAX local and Documents CI |
| NCGS-T-006 | MANDATORY | F-002 | Approval with open BLOCKING conflict | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-007 | MANDATORY | F-002 | AI/MIXED approval without valid human attestation | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-008 | MANDATORY | F-002 | Activation without valid baseline or hard prerequisites | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-009 | MANDATORY | F-002 | Timeout escalation without exceeded SLA or required refs | Rejected; no state change | Guard oracle | PASS — EAX local only |
| NCGS-T-010 | MANDATORY | F-002 | Deprecation without owner/sunset/migration path | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-011 | MANDATORY | F-002 | Supersession without active successor and migration records | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-012 | MANDATORY | F-002 | Withdraw APPROVED without impact record | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-013 | MANDATORY | F-001 | Change approval status only | Normative spec_hash remains unchanged because status is external | Exact-byte hash comparison | NOT EXECUTED |
| NCGS-T-014 | MANDATORY | F-001 | Change normative text | New revision and spec_hash required | Exact-byte hash comparison | NOT EXECUTED |
| NCGS-T-015 | MANDATORY | F-004 | AC-022 pilot baseline before AC-018 approved baseline | Provisional manifest distinguishable and non-active | Adoption-path inspection / pilot fixture | NOT EXECUTED |

## Exact test runs

- EAX local run NCGS-LIFECYCLE-LOCAL-001: 15 test methods PASS; 972 state/event/target combinations; local-only; Python 3.13.5 / jsonschema 4.26.0. Full stdout/stderr caveat is retained in docs/ncgs/evidence/NCGS_LIFECYCLE_LOCAL_001.txt.
- Documents PR run 49139424769 on exact commit aa230554a5ca307fe2f27337c8ec973f37d53bbc: SUCCESS; 12 tests in 0.213 seconds.
- Documents push run 49139419114 on the same exact commit: SUCCESS; 12 tests in 0.157 seconds.
- Documents CI tests schema and contract structure only. It does not execute the EAX semantic guard oracle or append-only event-chain/hash verifier.

This register is not frozen. NCGS-AC-016 remains NOT EXECUTED because event-chain integrity and full semantic/authority checks are incomplete.


## Holistic test expansion — HRA-001

| Test ID | Class | Finding | Fixture / action | Expected result | Oracle | Result / execution scope |
|---|---|---|---|---|---|---|
| NCGS-T-016 | MANDATORY | F-006 | Inspect §9 against §§24.4/28.2 and proposed §29.1 | One unambiguous immutable document-control rule | Whole-clause cross-reference review | VERIFIED IN PROPOSAL; CI checks amendment marker only |
| NCGS-T-017 | MANDATORY | F-008 | Supply invalid values to every declared date/date-time field (12 fields) | Every invalid value rejected | Draft 2020-12 FormatChecker with pinned format extras | PASS — Documents PR/push CI; 13 tests |
| NCGS-T-018 | MANDATORY | F-009 | Parse only AC table rows; compare raw ID count to unique count and expected range | Duplicates, gaps and out-of-range IDs rejected | Anchored Markdown table-row parser | PASS — Documents PR/push CI; failed earlier parser attempt retained |
| NCGS-T-019 | MANDATORY | F-007 | Add an undeclared property to each of 11 nested object schemas | Current schemas' actual permissiveness is reproduced and recorded | Draft202012Validator against exact source schema snapshot | EXECUTED — 11/11 counterexamples accepted; confirms gap, not conformance |
| NCGS-T-020 | MANDATORY | F-010 | Compare relation item schema fields with §24.2 required edge data | Missing source/target requirement IDs and exit_condition detected | Structural schema inspection | EXECUTED — GAP OBSERVED |
| NCGS-T-021 | MANDATORY | F-011 | Inspect all seven schema files for approval-decision record schema | Absence is explicit and recorded | Complete schema-directory inventory | EXECUTED — ABSENT |
| NCGS-T-022 | MANDATORY | F-012 | Inspect live Documents PR tree for metadata sidecar and events directory | Presence/absence is observed; no approval inferred | Recursive Git tree plus exact path reads | EXECUTED — ABSENT; current approval/activation not established |
| NCGS-T-023 | MANDATORY | Contract graph | Resolve every registered contract/requirement edge and detect dangling refs/cycles | Complete graph report with exact evidence | Independent graph oracle | PARTIAL — relation/graph candidate oracle unit tests PASS (E-034/E-054/E-056); complete registered-graph evaluation NOT EXECUTED. |
| NCGS-T-024 | MANDATORY | AC-016 | Verify event sequence, event hashes, authorization, crash/retry and projection invariants | Tamper/reorder/truncate/replay rejected | Independent append-only chain verifier | PARTIAL — chain/store/witness component tests PASS (E-059/E-060/E-061/E-066/E-068); end-to-end AC-016 NOT EXECUTED. |
| NCGS-T-025 | MANDATORY | AC-017 | Execute RFC 8785 vectors across independent implementations | Identical canonical bytes and hashes | Cross-implementation JCS oracle | PASS — E-059; Python/Node JCS parity in same Ubuntu CI environment. Cross-OS/runtime conformance NOT EXECUTED. |
| NCGS-T-026 | MANDATORY | AC-019/020/021 | Exercise evidence revocation, delegation expiry/revocation and human attestation | Invalid/revoked/stale records fail closed | Independent semantic/security oracle | PARTIAL — human-attestation candidate checks PASS (E-040/E-059); evidence revocation and delegation expiry/revocation NOT EXECUTED; AC-019/020/021 remain open. |
| NCGS-T-027 | MANDATORY | AC-018/022 | Generate bootstrap and approved baseline with two pilot contracts | Deterministic manifest; no inferred ACTIVE state | Independent baseline generator/verifier | PARTIAL — bootstrap model/schema candidate checks PASS (E-030/E-040); no real two-pilot execution or final baseline instance; AC-018/022 NOT EXECUTED. |

Register status remains DRAFT / NOT FROZEN. The new tests are an expansion of the current finite research tranche; final test inventory and closure criteria have not been frozen. A reproduced schema counterexample is not a passing conformance result.


| NCGS-T-028 | MANDATORY | F-006 / D-012 | Check §27 heading and revision identity table agree on 0.3.2 | Heading and table identify the same revision | Source text assertion in Documents CI | PASS — push run 49148371499 and PR run 49148376907; 13 tests |
| NCGS-T-029 | MANDATORY | F-013 | Finite-state model of AC-018/AC-022 where AC-022 baseline validation means final AC-018 manifest | No pre-approval path; record result as conditional counterexample only | Explicit assumption-labelled finite-state reachability model | EXECUTED — conditional deadlock reproduced; EAX PR/push CI PASS, 234 tests |
| NCGS-T-030 | OWNER DECISION | F-013 | Compare bootstrap options A/B/C, exact revision binding and provisional/final baseline semantics | Explicit owner decision and revised normative contract | Human owner decision | NOT EXECUTED / OWNER REVIEW REQUIRED |

| NCGS-T-031 | MANDATORY | F-013 | Preserve Rev0.2.0-only exception for Rev0.3.2 | No approval/activation path under final-manifest interpretation | Finite-state reachability model | PASS — E-030; finite-state candidate model only; no owner policy selected. |
| NCGS-T-032 | MANDATORY | F-013 | Retarget exception without defining candidate baseline | No path under final-manifest interpretation | Finite-state reachability model | PASS — E-030; finite-state candidate model only; no owner policy selected. |
| NCGS-T-033 | MANDATORY | F-013 | Define provisional candidate baseline without retargeting exception | No Rev0.3.2 approval/activation path | Finite-state reachability model | PASS — E-030; finite-state candidate model only; no owner policy selected. |
| NCGS-T-034 | MANDATORY | F-013 | Combine one-time retargeting with distinct provisional/final baselines | Reachable path only in exact order candidate → pilots → owner approval → final manifest → activation | Finite-state reachability model | PASS — E-030; finite-state candidate model only; no owner policy selected. |
| NCGS-T-035 | MANDATORY | F-013 | Later revision cannot inherit one-time exception | No path for 0.3.3 using 0.3.2-only exception | Finite-state reachability model | PASS — E-030; finite-state candidate model only; no owner policy selected. |

HRA-003 execution evidence: EAX push run 49169993981 / job 151258320860 SUCCESS; 241 tests in 0.151s. EAX PR run 49170001674 / job 151258344508 SUCCESS; 242 tests in 0.133s. All seven NCGS bootstrap variant tests passed in both runs. The full-suite count differs by one: PR log includes one additional existing GigaChat runner test absent from push log. This is an unresolved suite-collection discrepancy; it does not affect the seven F-013 test outcomes, but full-suite reproducibility is not yet established.

HRA-003 evidence-register follow-up: exact EAX head `523db0837d19b385b60d16e2930e69a46670e35c`; push run 49170158848 SUCCESS, 241 tests in 0.173s; PR run 49170165747 SUCCESS, 244 tests in 0.176s. All seven `test_ncgs_bootstrap_variants` tests passed in both. The PR log contains three additional existing GigaChat runner tests absent from the push log. The cause is not yet established; do not claim deterministic full-suite collection.

| EAX-CI-T-001 | MANDATORY | EAX-CI-F-001 | Verify workflow path filters cover all script/test sources; inspect emitted checkout SHA on push and PR; verify test discovery runs on checked-out tree | Script-only changes trigger audit; push SHA equals pushed commit; PR SHA is explicitly identified as merge ref with head/base SHAs | Workflow source review + Actions logs + Git ref comparison | CORRECTION COMMITTED; EXACT-HEAD CI PENDING |

| NCGS-T-036 | MANDATORY | F-010 | Candidate relation schema meta-validation | Draft 2020-12 schema validates | Draft202012Validator.check_schema | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-037 | MANDATORY | F-010 | Remove each of source_requirement_id, target_requirement_id, exit_condition | Each missing field is rejected | Candidate JSON Schema | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-038 | MANDATORY | F-010 | Empty each newly required relation field | Empty values are rejected | Candidate JSON Schema | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-039 | MANDATORY | F-010 | target_revision semver positive/negative vectors | Valid semver accepted; latest and partial versions rejected | Candidate JSON Schema | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-040 | CONDITIONAL | F-010 | Omit dependency_type | Candidate preserves optionality pending normative interpretation | Candidate JSON Schema | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-041 | CONDITIONAL | F-010/F-007 | Probe undeclared nested relation property | Candidate does not silently close nested extension policy | Candidate schema structural assertion | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-042 | MANDATORY | F-010 | Valid version-pinned relation graph | No graph errors | Independent relation graph oracle | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-043 | MANDATORY | F-010 | Unknown source requirement ID | SOURCE_REQUIREMENT_NOT_FOUND | Independent relation graph oracle | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-044 | MANDATORY | F-010 | Unknown target requirement ID | TARGET_REQUIREMENT_NOT_FOUND | Independent relation graph oracle | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-045 | MANDATORY | F-010 | Target contract exists only at another revision | Exact target revision is reported missing | Independent relation graph oracle | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-046 | MANDATORY | F-010 | Duplicate relation_id across two source records | Global duplicate is reported | Independent relation graph oracle | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-047 | MANDATORY | F-010 | HARD_PREREQUISITE two-node cycle | SCC is reported | Independent Tarjan SCC oracle | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-048 | MANDATORY | F-010 | Non-hard relation cycle | Must not be misclassified as hard-prerequisite cycle | Independent Tarjan SCC oracle | PASS — E-034; relation schema/oracle candidate tests only; not normative. |
| NCGS-T-049 | MANDATORY | F-010 | HARD_PREREQUISITE self-loop | Singleton SCC self-loop is reported | Independent Tarjan SCC oracle | PASS — E-034; relation schema/oracle candidate tests only; not normative. |

### EAX-CI-T-001 execution event

PASS / VERIFIED on EAX commit `1b4c4b5a658940b89a8e088a45283bd907a8efbb`. Push run 49170885239/job 151261169290 completed SUCCESS (241 tests); checked-out SHA was exactly 1b4c4b5a658940b89a8e088a45283bd907a8efbb. PR run 49170891070/job 151261188192 completed SUCCESS (245 tests); checked-out merge SHA b9742843b01cd3e743d0905b1f8cbbae195ade92, PR head 1b4c4b5a658940b89a8e088a45283bd907a8efbb, PR base 5a913d3b42721c7be047d9f1177a9f023a0c4c2c. Workflow source review confirms both path filters include `.github/scripts/**`. The isolated script-only trigger path was not independently event-simulated.

| NCGS-T-050 | MANDATORY | F-010 | 1,200-node hard-prerequisite chain | SCC analysis completes without recursion-depth failure and reports no cycle | Iterative Kosaraju SCC oracle | PASS — E-034; relation schema/oracle candidate tests only; not normative. |

### NCGS-T-036..T-050 execution event

PASS on EAX branch head `ff3445eda8f47fcf6180abca3ae9c3b8b99b8313`: push run 49171734825/job 151263880276 SUCCESS, 256 tests in 0.190s; PR run 49171742621/job 151263903260 SUCCESS, 264 tests in 0.164s. All 15 `test_ncgs_relation_oracle` methods passed in both, including the 1,200-node chain test. Push checked out exact branch head. PR checked out merge commit `310eb6561de401fa98cbeff10f3e00778c73c344` with actual first parent `1301c95df04aa909749b06ac770e5e203fe66951` and second parent branch head. The event payload base SHA was `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`, which differs from actual merge parent. Eight additional existing GigaChat tests are present in merge tree compared with branch head. This is a source-tree delta, not a flaky collection claim.

### NCGS-T-037/038 correction execution event

The failed whitespace-only probes from commit `4b86f26066077846246f85848604f75643b3b5c5` are retained in E-033. The corrected schema now rejects whitespace-only values. All six relation-string probes pass in both successful `ff3445e` runs.

### EAX-CI-T-002 first execution event — INCOMPLETE

On commit `ad1890b7c08ae2753cc8d3356eabec538ea2bba3`, push run 49171999865/job 151264711241 SUCCESS (256 tests), PR run 49172004520/job 151264726405 SUCCESS (264 tests). However, checkout depth was 1; `CHECKED_OUT_PARENTS` contained only the current SHA in both runs. The PR merge parents were therefore not exposed by the workflow log. The workflow now sets fetch-depth 2; rerun required. Test T-002 remains pending.

### EAX-CI-T-002 final execution event — PASS

Verified on EAX head `d10f6c503fb86af73df92e63bbc2f71bb361aa60`. Push run 49172189230/job 151265324171 SUCCESS (256 tests, 0.201s): checkout SHA d10f6c... and parent ad1890.... PR run 49172194243/job 151265340156 SUCCESS (266 tests, 0.129s): checkout merge SHA d1202e... and parents 46ffe107036aee3b8078387722dc10f7a75d6b98 + d10f6c.... Git Data API commit object confirms those exact parents. PR_EVENT_BASE_SHA 5a913d... is retained as event snapshot, not misreported as actual merge parent. All 15 relation tests passed in both runs. EAX-CI-F-002: CORRECTED / VERIFIED.

| NCGS-T-051 | MANDATORY | F-011 | Validate approval-decision schema meta-schema | All candidate schemas valid Draft 2020-12 | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-052 | MANDATORY | F-011 | Require decision identity, exact contract/revision/spec_hash and owner | Missing any binding field is rejected | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-053 | MANDATORY | F-011 | Reject decision_type other than APPROVE | REJECT value invalid in approval-only schema | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-054 | MANDATORY | F-011 | Scope REQUIREMENT_SET requires nonempty requirement_ids | Incomplete scope invalid | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-055 | MANDATORY | F-011 | Signature envelope validates Ed25519 shape | Wrong algorithm rejected; cryptographic verification not claimed | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-056 | MANDATORY | F-011 | Approval event requires owner_decision_ref and owner_decision_sha256 | Either missing field invalid | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-057 | MANDATORY | F-011 | Exact approval decision/event binding positive vector | No semantic binding errors | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-058 | MANDATORY | F-011 | Decision artifact byte digest mismatch | DECISION_DIGEST_MISMATCH | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-059 | MANDATORY | F-011 | Decision reference mismatch | DECISION_REFERENCE_MISMATCH | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-060 | MANDATORY | F-011 | Contract revision mismatch | REVISION_MISMATCH | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-061 | MANDATORY | F-011 | Approver actor mismatch | APPROVER_ACTOR_MISMATCH | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-062 | MANDATORY | F-011 | Approver absent from authority snapshot | APPROVER_NOT_AUTHORIZED | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-063 | MANDATORY | F-011 | Approval event timestamp precedes decision | APPROVAL_EVENT_PRECEDES_DECISION | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-064 | MANDATORY | F-011 | AI/MIXED author requires matching human attestation | Missing or mismatched attestation rejected | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-065 | MANDATORY | F-011 | Approval event actor type/state/event guard | AI actor or non-approve event rejected | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-066 | MANDATORY | F-011 | Initial bootstrap manifest schema requires bootstrap_approval | Missing object invalid | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-067 | MANDATORY | F-011 | Bootstrap manifest binds exact decision and APPROVED event | No semantic binding errors | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-068 | MANDATORY | F-011 | Bootstrap decision digest mismatch | BOOTSTRAP_BINDING_MISMATCH | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-069 | MANDATORY | F-011 | Manifest transition_head equals approved event | Mismatch rejected | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-070 | MANDATORY | F-011 | Approved bootstrap contract cannot appear active before AC-018 gate | Premature active membership rejected | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-071 | MANDATORY | F-011 | Manifest has exactly one matching contract/revision/spec_hash entry | Zero or duplicate entries rejected | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-072 | MANDATORY | F-014 | Current reject event without owner_decision_ref | Counterexample: current schema accepts event; finding F-014 | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |
| NCGS-T-073 | MANDATORY | F-011 | Current baseline manifest schema omits bootstrap_approval | Current schema gap confirmed | Candidate schema / independent approval-binding oracle | PASS — E-040; approval-decision/event/bootstrap candidate tests only; cryptographic signature and authority registry verification not implemented. |

### HRA-005 first execution failure preserved

EAX commit `74694caa2cee7ac17affb02b39296caf1cd3c957`: push run 49172895336/job 151267589693 FAILED (276 tests, 2 FileNotFoundError errors); PR run 49172903005/job 151267614265 FAILED (286 tests, same 2 errors). The tests referenced a non-existent nested `Rev0.3.2-candidate-02/schemas` directory. The exact source manifest stores baseline schema under `docs/ncgs/source/schemas` and transition-event schema at `docs/ncgs/candidate/contract-transition-event.schema.json`. Test paths have been corrected to these manifest-declared locations. No test removed.

### HRA-005 initial CI event — 22 of 23 planned test methods

On EAX head `59a458eeffe9f3be4c5bc563ae743effb4fa798a`: push run 49173257519/job 151268760280 SUCCESS (278 tests, 0.266s); PR run 49173262953/job 151268778758 SUCCESS (288 tests, 0.280s). All 22 approval-binding methods present at that head passed in both. Source paths now resolve from the exact source-manifest-declared locations. Register reconciliation found T-069's transition_head negative method was not yet present; it has now been added in the next test-source blob and remains pending exact-commit execution. The initial source-path failures E-038 remain preserved.

### NCGS-T-051..T-073 execution event — PASS

Verified on EAX head `2390537f8efd556a067781d4f98206b7b9b138ef`: push run 49173447680/job 151269374369 SUCCESS (279 tests, 0.401s); PR run 49173454756/job 151269397877 SUCCESS (289 tests, 0.273s). All 23 approval-binding tests passed in both, including T-069 transition_head equality and T-072 current-schema reject counterexample. Push checkout SHA equals head. PR merge SHA `3a297c49981067cbbfde748222dba4380dcb7ede` has parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `2390537f8efd556a067781d4f98206b7b9b138ef`; Git Data API confirms. PR event base `5a913d...` remains separately labelled.

| NCGS-T-074 | MANDATORY | F-012 | Documents tree inventory is recursive and not truncated | Path count equals captured complete tree count | Snapshot inventory test | PASS — E-043; complete captured Documents tree inventory only; adoption gate remains unsatisfied. |
| NCGS-T-075 | MANDATORY | F-012 | Metadata sidecar presence | Snapshot classifies all .meta.json files; expected observed count is zero | Inventory classifier | PASS — E-043; complete captured Documents tree inventory only; adoption gate remains unsatisfied. |
| NCGS-T-076 | MANDATORY | F-012 | Distinguish event schema from event records/catalogue | One event schema is present; no event instances/catalogue paths | Inventory classifier | PASS — E-043; complete captured Documents tree inventory only; adoption gate remains unsatisfied. |
| NCGS-T-077 | MANDATORY | F-012 | Generated baseline manifest and pilot validation artifacts | No manifest instance or pilot report in snapshot | Inventory classifier | PASS — E-043; complete captured Documents tree inventory only; adoption gate remains unsatisfied. |
| NCGS-T-078 | MANDATORY | F-012 | NCGS schema inventory | Exactly seven schema definitions in source tree | Inventory classifier | PASS — E-043; complete captured Documents tree inventory only; adoption gate remains unsatisfied. |
| NCGS-T-079 | MANDATORY | F-012 | Inspect non-schema JSON artifacts for lifecycle/metadata record fields | Both non-schema JSON files lack event_id, event_hash, owner_decision_ref and meta_hash | Captured content-check evidence | PASS — E-043; complete captured Documents tree inventory only; adoption gate remains unsatisfied. |
| NCGS-T-080 | MANDATORY | F-012 | Source snapshot identity binding | Repository/ref/commit/tree SHA match exact inventory source | Snapshot inventory test | PASS — E-043; complete captured Documents tree inventory only; adoption gate remains unsatisfied. |

### NCGS-T-077 failed execution event — preserved

EAX head `8e0527f1f5389f6b12c84aa298b0c13bc090070b`: push run 49173995255/job 151271138425 FAILED (286 tests, one failure); PR run 49174002827/job 151271162357 FAILED (296 tests, same failure). Root cause: substring matching for "pilot" misclassified the directory `AI-COPILOT-CPP20`. Classifier corrected to token-boundary matching; the test remains unchanged and is rerun pending.

### NCGS-T-074..T-080 execution event — PASS

Verified on EAX head `f03419e69a4a258ede9b59d451382da63663a5a7`: push run 49174217607/job 151271852891 SUCCESS (286 tests, 0.278s); PR run 49174221974/job 151271866715 SUCCESS (296 tests, 0.195s). All seven inventory tests passed in both. The earlier classifier false-positive failure E-042 remains preserved and corrected.

| NCGS-T-092 | MANDATORY | F-007 | Strict and namespaced candidates harmonize duplicate AI provenance definitions | Required/properties/additionalProperties match between contract-record and evidence-bundle in both candidate policies | Candidate schema parity test | PASS — E-046; schema-extension candidate tests only; owner policy remains unselected. |

### NCGS-T-081..T-092 execution event — PASS

Verified on EAX head `c368056bd4211dea5d75c6dcf3c903f6ff17269e`: push run 49175280110/job 151275240510 SUCCESS (298 tests, 0.491s); PR run 49175284981/job 151275255631 SUCCESS (308 tests, 0.434s). All 12 schema-policy tests passed in both. This includes exact 11-open/2-closed inventory, current unknown-property acceptance, strict and namespaced candidate rejection, extension-key validation, 14 schema meta-validations, conditional-fragment preservation, source AI provenance drift characterization, candidate AI provenance parity and signature shape comparison. Push checked out exact head. PR merge checkout `ab4a9a472de19fe130a4c5b3a840df8ea3bffd72` parents 46ffe... + c368056..., Git Data API confirmed. E-045 first parity assertion failure remains preserved.

| NCGS-T-093 | MANDATORY | F-014 | Generic owner-decision schema accepts REJECT/REOPEN/WITHDRAW/REINSTATE | All four decision types validate | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-094 | MANDATORY | F-014 | REJECT-specific decision profile | REJECT accepted; other decision types rejected | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-095 | MANDATORY | F-014 | Owner decision requires exact contract/revision/spec_hash and decision maker | Missing required binding fields rejected | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-096 | MANDATORY | F-014 | Candidate event requires owner decision ref and digest for all four transition types | Each transition valid with both; invalid if either absent | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-097 | MANDATORY | F-014 | Positive owner-decision binding for all four transition types | No semantic errors | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-098 | MANDATORY | F-014 | WITHDRAW permits each seven normative source states | All allowed source states accepted | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-099 | MANDATORY | F-014 | Decision reference mismatch | DECISION_REFERENCE_MISMATCH | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-100 | MANDATORY | F-014 | Decision digest mismatch | DECISION_DIGEST_MISMATCH | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-101 | MANDATORY | F-014 | Contract revision mismatch | REVISION_MISMATCH | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-102 | MANDATORY | F-014 | Decision maker absent from authorized-owner snapshot | DECISION_MAKER_NOT_AUTHORIZED | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-103 | MANDATORY | F-014 | Event timestamp precedes owner decision | OWNER_DECISION_EVENT_PRECEDES_DECISION | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-104 | MANDATORY | F-014 | HUMAN event writer differs from decision maker | HUMAN_EVENT_ACTOR_MISMATCH | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-105 | MANDATORY | F-014 | Event type and decision type mismatch | DECISION_TYPE_EVENT_MISMATCH | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |
| NCGS-T-106 | MANDATORY | F-014 | Current source schema allows all four owner-decision transitions without reference | Counterexample accepted for reject/reopen/withdraw/reinstate | Owner-decision candidate schema / independent oracle | PASS — E-050; owner-decision candidate tests only; trusted authority/signature services not implemented. |

### NCGS-T-093..T-106 execution event — PASS

Verified on EAX head `fe8be2d629bbe3fd6d112ddfb18db179dd5e5a8e`: push run 49176267898/job 151278397373 SUCCESS (312 tests, 0.519s); PR run 49176273031/job 151278412879 SUCCESS (322 tests, 0.394s). All 14 owner-decision tests passed in both. They cover REJECT/REOPEN/WITHDRAW/REINSTATE schema, reference+digest requirements, exact decision/event binding, all seven allowed WITHDRAW source states, authorization snapshot, timestamp order, HUMAN actor binding and current-schema counterexamples. Push checked out exact head; PR merge checkout `ac6f7cd36a40dcc6e6fa97fcbc63553d53b0a4cf` parents 46ffe... + fe8be2..., confirmed by Git Data API.

### NCGS-T-093..T-106 execution event — PASS

Verified on EAX head `a143eeb9448550b0e71b6cfa2250e3d03465b0cf`: push run 49176452134/job 151278976331 SUCCESS (312 tests, 0.878s); PR run 49176460287/job 151278998978 SUCCESS (322 tests, 0.810s). All 14 owner-decision tests passed in both. The exact head includes the candidate schemas, oracle, tests and updated registers.

### NCGS-T-107..T-126 execution event — PASS

Verified on EAX head `f7f45bacafd7fbe7733afa06343fb7c938eceea2`: push run 49177256815/job 151281525860 SUCCESS (332 tests, 0.726s); PR run 49177263838/job 151281549326 SUCCESS (342 tests, 0.889s). All 20 graph-governance tests passed in both. Coverage includes supersession cycles/self-loops and exact cycle membership, configurable reciprocity, hard-prerequisite readiness/bootstrap, lifecycle impact for WITHDRAWN/SUPERSEDED/DEPRECATED, migration and sunset rules, no state mutation, and activation/release blocking. PR merge checkout `df1d352f9e621ee8d19e920c4f262943bae1c057` parents 46ffe... + f7f45..., Git Data API confirmed.

| NCGS-T-127 | MANDATORY | F-010/F-007 | Integrated strict and namespaced schemas pass Draft 2020-12 | Both full contract-record candidates meta-valid | Integrated relation/schema policy tests | PASS — E-056; integrated relation/schema candidate tests only; not normative. |
| NCGS-T-128 | MANDATORY | F-010 | Integrated schemas retain source/target requirement IDs and exit condition | Missing any field rejected | Integrated relation/schema policy tests | PASS — E-056; integrated relation/schema candidate tests only; not normative. |
| NCGS-T-129 | MANDATORY | F-010/F-007 | Strict integrated relation object rejects unknown direct fields | Unexpected field rejected | Integrated relation/schema policy tests | PASS — E-056; integrated relation/schema candidate tests only; not normative. |
| NCGS-T-130 | MANDATORY | F-010/F-007 | Namespaced integrated relation object rejects unknown direct fields | Unexpected direct field rejected | Integrated relation/schema policy tests | PASS — E-056; integrated relation/schema candidate tests only; not normative. |
| NCGS-T-131 | MANDATORY | F-010/F-007 | Namespaced integrated relation object accepts x-* extension | Declared extension accepted | Integrated relation/schema policy tests | PASS — E-056; integrated relation/schema candidate tests only; not normative. |
| NCGS-T-132 | MANDATORY | F-010/F-007 | Namespaced integrated relation object rejects unregistered extension key | Unregistered key rejected | Integrated relation/schema policy tests | PASS — E-056; integrated relation/schema candidate tests only; not normative. |
| NCGS-T-133 | MANDATORY | F-010/F-007 | Integrated schemas preserve AI provenance minLength harmonization | Four fields remain minLength:1 | Integrated relation/schema policy tests | PASS — E-056; integrated relation/schema candidate tests only; not normative. |
| NCGS-T-134 | MANDATORY | F-010 | dependency_type optionality remains explicit in both candidates | Absent dependency_type accepted pending owner resolution | Integrated relation/schema policy tests | PASS — E-056; integrated relation/schema candidate tests only; not normative. |
| NCGS-T-135 | MANDATORY | F-010/F-007 | Integrated relation object boundary is closed in both candidates | additionalProperties:false | Integrated relation/schema policy tests | PASS — E-056; integrated relation/schema candidate tests only; not normative. |

### NCGS-T-107..T-126 corrected-fixture execution event — PASS

Verified on EAX head `08ee40cc12e8eb64de1e7af4c814e339c3bb6b23`: push run 49177495876/job 151282293072 SUCCESS (332 tests, 0.568s); PR run 49177499960/job 151282306410 SUCCESS (342 tests, 0.890s). All 20 graph-governance tests passed after correcting supersession test fixtures to use valid source/target requirement IDs. PR merge checkout `cdd1097eae92d7d7da32150e0a07f90dcdba766c` parents 46ffe... + 08ee40..., Git Data API confirmed.

### NCGS-T-127..T-135 execution event — PASS

Verified on EAX head `351b65676d360899ce35f766c178e15aa5c996b8`: push run 49177737891/job 151283061167 SUCCESS (341 tests, 0.640s); PR run 49177743557/job 151283078163 SUCCESS (351 tests, 0.405s). All nine integration tests and all 15 relation-oracle tests passed in both. PR merge checkout `24b13dd32b7570a5173d8cd07d7048f23ccc1781` parents 46ffe... + 351b656..., Git Data API confirmed.

| NCGS-T-136 | MANDATORY | F-016/AC-017 | RFC 8785 Appendix B binary64 number vectors | All finite vectors canonicalize to exact expected bytes | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-137 | MANDATORY | F-016/AC-017 | RFC §3.2.2 primitive serialization example | Exact JCS bytes match RFC example | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-138 | MANDATORY | F-016/AC-017 | UTF-16 code-unit property ordering | Supplementary key sorts before U+E000 | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-139 | MANDATORY | F-016/AC-017 | Non-finite numbers rejected | NaN and infinities rejected | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-140 | MANDATORY | F-016/AC-017 | Lone surrogate rejected | Invalid Unicode rejected | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-141 | MANDATORY | F-016/AC-017 | Node/Python parity on RFC primitive sample | Identical canonical bytes | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-142 | MANDATORY | F-016/AC-017 | Node/Python parity on Appendix B number edge cases | Identical canonical bytes | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-143 | MANDATORY | F-016/AC-017 | Node/Python parity on UTF-16 property order | Identical canonical bytes | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-144 | MANDATORY | F-016/AC-016 | Valid two-event hash chain | No chain errors; expected head hash | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-145 | MANDATORY | F-016/AC-016 | event_hash omitted from its own hash input | Changing event_hash alone does not change computed digest | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-146 | MANDATORY | F-016/AC-016 | previous_event_hash retained in hash input | Changing previous hash changes computed digest | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-147 | MANDATORY | F-016/AC-016 | Previous hash linkage break | PREVIOUS_EVENT_HASH_MISMATCH | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-148 | MANDATORY | F-016/AC-016 | Event body tampering | EVENT_HASH_MISMATCH | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-149 | MANDATORY | F-016/AC-016 | Sequence gap | SEQUENCE_NOT_CONTIGUOUS | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-150 | MANDATORY | F-016/AC-016 | Genesis must be INITIALIZE | GENESIS_NOT_INITIALIZE | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-151 | MANDATORY | F-016/AC-016 | Duplicate event ID rejected | DUPLICATE_EVENT_ID | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-152 | MANDATORY | F-016/AC-016 | Contract/revision/spec_hash identity fixed within chain | CHAIN_IDENTITY_MISMATCH | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-153 | MANDATORY | F-016/AC-016 | Duplicate JSON keys rejected | DuplicatePropertyError | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-154 | MANDATORY | F-016/AC-016 | Invalid UTF-8 rejected | UnicodeDecodeError | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-155 | MANDATORY | F-016/AC-016 | Empty chain rejected | EMPTY_EVENT_CHAIN | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-156 | MANDATORY | F-016/AC-016 | Input order is not silently sorted | Genesis/linkage errors on reversed input | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-157 | MANDATORY | F-016/AC-016 | Genesis previous_event_hash field explicitly present and null | Missing field rejected | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-158 | MANDATORY | F-016/AC-016 | Genesis from_state field explicitly present and null | Missing field rejected | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-159 | MANDATORY | F-016/AC-016 | Non-finite number in raw event rejected | INVALID_EVENT_JSON | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-160 | MANDATORY | F-016/AC-016 | Lone surrogate in raw event rejected by JCS | JCS_CANONICALIZATION_FAILED | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |

| NCGS-T-161 | MANDATORY | F-016/AC-016/AC-017 | Owner-decision event schema is Draft 2020-12 valid | Schema check succeeds | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-162 | MANDATORY | F-014/F-016/AC-016 | Approve/reject/reopen/withdraw/reinstate events with reference and digest follow valid state path | All five valid event chains verify | Event-chain/JCS candidate oracle + owner-decision schema | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-163 | MANDATORY | F-014/F-016/AC-016 | Missing owner_decision_ref on any of five owner-controlled transitions | Schema validation rejects each event | Event-chain/JCS candidate oracle + owner-decision schema | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-164 | MANDATORY | F-014/F-016/AC-016 | Missing owner_decision_sha256 on any of five owner-controlled transitions | Schema validation rejects each event | Event-chain/JCS candidate oracle + owner-decision schema | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-165 | MANDATORY | F-016/AC-016 | Invalid occurred_at date-time format | EVENT_SCHEMA_INVALID:occurred_at:format | Event-chain/JCS candidate oracle + FormatChecker | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |
| NCGS-T-166 | MANDATORY | F-016/AC-016 | Event from_state differs from preceding event to_state | STATE_CHAIN_DISCONTINUITY | Event-chain/JCS candidate oracle | PASS — E-059; event-chain/JCS candidate tests only; same-OS cross-implementation parity, not cross-platform or end-to-end AC-016/017. |

| NCGS-T-167 | MANDATORY | F-017/AC-016 | Empty store accepts valid INITIALIZE genesis | One event appended; next sequence 1 | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-168 | MANDATORY | F-017/AC-016 | Valid next event appended | Sequence increments; hash head advances | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-169 | MANDATORY | F-017/AC-016 | Append preserves prior raw event bytes as exact prefix | Old event tuple is unchanged prefix of new snapshot | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-170 | MANDATORY | F-017/AC-016 | Snapshot and append input are immutable | Input snapshot unchanged after accepted append | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-171 | MANDATORY | F-017/AC-016 | Stale compare-and-swap writer | STALE_EXPECTED_HEAD | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-172 | MANDATORY | F-016/F-017/AC-016 | Truncated valid prefix without external anchor | Self-contained chain verifier returns no errors (counterexample) | Event-chain verifier / append-only model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-173 | MANDATORY | F-017/AC-016 | Truncated snapshot against trusted head and sequence | TRUSTED_HEAD_MISMATCH and TRUSTED_SEQUENCE_MISMATCH | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-174 | MANDATORY | F-017/AC-016 | Wrong trusted head | TRUSTED_HEAD_MISMATCH | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-175 | MANDATORY | F-017/AC-016 | Wrong trusted sequence | TRUSTED_SEQUENCE_MISMATCH | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-176 | MANDATORY | F-017/AC-016 | Candidate sequence gap | CANDIDATE_SEQUENCE_NOT_NEXT | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-177 | MANDATORY | F-017/AC-016 | Candidate previous hash mismatch | CANDIDATE_PREVIOUS_HASH_MISMATCH | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-178 | MANDATORY | F-017/AC-016 | Contract/revision/spec_hash drift | CANDIDATE_IDENTITY_MISMATCH | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-179 | MANDATORY | F-017/AC-016 | Duplicate event ID replay | DUPLICATE_EVENT_ID | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-180 | MANDATORY | F-016/F-017/AC-016 | Tampered event hash | EVENT_HASH_MISMATCH | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-181 | MANDATORY | F-016/F-017/AC-016 | Schema-invalid candidate event | EVENT_SCHEMA_INVALID | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-182 | MANDATORY | F-017/AC-016 | Candidate must be raw bytes | CANDIDATE_EVENT_NOT_RAW_BYTES | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-183 | MANDATORY | F-017/AC-016 | Invalid existing snapshot fails closed | EXISTING_STORE_INVALID | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |
| NCGS-T-184 | MANDATORY | F-017/AC-016 | Event collection must be immutable tuple of bytes | Mutable/list event collection rejected | Append-only event-store model | PASS — E-060; abstract append-only protocol model only. |

| NCGS-T-185 | MANDATORY | F-017/AC-016 | SQLite store accepts genesis and next event | Sequence and head advance; chain validates | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-186 | MANDATORY | F-017/AC-016 | Raw event bytes survive close/reopen | Exact byte-for-byte records retained | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-187 | MANDATORY | F-017/AC-016 | Event-row UPDATE and DELETE | LIFECYCLE_EVENT_IMMUTABLE trigger aborts | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-188 | MANDATORY | F-017/AC-016 | Store identity UPDATE and DELETE | STORE_IDENTITY_IMMUTABLE / STORE_META_IMMUTABLE | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-189 | MANDATORY | F-017/AC-016 | Stale second connection append | STALE_WRITE rejected after winner commits | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-190 | MANDATORY | F-017/AC-016 | Metadata update fails after event insert | Transaction rollback leaves event and metadata unchanged | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-191 | MANDATORY | F-017/F-018/AC-016 | Truncation after trigger bypass | External head+sequence detects truncated database | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-192 | MANDATORY | F-018/AC-016 | Reopen with stale checkpoint | STORE_HEAD_DIFFERS_FROM_TRUSTED_CHECKPOINT | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-193 | MANDATORY | F-017/AC-016 | Invalid candidate event | Append rejected; persisted snapshot unchanged | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-194 | MANDATORY | F-016/F-017/AC-016 | Schema-invalid candidate | Append rejected and transaction remains unchanged | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-195 | MANDATORY | F-017/AC-016 | Duplicate event ID | Append rejected; database unchanged | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-196 | MANDATORY | F-017/AC-016 | Stored raw event disagrees with row metadata | EVENT_ROW_METADATA_MISMATCH | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-197 | MANDATORY | F-017/AC-016 | Generation projection increments | Exactly one increment per committed append | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |
| NCGS-T-198 | MANDATORY | F-017/AC-016 | Reopen with wrong contract identity | STORE_IDENTITY_MISMATCH | SQLite event-store prototype | PASS — E-061; SQLite store prototype only; no independent witness custody. |


| NCGS-T-199 | MANDATORY | F-017/F-018/AC-016 | Local prepare must not commit lifecycle state | Local and witness heads unchanged; pending record only | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-200 | MANDATORY | F-017/F-018/AC-016 | Witness append is the commit linearization point | Witness advances before local finalize | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-201 | MANDATORY | F-017/F-018/AC-016 | Crash after local prepare | No authoritative event; pending remains uncommitted | HRA-014 recovery model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-202 | MANDATORY | F-017/F-018/AC-016 | Prepared event retry after restart | Exact event can be reconciled idempotently | HRA-014 recovery model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-203 | MANDATORY | F-017/F-018/AC-016 | Crash after witness append before local ack | Recovery replays committed witness payload | HRA-014 recovery model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-204 | MANDATORY | F-017/F-018/AC-016 | Lost witness response | Retry by event ID returns same receipt | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-205 | MANDATORY | F-017/F-018/AC-016 | Same event ID with different bytes | Event ID conflict rejected | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-206 | MANDATORY | F-017/F-018/AC-016 | Two writers use the same expected head | At most one distinct event commits | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-207 | MANDATORY | F-017/AC-016 | Sequence gap | Append rejected without witness mutation | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-208 | MANDATORY | F-017/AC-016 | Previous event hash mismatch | Append rejected without witness mutation | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-209 | MANDATORY | F-017/F-018/AC-016 | Exact raw-byte custody | Witness payload and digest match exact input bytes | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-210 | MANDATORY | F-017/F-018/AC-016 | Recovery replays witness suffix | Local projection catches up to witness | HRA-014 recovery model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-211 | MANDATORY | F-017/F-018/AC-016 | Local database loss | Projection reconstructed from witness payloads | HRA-014 recovery model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-212 | MANDATORY | F-017/F-018/AC-016 | Local committed prefix mismatch | Local projection quarantined | HRA-014 recovery model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-213 | MANDATORY | F-017/F-018/AC-016 | Local projection ahead of witness | Local projection quarantined | HRA-014 recovery model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-214 | MANDATORY | F-017/F-018/AC-016 | Conflicting local pending event | Conflicting pending event quarantined; witness event wins | HRA-014 recovery model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-215 | MANDATORY | F-018/AC-016 | Witness unavailable | Append/recovery fail closed | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-216 | MANDATORY | F-018/AC-016 | Witness rollback against independent anchor | Rollback/head mismatch detected | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-217 | MANDATORY | F-018/AC-016 | Witness payload digest tampering | Witness integrity check fails | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |
| NCGS-T-218 | MANDATORY | F-018/AC-016 | Duplicate JSON identity keys | Event envelope rejected | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |


| NCGS-T-219 | MANDATORY | F-018/AC-016 | Duplicate event ID in stored witness history | WITNESS_DUPLICATE_EVENT_ID | HRA-014 witness protocol model | PASS — E-066; witness protocol model only; physical witness not verified. |

T-201 correction note: E-064's original method did not rehydrate the persisted pending event after restart. Its original result is retained as historical evidence but does not satisfy the full pending-recovery criterion. Corrected method passed exact-head CI E-066. T-219 extends stored-history integrity coverage; it is not a new normative requirement. Corrected suite passed E-066.


| NCGS-T-220 | MANDATORY | F-017/F-018/AC-016 | Empty durable witness initialization | Sequence 0, null head, no event payloads | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-221 | MANDATORY | F-017/F-018/AC-016 | Append and close/reopen | Exact raw bytes and head survive reopen | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-222 | MANDATORY | F-017/F-018/AC-016 | Next event advances witness head | Sequence and head advance exactly once | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-223 | MANDATORY | F-017/F-018/AC-016 | Exact retry after head advanced | Original receipt returned without duplicate append | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-224 | MANDATORY | F-017/F-018/AC-016 | Same event ID with altered bytes | EVENT_ID_REUSED_WITH_DIFFERENT_BYTES | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-225 | MANDATORY | F-017/F-018/AC-016 | Stale expected head | STALE_WITNESS_HEAD; no mutation | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-226 | MANDATORY | F-017/AC-016 | Sequence gap | Append rejected; head unchanged | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-227 | MANDATORY | F-017/AC-016 | Previous event hash mismatch | Append rejected; head unchanged | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-228 | MANDATORY | F-017/AC-016 | Duplicate JSON identity keys | Event envelope rejected | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-229 | MANDATORY | F-017/AC-016 | Non-bytes event input | EVENT_MUST_BE_RAW_BYTES | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-230 | MANDATORY | F-017/AC-016 | Event row UPDATE and DELETE | Immutable triggers abort mutation | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-231 | MANDATORY | F-017/F-018/AC-016 | Tampering after trigger bypass | Full verification rejects altered raw bytes | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-232 | MANDATORY | F-017/F-018/AC-016 | Metadata head tampering | WITNESS_META_HEAD_MISMATCH | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-233 | MANDATORY | F-018/AC-016 | Consistent database rollback against external anchor | EXTERNAL_ANCHOR_MISMATCH | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-234 | MANDATORY | F-018/AC-016 | Wrong stream identity on reopen | WITNESS_STREAM_ID_MISMATCH | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-235 | MANDATORY | F-017/F-018/AC-016 | Process crash after event insert | Uncommitted event row rolls back | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-236 | MANDATORY | F-017/F-018/AC-016 | Process crash after metadata update before COMMIT | Event row and metadata both roll back | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-237 | MANDATORY | F-017/F-018/AC-016 | Process crash after COMMIT before receipt | Retry returns committed receipt idempotently | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-238 | MANDATORY | F-017/F-018/AC-016 | Two processes append from same head | One accepted, one stale; no fork | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-239 | MANDATORY | F-018/AC-016 | Current external anchor | Exact current head accepted | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |
| NCGS-T-240 | MANDATORY | F-017/F-018/AC-016 | Event lookup by ID | Exact stored receipt returned; missing ID absent | HRA-015 SQLite witness backend | PASS — E-068; SQLite witness prototype on shared host/filesystem/admin boundary; no production custody/power-loss claim. |

T-233 historical note: E-067 failed because the restore fixture did not clear the newer database's WAL/SHM sidecars. The test itself and its rollback assertion were retained. The corrected restore procedure passed E-068 on exact HEAD d11ed70505f21f3530fb177ccf92de8d4036180a.


| NCGS-T-241 | MANDATORY | F-018/AC-016 | Exhaustive quorum subset intersection for n≤7 | Minimum intersection equals max(0,2q−n) | Independent combinatorial oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-242 | MANDATORY | F-018/AC-016 | n=4, f=1 | Minimum safe/available quorum is q=3 | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-243 | MANDATORY | F-018/AC-016 | n=7, f=2 | Minimum safe/available quorum is q=5 | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-244 | MANDATORY | F-018/AC-016 | n=8, f=2 | Minimum safe/available quorum is q=6 | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-245 | MANDATORY | F-018/AC-016 | n<3f+1 | No quorum satisfies both Byzantine safety and f-failure availability | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-246 | MANDATORY | F-018/AC-016 | 2-of-3 with f=1 Byzantine replica | Unsafe: minimum intersection is only one | Quorum counterexample | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-247 | MANDATORY | F-018/AC-016 | 3-of-4 with f=1 | Safe and available under stated assumptions | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-248 | MANDATORY | F-018/AC-016 | 2-of-3 with f=0 | Safe under zero-Byzantine assumption | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-249 | MANDATORY | F-018/AC-016 | Quorum below safety minimum | Profile infeasible | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-250 | MANDATORY | F-018/AC-016 | Quorum above n−f | Availability condition fails | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-251 | MANDATORY | F-018/AC-016 | Minimum quorum across n≤12 and all f<n | Returned quorum satisfies both inequalities or no feasible quorum exists | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-252 | MANDATORY | F-018/AC-016 | Exact vote retry | Same replica returns same vote | Replica vote ledger model | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-253 | MANDATORY | F-018/AC-016 | Same replica votes conflicting digest at same sequence | ReplicaEquivocation | Replica vote ledger model | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-254 | MANDATORY | F-018/AC-016 | Same replica votes next sequence | Next sequence vote allowed with prior digest as predecessor | Replica vote ledger model | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-255 | MANDATORY | F-018/AC-016 | Certificate below q distinct replicas | QUORUM_THRESHOLD_NOT_MET | Certificate verifier model | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-256 | MANDATORY | F-018/AC-016 | Duplicate replica IDs in certificate | DUPLICATE_REPLICA_VOTE | Certificate verifier model | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-257 | MANDATORY | F-018/AC-016 | Certificate votes disagree on event digest | CONFLICTING_CERTIFICATE_BINDING | Certificate verifier model | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-258 | MANDATORY | F-018/AC-016 | Unsafe quorum profile | QUORUM_PROFILE_NOT_SAFE_AND_AVAILABLE | Certificate verifier model | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-259 | MANDATORY | F-018/AC-016 | Certificate predecessor/sequence binding | Exact binding accepted; altered predecessor rejected | Certificate verifier model | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |
| NCGS-T-260 | MANDATORY | F-018/AC-016 | Boolean values passed as integer quorum parameters | Invalid parameter type rejected | Quorum arithmetic oracle | PASS — E-070; quorum arithmetic/vote model under stated assumptions; no deployed consensus/signature system. |



## Test-ID continuity reconciliation — E-072

Current register IDs are present in ranges 001–080, 092–106 and 127–267. Two unexplained gaps remain: 081–091 and 107–126. Historical comparison shows:
- Commit e32928e7124d407271c53be97a5a7e6c2c313a76 had contiguous IDs 001–080.
- Commit 49e2b2df25da97514e880cde0824997c9458cdac first showed the 081–091 gap; the register delta added only T-092.
- Commit 08ee40cc12e8eb64de1e7af4c814e339c3bb6b23 had 092–106 present with the first gap.
- Commit 351b65676d360899ce35f766c178e15aa5c996b8 first showed the 107–126 gap; its register delta added T-127..T-135.

The current register contains no explanation that either range is reserved, retired, superseded or moved. No missing test rows are reconstructed. Status: UNKNOWN / OPEN. Preserve both gaps and recover their provenance before freezing the Master Test Register.

| NCGS-T-261 | MANDATORY | §24.4 | CRLF and bare CR normalization | Canonical bytes contain LF line endings only | Spec-hash oracle | PASS — E-073; exact Rev0.3.2 source-mirror canonicalization; no metadata sidecar or approval inferred. |
| NCGS-T-262 | MANDATORY | §24.4 | Preserve trailing spaces, tabs and blank lines | No whitespace trimming or blank-line collapse | Spec-hash oracle | PASS — E-073; exact Rev0.3.2 source-mirror canonicalization; no metadata sidecar or approval inferred. |
| NCGS-T-263 | MANDATORY | §24.4 | Preserve Unicode normalization form | NFC and NFD source sequences remain distinct | Spec-hash oracle | PASS — E-073; exact Rev0.3.2 source-mirror canonicalization; no metadata sidecar or approval inferred. |
| NCGS-T-264 | MANDATORY | §24.4 | UTF-8 BOM | BOM rejected | Spec-hash oracle | PASS — E-073; exact Rev0.3.2 source-mirror canonicalization; no metadata sidecar or approval inferred. |
| NCGS-T-265 | MANDATORY | §24.4 | Invalid UTF-8 | INVALID_UTF8 | Spec-hash oracle | PASS — E-073; exact Rev0.3.2 source-mirror canonicalization; no metadata sidecar or approval inferred. |
| NCGS-T-266 | MANDATORY | §24.4 | Non-byte source input | NORMATIVE_SOURCE_MUST_BE_BYTES | Spec-hash oracle | PASS — E-073; exact Rev0.3.2 source-mirror canonicalization; no metadata sidecar or approval inferred. |
| NCGS-T-267 | MANDATORY | §24.4/§27 | Current normative source mirror | Compute SHA-256 over canonical bytes and emit exact spec_hash | EAX candidate-02 exact mirror of Documents source | PASS — E-073; exact Rev0.3.2 source-mirror canonicalization; no metadata sidecar or approval inferred. |

## Source hash evidence — E-073

The exact current source mirror computed spec_hash 75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a. Raw SHA-256 equals canonical SHA-256; source is UTF-8 without BOM and has LF line endings. This hash is recorded in EAX evidence only; the Documents metadata sidecar remains absent. Master Test Register remains DRAFT / NOT FROZEN.


## EAX-REG-002 — duplicate row normalization

A repeated synchronization introduced duplicate copies of T-241..T-260 in the current MTR. The current version retains one row per test ID; the duplicate-bearing version remains in Git history at commit 5d7655c8fc48ff247b28f2031afd4796703e27c3. No test definition or result was removed; duplicate copies were not independent tests. MTR remains DRAFT / NOT FROZEN.


EAX-REG-002 read-back verification: commit 037fae2b8150013213b195bbe0aa613c343b9c30. The current register has 236 rows for 236 unique IDs, range 001–267 with only the documented gaps 081–091 and 107–126. Duplicate T-241..T-260 rows are absent. MTR remains DRAFT / NOT FROZEN.


## EAX-REG-003 — execution-state reconciliation (2026-12-14T10:16:25.498Z)

A live audit found that historical test rows retained `NOT EXECUTED` / `CI PENDING` labels after later exact-head CI evidence had executed the corresponding candidate suites. The current rows are corrected to distinguish candidate test execution from end-to-end NCGS acceptance. 211 existing rows were reconciled; no test IDs or test definitions were added or deleted.

- T-023/T-024/T-026/T-027 remain PARTIAL because their full-scope acceptance procedures are not complete.
- T-025 records same-environment Python/Node JCS parity as PASS; cross-platform conformance remains NOT EXECUTED.
- T-031..T-267 rows with existing test IDs now cite their exact evidence records and retain candidate/prototype limitations.
- T-013..T-015 and T-030 remain NOT EXECUTED / OWNER DECISION REQUIRED.
- Missing ranges 081–091 and 107–126 remain unexplained; no rows were fabricated.

This reconciliation does not change any NCGS acceptance criterion status or approve any candidate schema/policy. MTR remains DRAFT / NOT FROZEN.


## NCGS-CHG-038 — evidence authorship and attestation false-acceptance tests

| NCGS-T-268 | MANDATORY | F-019 / AC-021 | Current schema: AI-authored FAIL evidence without human attestation | Counterexample accepted by source schema | Exact source-schema validator probe | PASS (FALSE ACCEPTANCE REPRODUCED) — E-077 / E-078 |
| NCGS-T-269 | MANDATORY | F-019 / AC-021 | Current schema: materially AI-assisted evidence encoded as HUMAN | Counterexample accepted without author_type, provenance or attestation | Exact source-schema validator probe | PASS (FALSE ACCEPTANCE REPRODUCED) — E-077 / E-078 |
| NCGS-T-270 | MANDATORY | F-019 / AC-021 | Candidate schema enforces author_type, provenance and attestation for AI/MIXED regardless of result | AI/MIXED missing any required field rejected; valid human-only accepted | Draft 2020-12 candidate schema validation | PASS — E-077 / E-078 (EAX CANDIDATE ONLY) |
| NCGS-T-271 | MANDATORY | F-019 / AC-021 | Independent authorship-policy oracle | AI/MIXED implication checks agree with candidate policy across positive/negative vectors | Independent procedural semantic oracle | PASS — E-077 / E-078 (BASIC POLICY ONLY) |

Four new tests (T-268..T-271) were added only after the source-schema false-acceptance gap was demonstrated under HRA-019. MTR remains DRAFT / NOT FROZEN; the new rows are candidate research tests and do not close AC-021.


## NCGS-CHG-039 — revocation impact-scope completeness

| NCGS-T-272 | MANDATORY | F-020 / AC-019 | Current revocation schema omits requirement/decision/baseline impact arrays | Incomplete record accepted by source schema | Exact source-schema validator probe | PASS (FALSE ACCEPTANCE REPRODUCED) — E-080 / E-081 / E-082 |
| NCGS-T-273 | MANDATORY | F-020 / AC-019 | Candidate requires four typed impact-scope arrays | Missing any impact category is rejected | Draft 2020-12 candidate schema validation | PASS — E-080 / E-081 (EAX CANDIDATE ONLY) |
| NCGS-T-274 | MANDATORY | F-020 / AC-019 | Candidate rejects duplicate, empty and whitespace-only impact IDs | All four arrays reject invalid identifiers | Candidate JSON Schema negative vectors | PASS — E-080 / E-081 / E-082 |
| NCGS-T-275 | MANDATORY | F-020 / AC-019 | Independent impact-scope semantic oracle | Required typed arrays, identifier validity and uniqueness enforced | Independent procedural oracle | PASS — E-080 / E-081 (IMPACT SCOPE ONLY) |
| NCGS-T-276 | MANDATORY | F-020 / AC-019 | Retroactive revocation still requires rationale | Missing rationale rejected; populated rationale accepted | Candidate schema regression vector | PASS — E-080 / E-081 / E-082 |

Five tests (T-272..T-276) were added after CE-020-A demonstrated that the source schema accepts an incomplete impact scope. Initial whitespace-vector failure is preserved in E-079; corrected candidate passes in E-080. MTR remains DRAFT / NOT FROZEN.


## NCGS-CHG-040 — delegation validity interval semantics

| NCGS-T-277 | MANDATORY | F-021 / AC-020 | Current delegation schema accepts inverted valid_from/expires_at | Inverted interval accepted by source schema | Exact source-schema validator probe | PASS (FALSE ACCEPTANCE REPRODUCED) — E-083 / E-084 / E-085 |
| NCGS-T-278 | MANDATORY | F-021 / AC-020 | Semantic oracle rejects missing, equal or reversed interval endpoints | Invalid intervals fail closed | Independent procedural temporal oracle | PASS — E-083 / E-084 / E-085 |
| NCGS-T-279 | MANDATORY | F-021 / AC-020 | Candidate time-window boundary behavior | Start-inclusive / expiry-exclusive boundary vectors | Injected-time semantic oracle | PASS (CANDIDATE HYPOTHESIS; OWNER POLICY OPEN) — E-083 / E-084 / E-085 |
| NCGS-T-280 | MANDATORY | F-021 / AC-020 | Invalid time inputs fail closed | Missing, malformed and timezone-naive timestamps rejected | Independent procedural temporal oracle | PASS — E-083 / E-084 / E-085 |

Four tests (T-277..T-280) were added after CE-021-A reproduced an inverted interval accepted by the source schema. The start-inclusive / expiry-exclusive convention is a candidate hypothesis only; no normative owner decision is implied.


## NCGS-CHG-041 — immutable evidence correction links

| NCGS-T-281 | MANDATORY | F-022 / §24.5 | Current schema cannot encode a correction link | Source schema accepts new evidence record without predecessor link | Exact source-schema validator probe | PASS (SCHEMA GAP REPRODUCED) — E-086 / E-087 / E-089 / E-090 |
| NCGS-T-282 | MANDATORY | F-022 / §24.5 | Candidate distinguishes ORIGINAL and CORRECTION records | CORRECTION requires replaces_evidence_id; ORIGINAL forbids it | Draft 2020-12 candidate schema validation | PASS — E-086 / E-087 / E-089 / E-090 (EAX CANDIDATE ONLY) |
| NCGS-T-283 | MANDATORY | F-022 / §24.5 | Independent oracle validates correction target | Missing target, self-reference and duplicate IDs rejected | Independent procedural graph oracle | PASS — E-086 / E-087 / E-089 / E-090 |
| NCGS-T-284 | MANDATORY | F-022 / §24.5 | Correction graph must be acyclic | Cyclic correction references rejected; acyclic chain accepted | Independent procedural graph oracle | PASS — E-086 / E-087 / E-089 / E-090 |

Four tests (T-281..T-284) were added after §24.5's correction-link rule was found unrepresentable in the closed source evidence-bundle schema. The candidate extends the HRA-019 schema; no existing test or source record was removed.


## NCGS-CHG-042 — evidence revocation recomputation reference model

| NCGS-T-285 | MANDATORY | F-023 / §24.5 | Active/future evidence revocation derived state | Effective revocation marks evidence REVOKED; future revocation does not apply early; history remains unchanged | Independent reference state model | PASS — E-088 / E-089 / E-090 |
| NCGS-T-286 | MANDATORY | F-023 / §24.5 | Recompute requirement verification from remaining valid evidence | Injected sufficiency predicate determines VERIFIED / UNVERIFIED | Independent reference state model | PASS — E-088 / E-089 / E-090 |
| NCGS-T-287 | MANDATORY | F-023 / §24.5 | No sufficient valid evidence remains | Requirement becomes UNVERIFIED | Independent reference state model | PASS — E-088 / E-089 / E-090 |
| NCGS-T-288 | MANDATORY | F-023 / §24.5 | Dependent gate behavior | UNVERIFIED dependency blocks gate; all VERIFIED yields EVIDENCE_SUFFICIENT only | Independent gate-state model | PASS — E-088 / E-089 / E-090 |
| NCGS-T-289 | MANDATORY | F-023 / §24.5 | Replacement evidence restores verification without erasing history | New evidence ID can restore VERIFIED; revoked historical record remains present | Independent reference state model | PASS — E-088 / E-089 / E-090 |

Five tests (T-285..T-289) were added because AC-019 requires derived evidence validity, requirement re-evaluation and gate blocking after revocation. The oracle accepts an injected evidence-sufficiency predicate and does not invent the sufficiency policy. It assumes issuer/authenticity verification has already occurred.


## NCGS-CHG-043 — human attestation cross-record binding

| NCGS-T-290 | MANDATORY | F-024 / AC-021 | Attestation reference and contract identity binding | Missing object, wrong attestation ID, contract ID/revision/spec_hash mismatch rejected | Independent cross-record semantic verifier | PASS — E-091 / E-092 (EAX CANDIDATE ONLY) |
| NCGS-T-291 | MANDATORY | F-024 / AC-021 | Exact evidence artifact binding | Missing, extra, duplicate or mismatched reviewed artifact hashes rejected; order-independent exact set accepted | Independent SHA-256 set-binding verifier | PASS — E-091 / E-092 (EAX CANDIDATE ONLY) |
| NCGS-T-292 | MANDATORY | F-024 / AC-021 | Reviewed diff binding | Missing expected diff hash fails closed; attestation digest must equal externally supplied expected digest | Independent exact-digest comparison | PASS — E-091 / E-092 (EAX CANDIDATE ONLY) |
| NCGS-T-293 | MANDATORY | F-024 / AC-021 | Human reviewer and attestation decision constraints | Non-human reviewer, rejected decision, missing identity/scope/checklist, failed checklist or malformed signature metadata rejected | Independent attestation semantic verifier | PASS — E-091 / E-092 (CRYPTOGRAPHIC AUTHENTICITY NOT TESTED) |

Four bounded test groups (T-290..T-293) were added after inspection showed the HRA-019 candidate validator checked only a non-empty attestation reference and did not resolve or bind the separate attestation record. MTR remains DRAFT / NOT FROZEN.



## NCGS-CHG-044 — whole-contract source-schema false-acceptance and lifecycle identity characterization

| NCGS-T-294 | MANDATORY | Cross-schema / 52-field scan | Traverse all seven source schemas and validate every required unconstrained string against empty input | Exactly 52 required string properties are unconstrained and accept empty values | Draft 2020-12 property-schema traversal | PASS (52 PROPERTY-LEVEL FALSE ACCEPTANCES REPRODUCED; NOT CONFORMANCE) — E-093 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-295 | MANDATORY | F-028 candidate / AC-021 | Complete automated-test evidence record with empty repository, command, stdout/stderr, environment, artifact ID/URI/media type | Source evidence schema accepts the false-complete record | Draft 2020-12 source-schema validation | PASS (FALSE-COMPLETE EVIDENCE RECORD ACCEPTED; NOT CONFORMANCE) — E-093 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-296 | MANDATORY | F-013 / baseline manifest | Duplicate unresolved conflict; duplicate contract/revision pair; non-SemVer revision; malformed transition head | Source baseline schema accepts all four conditions | Draft 2020-12 source-schema validation | PASS (BASELINE COUNTEREXAMPLES REPRODUCED; NOT CONFORMANCE) — E-093 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-297 | MANDATORY | F-010 / F-015 relation model | Whitespace-only required relation strings and non-SemVer target_revision | Source relation item schema accepts the counterexample | Draft 2020-12 nested-schema validation | PASS (RELATION COUNTEREXAMPLE REPRODUCED; NOT CONFORMANCE) — E-093 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-298 | MANDATORY | F-021 / cross-schema lexical constraints | Empty delegation/principal/delegate/scope/issuer/approval/signature identity fields | Source delegation schema accepts the counterexample | Draft 2020-12 source-schema validation | PASS (DELEGATION COUNTEREXAMPLE REPRODUCED; NOT CONFORMANCE) — E-093 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-299 | MANDATORY | F-024 / cross-schema lexical constraints | Empty human-attestation IDs, scope, checklist references, identity reference and signature values | Source attestation schema accepts the counterexample | Draft 2020-12 source-schema validation | PASS (ATTESTATION COUNTEREXAMPLE REPRODUCED; NOT CONFORMANCE) — E-093 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-300 | MANDATORY | F-020 / cross-schema lexical constraints | Empty revocation IDs, target, reason, issuer and evidence reference | Source revocation schema accepts the counterexample | Draft 2020-12 source-schema validation | PASS (REVOCATION COUNTEREXAMPLE REPRODUCED; NOT CONFORMANCE) — E-093 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-301 | MANDATORY | Lifecycle oracle expected identity | Missing external contract ID/revision/spec_hash on ordinary and special events | Missing identity and every mismatch fail closed | EAX lifecycle semantic oracle | PASS — E-093 / E-099 / E-100 / E-101 / E-102 / E-103 (EAX RESEARCH ORACLE ONLY) |
| NCGS-T-302 | MANDATORY | Lifecycle oracle expected identity | INITIALIZE and TRANSITION_REJECTED with mismatched external identity | Both event types enforce external contract identity | EAX lifecycle semantic oracle | PASS — E-093 / E-099 / E-100 / E-101 / E-102 / E-103 (EAX RESEARCH ORACLE ONLY) |

The nine tests above separate two result classes. T-294..T-300 are characterization tests: PASS means the source-schema false acceptance was reproduced, not that the schema conforms. T-301..T-302 are corrective regression tests: PASS means the EAX research lifecycle oracle now rejects missing or mismatched externally supplied identity. No normative Documents schema or lifecycle implementation changed. EAX research oracle only; no NCGS AC is closed. MTR remains DRAFT / NOT FROZEN.


## NCGS-CHG-045 — immutable source snapshot integrity

| NCGS-T-303 | MANDATORY | Source provenance | Verify Rev0.3.2-candidate-02 source manifest, exact Documents commit/contract blob, unique manifested paths and every source Git blob SHA | All manifested files exist and match their declared Git blob SHA; manifest pins Documents HEAD 3250d017... | Independent Git blob SHA-1 recomputation | PASS — E-095 / E-099 / E-100 / E-101 / E-102 / E-103 (570 push / 598 PR / 598 GigaChat tests) |

This test protects source provenance only. The older Rev0.3.2 snapshot remains immutable history; candidate-02 is the current exact source mirror. No normative Documents artifact is modified. MTR remains DRAFT / NOT FROZEN.


## NCGS-CHG-046 — cross-section lifecycle/review/revision vocabulary tranche

| NCGS-T-304 | MANDATORY | Lifecycle authority | Owner-controlled reject/withdraw/reopen/reinstate events without owner_decision_ref | Source event schema accepts the records despite contract guard requirements | Draft 2020-12 source-schema validation | PASS (CROSS-SECTION GAP REPRODUCED; NOT CONFORMANCE) — E-096 / E-097 / E-098 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-305 | MANDATORY | Lifecycle guard evidence | Compare transition-event properties with baseline, impact, successor/migration, deprecation and review guard evidence | Typed evidence references are absent from the source event schema | Schema inventory + contract clause cross-reference | PASS (CROSS-SECTION GAP REPRODUCED; NOT CONFORMANCE) — E-096 / E-097 / E-098 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-306 | MANDATORY | Review protocol | Compare the general review-record obligations with the seven source schema inventory | Review record is described but no dedicated source schema exists | Complete source schema directory inventory | PASS (CROSS-SECTION GAP REPRODUCED; NOT CONFORMANCE) — E-096 / E-097 / E-098 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-307 | MANDATORY | Revision provenance | Compare predecessor/change-classification requirement with contract-record and baseline item properties | Required revision provenance is not represented in either metadata schema | Draft 2020-12 schema structure + contract text | PASS (CROSS-SECTION GAP REPRODUCED; NOT CONFORMANCE) — E-096 / E-097 / E-098 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-308 | MANDATORY | Verification vocabulary | Compare §8.2 verification values with contract-record.verification_state enum | UNVERIFIED and BLOCKED appear in schema but not in §8.2 verification list | Literal vocabulary comparison | PASS (CROSS-SECTION GAP REPRODUCED; NOT CONFORMANCE) — E-096 / E-097 / E-098 / E-099 / E-100 / E-101 / E-102 / E-103 |
| NCGS-T-309 | MANDATORY | Actor/writer authority | Compare AI transition-record prohibition with event actor_type enum | AI/AUTOMATION are allowed actor types while record-creation authority remains ambiguous | Contract/schema cross-reference | PASS (CROSS-SECTION GAP REPRODUCED; NOT CONFORMANCE) — E-096 / E-097 / E-098 / E-099 / E-100 / E-101 / E-102 / E-103 |

These are characterization tests for cross-section gaps/ambiguities. PASS means the gap is reproduced, not that the contract is conformant. T-309 records an actor/writer/signer ambiguity; it does not prove that actor_type denotes the record author. No normative schema or contract text is modified by this test tranche. MTR remains DRAFT / NOT FROZEN.


## Decision-artifact JSON parser hardening — T-310/T-311

| Test ID | Class | Finding | Fixture / action | Expected result | Oracle | Result / execution scope |
|---|---|---|---|---|---|---|
| NCGS-T-310 | MANDATORY | F-025 | Supply owner-decision bytes containing a duplicate top-level JSON property while the last occurrence matches the separately supplied object and the event digest matches the exact bytes | Reject the ambiguous artifact before semantic binding | Strict JSON object-pairs parser in owner-decision oracle | PASS — E-104; duplicate-key regression test executed in all three exact-SHA CI contexts |
| NCGS-T-311 | MANDATORY | F-025 | Supply approval-decision bytes containing a duplicate top-level JSON property while the last occurrence matches the separately supplied object and the event digest matches the exact bytes | Reject the ambiguous artifact before approval binding | Strict JSON object-pairs parser in approval-binding oracle | PASS — E-104; duplicate-key regression test executed in all three exact-SHA CI contexts |

These tests verify EAX research-verifier behavior only. The duplicate-key rejection rule is explicitly stated in Rev0.3.2 §24.4 for JCS metadata/event hash inputs; this finding does not assert that the current owner-decision artifact schema itself is invalid or that a production lifecycle service accepted an ambiguous decision. No normative Documents artifact changed and no NCGS acceptance criterion closed.


## Final synchronized-head confirmation — E-105

T-310 and T-311 remain EAX research-verifier regression tests. The complete suite passed after the MTR, Evidence, Change Ledger, Findings, Master Research, Document Sync, Audit Handoff and whole-contract report were synchronized at exact EAX HEAD `7a3d4f9ebac8fa6de1c98a5bb268c6d4d79bbf4e`: push 578 tests, PR 606 tests, GigaChat 606 tests, all SUCCESS. E-105 records exact jobs and PR merge ancestry. No normative Documents artifact changed and no NCGS acceptance criterion closed.

## HRA-025 — deterministic baseline, typed guards, review authority, lineage and event addressing

| Test ID | Class | Finding | Fixture / action | Expected result | Oracle | Result / execution scope |
|---|---|---|---|---|---|---|
| NCGS-T-312 | MANDATORY | F-026 / F-027 / §24.6 / §24.10 | Deterministic baseline projection, canonical digest, strict JSON, provenance shape and exact bootstrap identity | Bootstrap bound only to NAGAPLAS-CGF-001 Rev0.2.0, APPROVED row and matching spec_hash | JCS baseline generator/verifier + JSON Schema | PASS — 34 EAX candidate tests; synthetic fixtures; source artifact refs not resolved |
| NCGS-T-313 | MANDATORY | §24.3 / §24.5 / §24.8 | Typed lifecycle guard refs resolve to exact immutable bytes and bind record identity/type to event fields | Missing, duplicate, mismatched, non-finite, duplicate-key or wrong-identity evidence rejects | Independent typed-evidence resolver | PASS — 17 EAX candidate tests; candidate-only |
| NCGS-T-314 | MANDATORY | F-028 / §12.3 / §24.8 | Reviewer membership, scope, validity, revocation, identity, key authorization and independence | Invalid, blank, revoked, out-of-scope or self-review authority rejects | Reviewer-authority oracle + schema | PASS — 19 tests; signature crypto/trust-store custody NOT VERIFIED |
| NCGS-T-315 | MANDATORY | F-029 / §14.1 / §24.4 | SemVer, predecessor, one-root lineage, acyclicity and malformed input | Invalid lineage fails closed without uncaught type errors | Revision-lineage oracle | PASS — 18 tests; semantic diff/migration compatibility NOT VERIFIED |
| NCGS-T-316 | MANDATORY | F-030 / §24.4 / §24.6 | Event address tuple binds store identity, contract revision, sequence, event ID/hash and raw bytes | Address/digest bind; malformed or mismatched events reject | Event-address oracle | PASS — 10 tests; no physical store, canonical URI or durability claim |
| NCGS-T-317 | MANDATORY | F-026 / F-030 / F-033 / F-034 | Eight cross-section source/candidate gap counterexamples | Gaps reproducible and distinct from normative resolution | Source schema + negative fixtures | PASS — 8 characterization tests; PASS means gap reproduced, not conformance |
| NCGS-T-318 | MANDATORY | F-031 / §24.6 | Differential transition_head representation check | Candidate mismatch reproduced; no representation selected without owner decision | Differential candidate oracles | PASS — conflict reproduced; OPEN / UNDERSPECIFIED |
| NCGS-T-319 | MANDATORY | F-032 / §24.3 / §24.8 | Conditional guard policy for AI/MIXED approval, HUMAN approval and state-dependent withdrawal | AI/MIXED requires HUMAN_ATTESTATION; guarded withdrawal states require WITHDRAWAL_IMPACT; missing/invalid context fails closed | Conditional typed-guard evaluator | PASS — 9 tests; context authenticity not verified |
| NCGS-T-320 | REQUIRED | F-026 / §14.3 / §24.6 | Resolve every source-artifact/test-evidence ref against exact repository, commit, path and bytes | Every ref exists at pinned commit and digest matches retrieved bytes | Callback verifier + read-only GitHub Git-object exact-pin adapter | PARTIAL — 7 callback tests + 9 adapter unit tests PASS; 1 live EAX same-repo source/evidence integration PASS on code HEAD `e9a3df468c57ff42d3d1f3884377d63948d393e7`. Documents is private and inaccessible to EAX GITHUB_TOKEN; complete cross-repo evidence set NOT EXECUTED. Source schema provenance object remains absent |
| NCGS-T-321 | REQUIRED | F-032 / §24.3 / §24.8 | Authenticate guard_context provenance, including author_type and from_state | Context sourced from exact contract/event records; missing/untrusted pins fail closed | Cross-record identity/provenance oracle + GitHub exact-pin resolver | PARTIAL — 13 existing T-321 tests + 1 live schema/policy integration test PASS on code HEAD `0821e8ea5e471198f588b82a7fab2c1b588c032b`; live integration uses synthetic metadata/event fixtures and nonnormative EAX schema/policy pins. Real Documents metadata/event records and independent trusted-pin root NOT VERIFIED |
| NCGS-T-322 | REQUIRED | F-028 / §24.8 / AC-021 | Cryptographic reviewer signature verification and trusted-key custody/rotation/revocation | Human-review signature verifies against digest-pinned authorized key at reviewed_at; missing/untrusted registry fails closed | Independent Ed25519 verifier + candidate trusted reviewer-key registry | PARTIAL — 18 EAX candidate regression tests PASS in E-121; real registry digest trust anchor, key custody/rotation/revocation and delegation/owner-decision signatures NOT EXECUTED |
| NCGS-T-323 | REQUIRED | F-033 / §12.3 / §24.8 | General review record: assignment, scope, findings, recommendations, owner decisions, corrections, closure and human-attestation binding | Complete review lifecycle cross-linked to contract/revision/spec_hash; every referenced human attestation resolves, matches assigned reviewer and exact reviewed artifacts, and verifies cryptographically against a pinned registry | Review-record schema + lifecycle oracle + T-322 Ed25519 verifier cross-binding | PARTIAL — 34 lifecycle tests plus 22 cross-binding tests PASS; exact implementation/test HEAD `1d03df5d6b707bb68ad90423b0d7f9a837f99754`; push 49797871164 (869) SUCCESS; NCGS PR 49797880385 (897) SUCCESS; GigaChat 49797880423 (897) SUCCESS, 2 skipped. External resolver/registry trust, production identity/key custody, durable persistence and independent verification NOT VERIFIED |
| NCGS-T-324 | REQUIRED | F-030 / §24.4 / §24.6 / AC-016 | Canonical event address, append-only persistence, crash recovery, idempotent retry and concurrency | No lost, duplicated, reordered or mutable event | Persistent-store oracle + fault/concurrency tests | PARTIAL — HRA-012…HRA-016 existing models/prototypes (94 tests) + 12 new SQLite event-store/witness pair integration tests PASS on exact HEAD 789f0bef276dec2a47333930e730241606643bf0; push 49736642461 (823) SUCCESS; PR 49736649409 (851) SUCCESS; GigaChat validate 49736649291 (851) SUCCESS, 2 skipped. Witness-first recovery, trusted-prefix check, exact retry, byte conflict, schema/authority fail-closed and local projection replay tested. Independent witness custody, authenticated receipt, independently protected anti-rollback root, cross-host consensus and production integration NOT VERIFIED |
| NCGS-T-325 | REQUIRED | F-034 / §12.3 / §18 / §24.3 / §24.8 | Separate request initiator, action performer, authenticated identity, authorized identity, responsible authority, reviewer, approver, decision-maker, record author, event creator, persistence writer and cryptographic signer | Every role is explicitly applicable or N/A; exact external identity/authentication/authority/decision/event/write/signature references bind to one operation and contract identity; no role is inferred from actor_type/author_type | EAX actor-separation schema + cross-record oracle | PARTIAL — E-126; 32 candidate tests PASS on code HEAD `7655937e85906ce8879fa47b86c5f0778fcee52c`; final synchronized HEAD `248b075dad4898c7fd4279769391ac0fc63ec084` CI PASS. Event actor fields are sourced only from non-merged PR #4 candidate schema (blob `e512cb71...`), not a canonical Documents-main schema. Trusted identity/authority registry, Owner policy, production signature/key custody and write-receipt integration NOT VERIFIED |
| NCGS-T-326 | REQUIRED | F-029 / §§13.1 / 14.1 / 24.6 | Compare exact before/after revision source bytes and changed sections with declared impact class and migration evidence | Every changed section is declared exactly once; hashes and predecessor bind; UNKNOWN impact fails closed; declared MAJOR/MINOR/PATCH matches reviewed impact and version increment; required evidence refs exist | Semantic revision-diff oracle + schema + regression/migration tests | PARTIAL — EAX candidate oracle/schema plus 24 tests PASS on exact implementation/test HEAD `214efd908d5897e14545d802739d223f8c42e7ee`; push 49739027996 (847) SUCCESS; PR 49739034564 (875) SUCCESS; GigaChat 49739034354 (875) SUCCESS, 2 skipped. Exact pinned Rev0.3.2 source snapshot SHA checked and sections 13.1/14.1/24.6 parsed. No prior canonical NCGS revision is present in Documents main, so no real predecessor diff or migration rollout was verified. Semantic impact declarations and referenced approvals/evidence are not independently authenticated. T-315 remains PARTIAL; F-029 OPEN |
| NCGS-T-327 | REQUIRED | F-026 / F-027 / §24.10 / AC-018 / AC-022 | Actual Rev0.2.0 baseline from real approval, event, registry and pilot contracts | All refs resolve and hashes match; no synthetic fixtures | Documents source + event/registry resolver | NOT EXECUTED; required metadata/events/pilot artifacts absent |
| NCGS-T-328 | REQUIRED | F-031 / §24.6 | Establish normative transition_head representation | One owner-approved representation across schemas and verifiers | Owner decision + differential suite | BLOCKED pending explicit owner decision |
| NCGS-T-329 | REQUIRED | F-011 / §§12.3 / 18 / 24.3 / 24.8 / 28.3 | Verify cryptographic owner approval decision, trusted owner identity/authority/scope and exact decision-to-approval-event binding | Exact signed decision bytes and registry snapshot verify; wrong owner/key/scope/authority/revision/event, tampering, malformed registry structures, revoked/expired key or missing trust pin fail closed | Domain-separated Ed25519 verifier + candidate trusted-owner key registry + T-322 exact decision/event oracle | PARTIAL — 15 synthetic-fixture tests PASS on latest implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f`; push 49803268110 (884) SUCCESS; NCGS PR 49803282300 (912) SUCCESS; GigaChat validation 49803281814 (912) SUCCESS, analyze SKIPPED. Real Owner registry/trust-root custody, identity proofing, key enrollment/rotation/revocation history and Owner-approved signature policy NOT VERIFIED |


## NCGS-T-321 execution record — E-119 / HRA-027

The 13 authenticated-context tests pass on exact EAX HEAD `d389ad1215478980465ed27fe0a757f17d9fb09b`: push run 49391111660/job 152015276359 (716 total tests), NCGS PR run 49391126481/job 152015329896 (744 total tests), and GigaChat validation run 49391126467/job 152015329238 (744 total tests). All three validate jobs succeeded with exit code 0. T-321 remains PARTIAL: trusted metadata/event pins are required inputs, but their independent acquisition and resolution from real Documents artifacts/checkpoints have not been integrated. No NCGS acceptance criterion is closed. MTR remains DRAFT / NOT FROZEN.


## NCGS-T-322 execution record — E-121 / HRA-029

Eighteen new Ed25519 human-review signature tests pass on exact EAX HEAD `a5469c2877e2b5e0ef81801981e129b012f54701`: push run 49397514230/job 152038048505 (734 total tests), NCGS PR run 49397525256/job 152038086245 (762 total tests), and GigaChat validation run 49397525258/job 152038086182 (762 total tests). All validate jobs succeeded with exit code 0; GigaChat analyze job 152038088943 was SKIPPED. T-322 remains PARTIAL because the real trusted registry and independent digest trust anchor are not present, and owner-approval/delegation signatures are outside this verifier. MTR remains DRAFT / NOT FROZEN.


## HRA-030 / HRA-031 execution-state reconciliation — E-123 / E-124

- **T-323 / F-033:** PARTIAL. EAX review-record candidate schema/oracle and 34 regression tests pass on exact HEAD `5e3e5edc298216b463cb10f48c1a19bbd85f806f`. Reviewer authority, attestation and owner-decision references remain opaque; durable persistence and independent verification are not executed. See HRA-030 / E-123.
- **T-324 / F-030:** PARTIAL, correcting the stale `NOT IMPLEMENTED / NOT EXECUTED` row. T-316 address oracle and HRA-012…HRA-016 event-store/witness candidates exist. Five current test classes (18 + 14 + 21 + 21 + 20) total 94 PASS on exact HEAD. Independent witness custody, trusted anti-rollback root, cross-host consensus, production integration and end-to-end AC-016 remain unverified. See HRA-031 / E-124.
- Exact-head CI for both updates: push 49716233774 (768 tests), NCGS PR 49716241353 (796 tests), GigaChat validation 49716241355 (796 tests), all SUCCESS; GigaChat analyze SKIPPED.

MTR remains DRAFT / NOT FROZEN. No NCGS acceptance criterion is closed.


## Final HRA-030 / HRA-031 register-sync CI — E-125

The complete EAX research/register snapshot at HEAD `7656c5dd864f4a1e3d61128ef0c9bef58c9cf9fd` passed exact-head verification:
- Push run 49716905159 / job 153150746082: SUCCESS; 768 tests; CHECKED_OUT_SHA equals the exact branch HEAD.
- NCGS PR run 49716911325 / job 153150767722: SUCCESS; 796 tests; merge checkout `324c0b882d3e25386c627db28c582eb0381c728c`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD `7656c5dd864f4a1e3d61128ef0c9bef58c9cf9fd`.
- GigaChat PR validation run 49716911267 / job 153150767143: SUCCESS; 796 tests. Analyze job 153150769025: SKIPPED.

This confirms the HRA-030/HRA-031 report and register changes are included in a successful full-suite run. T-323 and T-324 remain PARTIAL; all affected findings remain OPEN; MTR remains DRAFT / NOT FROZEN; no NCGS acceptance criterion is closed.


## NCGS-T-325 execution record — HRA-032 / E-126

The initial candidate snapshot at HEAD `038b67d288aa3ed945fdf0fd8842b8bd80476995` ran 826 tests in the PR/GigaChat contexts and exposed six failing actor-separation tests. The failure was preserved in push run 49726685185/job 153182795008, NCGS PR run 49726691372/job 153182814357 and GigaChat validate run 49726691399/job 153182814715. The failures exposed incorrect fixture identity aliases and authority-resolution ordering; they were corrected, not filtered or suppressed.

The follow-up added explicit authenticated/authorized identity aliases, corrected the role-resolution order, and required the action performer to carry an explicit authority reference and capability policy. Two additional negative tests cover performer authority binding and missing capability policy.

Final exact HEAD `7655937e85906ce8879fa47b86c5f0778fcee52c`:
- Push run 49727041880/job 153183948913: 800 tests, SUCCESS; checked-out SHA equals exact branch HEAD.
- NCGS PR run 49727049270/job 153183972755: 828 tests, SUCCESS; merge checkout `f060fb625c4d7ee255467c8f5147314b479b4fdf`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD; PR_HEAD_SHA equals exact branch HEAD.
- GigaChat PR validation run 49727049289/job 153183972283: 828 tests, SUCCESS; analyze job 153183974907 SKIPPED.

All 32 T-325 regression tests passed in the final suite. MTR remains DRAFT / NOT FROZEN. T-325 is PARTIAL; F-034 remains OPEN; no NCGS acceptance criterion is closed.


### T-325 source-alignment limitation

The current Documents main tree contains no canonical NCGS schema package. The event actor field names used by the EAX candidate are present in the non-merged Documents PR #4 candidate schema (blob `e512cb71acb13de45d93275512c12441358e8c4d`) and historical Rev0.3.0 schema snapshot (blob `7c27e786d3094bb8f4a69471e55990bc30102734`). Neither is a current schema file in Documents main. Accordingly, the `actor_id` / `actor_type` mapping in T-325 remains exploratory and MUST NOT be represented as a verified normative schema interpretation. See HRA-033 / E-127.


## NCGS-T-320 live adapter execution record — HRA-034 / E-128

Final code HEAD `e9a3df468c57ff42d3d1f3884377d63948d393e7`:
- Push run 49729228858/job 153191079513: 810 tests, SUCCESS; exact checkout SHA equals code HEAD; live EAX source/evidence test PASS.
- NCGS PR run 49729235203/job 153191099261: 838 tests, SUCCESS; PR_HEAD_SHA equals code HEAD; merge checkout `7459064e5881d10c66602841fef1559f0229b0b2`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + code HEAD; live test PASS.
- GigaChat validation 49729235210/job 153191099806: 838 tests, SUCCESS; live test SKIPPED because the runner has no read token; analyze job 153191101570 SKIPPED.

The initial adapter failures at commit `9f72ae4b6db6f21ffb2618cd18573e86ca5cc64b` are preserved: push 49729094502 (2 failures / 7 errors), PR 49729100447 (2 failures / 6 errors / 1 skipped), GigaChat 49729100477 (same validation result). The URL regex and missing-token test isolation were corrected; no test was filtered or weakened.

T-320 remains PARTIAL because the live test covers one EAX source artifact and one EAX evidence report only. The private Documents repository is not readable by the EAX-scoped workflow token; full cross-repository source/evidence resolution requires Owner-controlled read-only credential provisioning. The §14.3 provenance object remains absent from the source baseline-manifest schema. F-026 remains OPEN.


## NCGS-T-321 live exact-pin integration record — HRA-035 / E-129

Final exact code HEAD `0821e8ea5e471198f588b82a7fab2c1b588c032b`:
- Push 49730639594/job 153195665726: 811 tests, SUCCESS; both live exact-pin tests PASS.
- NCGS PR 49730645717/job 153195685548: 839 tests, SUCCESS; PR_HEAD_SHA exact; merge checkout `47f817f2203205f46aab48aca399e4a552e9140e`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + code HEAD; both live tests PASS.
- GigaChat validation 49730645761/job 153195685611: 839 tests, SUCCESS; live tests SKIPPED because no read token; analyze job 153195687917 SKIPPED.

Live-pinned inputs at EAX commit `cbcfe9a1ea94942fda8f8e05c5c9301403479b14`: metadata schema blob `f8fdae16428374bb006444b9537bc4e94320e443`, event guard schema blob `4233578cc3257098b3790db749eb00b00066db08`, policy blob `064837bf2892fd5d425fa73816c90948675938cd`. The test generates synthetic in-memory metadata/event/evidence fixtures; it does not fetch real lifecycle records.

Initial failure at `6c949ec7694a3d81765d32059c224f862f9545ce` preserved in run 49730555397: the test fixture double-escaped the Git blob NUL separator. Fixed and retested; no assertion weakened.


## NCGS-T-324 execution record — E-130 / HRA-036

Twelve EAX integration tests cover witness-first append, replay after witness commit without local projection, replay beyond a trusted prefix, exact checkpoint binding, local/witness divergence rejection, authority-verifier fail-closed behavior, schema validation, exact retry, event-ID byte-conflict rejection, projection-commit failure followed by recovery, and rejection before witness commit when event authority is not verified.

Final branch HEAD: `789f0bef276dec2a47333930e730241606643bf0`. Push 49736642461/job 153215212743: 823 tests, SUCCESS, exact branch HEAD. NCGS PR 49736649409: 851 tests, SUCCESS; PR head exact; merge checkout `9120f60a9d027d66464ba48ad5e571f654c1818f`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + tested branch HEAD. GigaChat validation 49736649291: 851 tests, SUCCESS, 2 skipped; analyze SKIPPED.

T-324 remains PARTIAL. The witness database is same-host/same-administration SQLite; external checkpoint and event-authority verifier are injected inputs, not independently provisioned trust services. Cross-host consensus, witness custody, signed receipts, anti-rollback root custody, power-loss durability and production lifecycle integration remain NOT VERIFIED. AC-016 remains NOT EXECUTED end-to-end. MTR remains DRAFT / NOT FROZEN; no finding or acceptance criterion is closed.


Register synchronization for HRA-036/E-130 was committed at `845222b4be65f1af643ba92bbe1444596cd84c73` after the implementation/test HEAD `789f0bef276dec2a47333930e730241606643bf0`. Exact sync-commit CI: push 49737118427 (823) SUCCESS; NCGS PR 49737126322 (851) SUCCESS; GigaChat validation 49737126265 (851) SUCCESS, 2 skipped; analyze SKIPPED.

## NCGS-T-326 execution record — E-131 / HRA-037

Added an EAX-only semantic revision-diff candidate that hashes exact before/after source bytes, extracts numbered clause blocks and preamble, requires exact changed-section coverage and section hashes, rejects unknown impact, checks the declared classification against the per-section impact and SemVer increment, and requires migration/consumer/regression/compatibility/Owner-decision references appropriate to MAJOR/MINOR/PATCH. Twenty-four regression tests pass, including a Git-blob SHA check against the exact pinned current Rev0.3.2 canonical source snapshot and parsing of §§13.1, 14.1 and 24.6.

Implementation/test HEAD: `214efd908d5897e14545d802739d223f8c42e7ee`. Push 49739027996/job 153223000228: 847 tests, SUCCESS, exact branch HEAD. NCGS PR 49739034564/job 153223019428: 875 tests, SUCCESS; PR head exact; merge checkout `67c2c8fb02fee01d47043555695f55c3ee86dee0`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + tested branch HEAD. GigaChat validation 49739034354/job 153223018908: 875 tests, SUCCESS, 2 skipped; analyze SKIPPED.

T-326 remains PARTIAL: Documents main has no predecessor NCGS revision artifact to compare with Rev0.3.2. The impact class is a human/reviewer declaration; the oracle checks consistency and evidence-reference presence, not semantic truth or reference authenticity/resolution. No real migration, consumer inventory, Owner approval, or activation was performed. F-029 remains OPEN; T-315 remains PARTIAL; MTR remains DRAFT / NOT FROZEN.

## NCGS-T-323 execution record — HRA-038 / E-132

The 22 new cross-binding tests pass. Implementation/test HEAD `1d03df5d6b707bb68ad90423b0d7f9a837f99754`: push 49797871164/job 153421989897 (869 tests) SUCCESS; NCGS PR 49797880385/job 153422020368 (897 tests) SUCCESS, PR head exact, merge checkout `485d3fc897ba380cc9046227e692509db914d433`; GigaChat validation 49797880423/job 153422020821 (897 tests, 2 skipped) SUCCESS, analyze SKIPPED. Initial fixture defect and failed runs 49797699516, 49797710725 and 49797710766 are retained in HRA-038.

T-323 remains PARTIAL: the resolver and registry trust digest are injected; no authenticated registry trust root, real external attestation records, canonical lifecycle store, durable persistence or independent Auditor verification exists. F-033 and F-028 remain OPEN; MTR remains DRAFT / NOT FROZEN.


## NCGS-T-329 execution record — HRA-039 / E-133

Fourteen owner-approval signature tests pass on exact implementation/test HEAD `11f39385835428f8174a488153ee443ff46ab6ae`. Push 49801860190/job 153435819081: 883 tests SUCCESS; checked-out SHA exact. NCGS PR 49801868946/job 153435849164: 911 tests SUCCESS; PR head exact; merge checkout `c6c3eca2e5c4d6b3a1691d6fb4b1b1f69ab14386`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + tested branch HEAD. GigaChat validation 49801868991/job 153435850013: 911 tests SUCCESS; analyze SKIPPED. T-329 PARTIAL: registry trust-root custody, real owner identity/key lifecycle, owner-delegation semantics and Owner-approved signature profile remain NOT VERIFIED. F-011 remains OPEN; no acceptance criterion closed.


## HRA-039 register synchronization verification — EAX commit e0a75b9c28116f1a4063da88a6ad254588eb9398

The HRA-039 report, Findings Register, Master Test Register, Evidence Register, Change Ledger, Master Research, Document Sync and Audit Handoff were committed together at EAX research branch HEAD `e0a75b9c28116f1a4063da88a6ad254588eb9398`, parent implementation/test HEAD `11f39385835428f8174a488153ee443ff46ab6ae`. Read-back confirmed all eight files contain the HRA-039 update.
- Push run [49802524165](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802524165), job `153438125320`: SUCCESS; 883 tests; checked-out SHA exactly equals sync commit.
- NCGS PR run [49802535467](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535467), job `153438163077`: SUCCESS; 911 tests; PR head equals sync commit. Merge checkout `c54fe8cee415ad2e98c87bdfe7bbbf2c01d26e7d`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + sync commit; PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat PR validation [49802535477](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535477): SUCCESS; 911 tests; analyze SKIPPED.

This verifies the synchronized register/report snapshot, not normative NCGS acceptance. F-011 remains OPEN; T-329 PARTIAL; no Owner approval, independent closure or Documents source change.


## NCGS-T-329 final execution record — HRA-039 / E-133

Fifteen owner-approval signature tests pass on latest implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f`. Push 49803268110/job 153440661243: 884 tests SUCCESS; checked-out SHA exact. NCGS PR 49803282300/job 153440716620: 912 tests SUCCESS; PR head exact; merge checkout `10f03d8d1e140183458d0e12fbcf72d8aa6a6d3b`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + tested branch HEAD. GigaChat validation 49803281814/job 153440710111: 912 tests SUCCESS; analyze SKIPPED. T-329 PARTIAL; F-011 OPEN; no acceptance criterion closed.


HRA-039 final synchronization: implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f` (15 tests; push 49803268110 / 884 SUCCESS; NCGS PR 49803282300 / 912 SUCCESS; GigaChat 49803281814 / 912 SUCCESS, analyze SKIPPED). Final register/report sync commit `2eb2a56ec912b8d799936e89f08e3dc980e053bb`: push 49803715092 / 884 SUCCESS; NCGS PR 49803727540 / 912 SUCCESS; GigaChat 49803727699 / 912 SUCCESS, analyze SKIPPED. All final run heads and PR head were checked against the exact commit.


| NCGS-T-330 | MANDATORY | F-034 / HRA-040 | Protected governance artifact × role × actor-type negative matrix: record_author, event_creator and cryptographic_signer for AI/AUTOMATION across OWNER_DECISION, HUMAN_ATTESTATION, DELEGATION and TRANSITION_EVENT; include human positive controls and automation persistence-writer boundary control | AI/AUTOMATION author/create/sign paths rejected for protected records; valid human controls pass; persistence-only automation not conflated with record authorship | Independent role-policy oracle plus exact resolver/signature fixtures | NOT EXECUTED — static gap identified; no runtime test or CI execution in HRA-040 |

## NCGS-T-330 planning record — HRA-040 / E-134

T-330 is a proposed discriminating test matrix only. It has not been implemented or executed. Existing T-325 CI results do not cover the missing actor-role counterexamples. MTR remains DRAFT / NOT FROZEN; NCGS-F-034 remains OPEN; no AC-021/AC-016 status changes.


| NCGS-T-331 | MANDATORY | F-034 / HRA-040-CORR-001 | Protected governance artifact × AI role matrix: AI event_creator and AI cryptographic_signer rejection; retain AI record_author rejection; include valid HUMAN positive controls | AI cannot create or sign protected governance records; valid human controls pass | Actor-role oracle with exact identity and signature fixtures | NOT EXECUTED — narrowed candidate test proposal only |

## NCGS-T-330 scope correction — HRA-040-CORR-001

T-330's original broad AI/AUTOMATION matrix is superseded. Do not treat AUTOMATION as prohibited by §24.8 line 770 without an Owner-controlled interpretation. Automation authority and persistence-writer semantics remain UNKNOWN / UNDERSPECIFIED. T-331 narrows the mandatory negative checks to AI; it is NOT EXECUTED. MTR remains DRAFT / NOT FROZEN.
