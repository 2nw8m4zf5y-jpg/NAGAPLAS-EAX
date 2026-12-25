# NCGS Findings Register

| ID | Severity | Category | Evidence | Root cause | Correction / disposition | Status |
|---|---|---|---|---|---|---|
| NCGS-F-001 | HIGH | Normative identity / hash | Rev0.3.0 header and §27 carried mutable status; §24.4 forbids mutable approval state in normative Markdown | Current lifecycle state was embedded in hashed normative bytes | Corrected in Rev0.3.1 on Documents PR #4: removed header status and replaced §27 with a static pointer to external metadata/event records. Exact source SHA 3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c; exact-commit CI 12/12 PASS. | CORRECTED IN PROPOSAL / OWNER APPROVAL PENDING |
| NCGS-F-002 | HIGH | Lifecycle schema false positive | Source schema accepted DRAFT / approve / ACTIVE, forbidden by §24.3 | Schema omitted complete state/event/target matrix | Corrected in candidate schema applied to Documents PR #4. Exact schema SHA e512cb71acb13de45d93275512c12441358e8c4d; all 19 defined rows accepted; illegal pair rejected; exact-commit CI 12/12 PASS. | CORRECTED IN PROPOSAL / OWNER APPROVAL PENDING |
| NCGS-F-003 | MEDIUM | Lifecycle completeness | INITIALIZE and TRANSITION_REJECTED existed in schema but lacked full semantics in §24.3 | Schema vocabulary and normative state machine diverged | Candidate semantics added to Rev0.3.1 §28.1 and schema: null→DRAFT sequence-1 initialization; state-preserving rejected attempt with reason. Schema tests pass. | CORRECTED IN PROPOSAL / OWNER APPROVAL PENDING |
| NCGS-F-004 | MEDIUM | Bootstrap / acceptance | AC-022 baseline validation vs AC-018 approved baseline; exception explicitly names Rev0.2.0 | Pre-approval pilot manifest and Rev0.3 adoption path undefined | No policy patch applied; investigate provisional pilot manifest distinct from approved baseline and exact exception scope. | UNDERSPECIFIED |
| NCGS-F-005 | MEDIUM | Nested schema strictness | Nested objects in multiple schemas omit additionalProperties | Extension policy is not explicit | No schema changes until extension/version policy is specified and compatibility impact is tested. | INVESTIGATING |

The first three findings are corrected in the proposed Rev0.3.1 branch state only. The PR is still Draft and unmerged; these are not owner-approved norms and do not close NCGS as a whole.


## Holistic cross-section findings — source Rev0.3.2

### NCGS-F-006 — Document-control fields conflict with immutable normative identity
Severity: HIGH. Category: cross-section normative consistency. Status: CORRECTED IN PROPOSAL / SYNC_VERIFIED / OWNER APPROVAL PENDING.

Evidence: Rev0.3.1 §9 item 1 required "status", reviewers and dates in every contract's document control. §§24.4 and 28.2 prohibit mutable current lifecycle/approval state, reviewer assignments, current review outcome and generated timestamps in normative Markdown. Read together, these provisions created a direct ambiguity for every child contract. Rev0.3.2 §29.1 replaces §9 item 1 with immutable document identity fields and directs mutable workflow data to metadata and append-only records. Documents source blob: ada08305479286482475d92a43a09bcbe681f9d6; Documents commit: d4dbb3c34d12bbf28941425eca99df43a149a954. This correction is proposed, not owner-approved.

### NCGS-F-007 — Nested schema objects accept undeclared properties
Severity: MEDIUM. Category: schema strictness / extension policy. Status: INVESTIGATING.

A structural scan of the seven Draft 2020-12 schemas found 11 nested object schemas without an explicit additionalProperties or unevaluatedProperties policy. Under Draft 2020-12, omission leaves additional properties permitted. EAX test `test_f005_nested_unknown_property_counterexamples_are_accepted` reproduced acceptance in all 11 locations. This establishes current permissiveness, not yet a normative violation: NCGS has not specified whether nested extensions are forbidden or allowed through a versioned extension namespace. No schema patch is applied pending a documented compatibility policy.

### NCGS-F-008 — CI declared date/time formats without asserting them
Severity: MEDIUM. Category: validation false positive. Status: CORRECTED IN PROPOSAL / SYNC_VERIFIED / OWNER APPROVAL PENDING.

The schema package declares date/date-time formats, but the previous CI used Draft202012Validator without FormatChecker; python-jsonschema does not assert format by default. Rev0.3.2 CI now installs `jsonschema[format]==4.23.0`, uses FormatChecker, and tests all 12 declared date/date-time fields. Documents PR and push CI on exact commit d4dbb3c34d12bbf28941425eca99df43a149a954 passed 13 tests.

### NCGS-F-009 — Acceptance-criterion uniqueness test had a false-negative path
Severity: MEDIUM. Category: test-oracle defect. Status: CORRECTED IN PROPOSAL / SYNC_VERIFIED / OWNER APPROVAL PENDING.

The old assertion compared sorted(set(ids)) with the expected range, so duplicate IDs could be erased before comparison. The first attempted fix used a whole-document regex and failed CI because references to AC IDs outside criterion rows were counted (25 and 29 matches versus 22 unique IDs). The corrected parser matches only Markdown acceptance-table rows and asserts raw count equals unique count. The failed runs are retained in E-013; the corrected 13-test CI passes on the exact Documents head.

### NCGS-F-010 — Relation schema cannot represent every normative dependency-edge field
Severity: HIGH. Category: graph model / schema traceability. Status: DISCOVERED.

§24.2 requires relation edges to identify source/target requirement IDs and an exit condition. The `contract-record.schema.json` relation item currently defines relation_id, relation_type, optional dependency_type, target_id, target_revision, rationale and owner, but has no source_requirement_id, target_requirement_id or exit_condition. EAX structural test reproduces this gap. A proposed schema/data-model correction and compatibility analysis are required; no Documents patch yet.

### NCGS-F-011 — Approval decision artifact has no dedicated schema
Severity: HIGH. Category: approval provenance / machine validation. Status: DISCOVERED.

§28.3 requires a separate immutable approval-decision artifact bound to contract_id, exact revision and spec_hash, and referenced by the approval transition. The seven-schema package contains no approval-decision schema; the transition schema's owner_decision_ref is only a string. The required artifact shape, canonical location, identity, signature/authority binding and validation rules are not fully specified.

### NCGS-F-012 — Referenced lifecycle metadata and event artifacts are absent from Documents PR tree
Severity: MEDIUM. Category: operational bootstrap / persistence. Status: OBSERVED / NOT IMPLEMENTED.

The live PR #4 tree contains the normative source and seven schemas but no `contracts/NCGS/NAGAPLAS-CGF-001.meta.json` and no `contracts/NCGS/events/` directory. Direct file/directory reads returned 404 and the complete recursive tree contains neither path. This is consistent with the proposal's explicit statement that the registry/lifecycle system is not yet implemented; it means no current approval or activation can be established and AC-001/002/016/017/018 remain unproven.


### NCGS-F-013 — AC-018/AC-022 bootstrap and revision-binding ambiguity
Severity: HIGH. Category: lifecycle bootstrap / acceptance dependency / versioning. Status: UNDERSPECIFIED / INVESTIGATING.

§24.10 grants a one-time approval exception only for NCGS Rev0.2.0 and explicitly prohibits reuse for later NCGS revisions. The current proposed source is Rev0.3.2. §24.9 requires AC-022 to demonstrate two pilot contracts through metadata, graph, lifecycle, evidence and baseline validation. §24.10 requires AC-022 PASS before owner approval, while the AC-018 final baseline manifest is described as containing the exact NCGS revision's approval record and APPROVED event, which can only exist after approval. If AC-022's "baseline validation" means validation of that same final AC-018 manifest, the approval guard has no reachable pre-approval state. EAX test `test_f013_bootstrap_cycle_under_final_baseline_interpretation` reproduces this conditional deadlock under that explicit interpretation.

This is not yet a proof that every interpretation deadlocks: AC-022 might use a provisional candidate baseline distinct from the final AC-018 manifest. However, the normative text does not define such an artifact, its authority, hash identity, validation boundary or conversion to the final manifest. It also does not specify whether Rev0.2.0 must be approved first and then superseded by Rev0.3.2, or whether the one-time exception should bind to the first exact revision submitted for ratification. The choice changes approval semantics and requires owner review. Do not silently widen or reinterpret the Rev0.2.0 exception.

Required next evidence: finite lifecycle model for each candidate path; exact artifact definitions for provisional/final baseline; version-transition and migration proof; negative tests for approval before baseline completion.

## Research infrastructure finding — EAX-CI-F-001

Severity: MEDIUM. Category: CI trigger coverage / source identity. Status: CORRECTED IN EAX RESEARCH BRANCH; CI VERIFICATION PENDING.

The NCGS audit workflow path filters listed individual lifecycle/holistic scripts but omitted the newly added `.github/scripts/ncgs_bootstrap_model.py` and `.github/scripts/test_ncgs_bootstrap_variants.py`. A script-only change to either could therefore fail to trigger the push/PR workflow. The push list also duplicated `test_ncgs_holistic_findings.py`. In addition, the checkout step was labelled "Checkout exact revision" although `actions/checkout@v4` uses the PR merge ref by default.

Correction: both event path filters now cover `.github/scripts/**`; duplicate entries are removed; the checkout step explicitly documents PR merge-ref behavior; a source-identity step prints checked-out SHA, event SHA, and PR head/base SHAs; the test step name now describes the complete discovered Python regression suite.

Related CI count difference is not a flaky collection defect: push run 49170158848 checked out head commit `523db0837d19b385b60d16e2930e69a46670e35c` (241 tests). PR run 49170165747 checked out synthetic merge commit `9cb5a94d7e69f247d8079d7f03c4ea8771154a0e`, merging that head into base `74c0383a8c35c318cd0784334f2d9ac70e010260` (244 tests). The merge/base test file blob `e709829a6f1242e582476de3159eeb5ead4d90a3` contains exactly three additional existing GigaChat Runner tests absent from branch-head blob `f95a3d330f17c43272899e650b9fd9a8d587435b`. Thus both runs passed different source trees; the count delta is an expected integration-tree difference, not a random test-discovery discrepancy.

This is an EAX research infrastructure finding, not a normative NCGS requirement.

## NCGS-F-010 — Relation-edge schema completeness research update

Exact source: Rev0.3.2 §24.2; contract-record schema blob `f8fdae16428374bb006444b9537bc4e94320e443`. The current relation item requires relation_id, relation_type, target_id, target_revision, rationale and owner, but lacks source_requirement_id, target_requirement_id and exit_condition.

EAX-only candidate adds those three required non-empty fields. The parent metadata contract_id/revision is treated as source identity; target_id/target_revision pin the target. A separate graph oracle checks global relation ID uniqueness, source/target requirement existence, exact target revision existence and HARD_PREREQUISITE strongly connected components. Non-hard cycles remain permitted.

Still UNDERSPECIFIED: whether dependency_type is required for every edge; which relation types require reciprocal links; whether exit_condition must be machine-evaluable/structured; source of authoritative requirement-ID inventories; hard-prerequisite activation/bootstrap readiness. Candidate does not close nested objects because F-007 extension policy remains unresolved.

Status: CANDIDATE SCHEMA + RESEARCH ORACLE ADDED / CI PENDING / NOT NORMATIVE / NO DOCUMENTS PATCH.

## EAX-CI-F-001 — CI source identity and trigger coverage correction

Status update: CORRECTED / VERIFIED ON EAX HEAD `1b4c4b5a658940b89a8e088a45283bd907a8efbb`. Push run 49170885239/job 151261169290: SUCCESS, 241 tests, checked-out SHA equals branch commit. PR run 49170891070/job 151261188192: SUCCESS, 245 tests; checked-out merge SHA b9742843b01cd3e743d0905b1f8cbbae195ade92; PR head 1b4c4b5a658940b89a8e088a45283bd907a8efbb; base 5a913d3b42721c7be047d9f1177a9f023a0c4c2c. The workflow path filter now covers .github/scripts/** and emits source identities. Script-only trigger behavior is statically verified from the path glob; no isolated script-only event was generated.

### NCGS-F-010 candidate robustness follow-up

Candidate schema fields `relation_id`, `rationale`, `owner`, `source_requirement_id`, `target_requirement_id` and `exit_condition` now reject whitespace-only strings; `minLength: 1` alone would have accepted them. SCC analysis changed from recursive Tarjan to iterative Kosaraju after identifying recursion-depth risk on large graphs. A 1,200-node chain regression test was added. These are candidate/oracle corrections only; CI pending.

## Research infrastructure finding — EAX-CI-F-002

Severity: LOW. Category: CI provenance / event-vs-merge base identity. Status: CORRECTION COMMITTED; CI PENDING.

On PR run 49171742621, the event payload reported base SHA `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`, while the checked-out synthetic merge commit `310eb6561de401fa98cbeff10f3e00778c73c344` had first parent `1301c95df04aa909749b06ac770e5e203fe66951` and second parent branch head `ff3445eda8f47fcf6180abca3ae9c3b8b99b8313`. Main ref was observed at `1301c95...`. This is consistent with the base branch advancing after the PR event payload was created; exact timing is not proven.

The checked-out merge SHA and its Git parents identify the tested tree. The event base SHA is a point-in-time event field, not guaranteed to equal the merge commit's first parent when a run is queued. Workflow correction renames the field to `PR_EVENT_BASE_SHA` and prints `CHECKED_OUT_PARENTS` from Git, removing the ambiguity.

### EAX-CI-F-002 — shallow-checkout limitation discovered

The first source-identity correction printed `CHECKED_OUT_PARENTS`, but Actions checkout defaulted to `fetch-depth: 1`. On PR run 49172004520, `git rev-list --parents -n 1 HEAD` returned only the merge SHA, hiding both parent SHAs at the shallow boundary. Thus the first correction did not yet prove the actual merge parent. Workflow now sets `fetch-depth: 2` so the checked-out commit and its direct parents are available. Exact verification remains pending.

### EAX-CI-F-002 verification event

Status: CORRECTED / VERIFIED on EAX head `d10f6c503fb86af73df92e63bbc2f71bb361aa60`. With `fetch-depth: 2`, push run 49172189230 logs checked-out commit and its direct parent. PR run 49172194243 logs merge SHA `d1202e464ee5c831b92e6d5d04ccda781019c49b` and both parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `d10f6c503fb86af73df92e63bbc2f71bb361aa60`; Git Data API confirms the exact same parents. Event payload base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c` remains separately labelled `PR_EVENT_BASE_SHA`. No identity ambiguity remains in the workflow logs.

## NCGS-F-011 — Approval decision artifact research update

§28.3 requires a separate immutable decision artifact bound to contract_id, exact revision and spec_hash and referenced by the approval transition. Current seven-schema package has no approval-decision schema. Current event schema's owner_decision_ref is only a string and is not content-digest bound. Current baseline manifest schema has no declared bootstrap_approval object to bind the initial approval decision and APPROVED event.

EAX candidate adds:
1. `approval-decision.schema.json`: decision_id, exact contract/revision/spec_hash, approving owner, time, scope, rationale, authority/authenticated identity refs, evidence refs and Ed25519 signature envelope;
2. approval event candidate requires owner_decision_ref plus owner_decision_sha256;
3. initial bootstrap baseline candidate requires exact decision ref/hash and approved event ref/hash.
Independent oracle verifies exact event/decision binding, byte digest, actor identity, authority snapshot, time order, AI human-attestation link, manifest references, transition_head and no premature activation.

Security extensions (signature, authority refs and raw-byte digest) are candidate design choices, not direct source mandates. Signature verification, trusted registry resolution, append-only persistence and event-chain verification remain NOT EXECUTED.

Status: CANDIDATE CREATED / CI PENDING / NOT NORMATIVE.

## NCGS-F-014 — Reject transition lacks required owner-decision reference

Severity: HIGH. Category: lifecycle decision provenance. Status: DISCOVERED.

§24.3 requires the reject transition to have an authorized owner decision and states every event binds decision/evidence references. The current `contract-transition-event.schema.json` requires `owner_decision_ref` for `event_type=approve` only. A structurally valid `event_type=reject`, `IN_REVIEW → REJECTED` can omit owner_decision_ref. This leaves the rejection decision provenance unbound at schema level.

Counterexample is retained in `.github/scripts/test_ncgs_approval_binding.py`. F-011's candidate schema currently formalizes APPROVE only; rejection artifact semantics remain an owner-controlled design question. No Documents patch.

### NCGS-F-011 / F-014 candidate execution update

Source path correction verified on EAX head `59a458eeffe9f3be4c5bc563ae743effb4fa798a`; push and PR CI both SUCCESS, 22 approval-binding tests passed. One planned test T-069 (bootstrap manifest transition_head equality) was missing from that commit; added immediately after the run and awaits CI. No candidate test was removed; initial FileNotFoundError evidence E-038 remains.

### NCGS-F-011 / F-014 candidate test verification

Status update: EAX candidate schemas and independent approval-binding oracle passed all 23 tests in both exact-head push and PR merge CI on EAX head `2390537f8efd556a067781d4f98206b7b9b138ef` (E-040). F-011 remains OPEN at normative level because signature verification, trusted authority registry resolution, append-only artifact storage and event-chain verification are not implemented. F-014 is CONFIRMED: the current source event schema accepts a valid reject event without owner_decision_ref. No Documents normative patch.

## NCGS-F-012 — Complete-tree absence verification

Status update: VERIFIED ABSENCE IN CURRENT DOCUMENTS TREE / ADOPTION GAP.

The recursive Git tree for Documents branch `contracts/120-functions-and-ai-copilot-20261213`, commit `3250d017b83ae67d3f2e97bdfa0fb4641f070054`, tree `356d7835cbc0df355b7704f298cb66ee988f12b3`, returned 35 paths with `truncated=false`. Exact inventory is preserved at `docs/ncgs/evidence/DOCUMENTS_TREE_INVENTORY_2026-12-14.json`.

Observed:
- zero files ending `.meta.json`;
- zero lifecycle event record/catalogue paths;
- one transition-event schema, which is a schema definition, not an event instance;
- seven NCGS schemas;
- zero generated `baseline-manifest.json` instances;
- zero pilot validation artifacts;
- two non-schema JSON artifacts inspected; neither contains event_id, event_hash, owner_decision_ref or meta_hash.

Classification: adoption/implementation evidence gap, not a contradiction in the proposed standard. AC-016, AC-018 and AC-022 remain NOT EXECUTED. No sidecars/events were fabricated; no Documents source was modified.

### NCGS-F-012 inventory classifier correction

First CI attempt failed because the pilot artifact classifier matched substring `pilot` inside `AI-COPILOT-CPP20`. This was a false positive in the research classifier, not an inventory error. Corrected to token-boundary matching for path components. The original complete tree inventory remains unchanged; no test removed. Corrective CI pending.

### NCGS-F-012 verification event

The classifier correction is CI-verified on EAX head `f03419e69a4a258ede9b59d451382da63663a5a7`: push run 49174217607/job 151271852891 SUCCESS (286 tests); PR run 49174221974/job 151271866715 SUCCESS (296 tests). All seven inventory tests passed in both. The earlier substring false positive E-042 remains preserved. F-012 status: VERIFIED ABSENCE IN COMPLETE SOURCE SNAPSHOT / ADOPTION GAP / NOT A NORMATIVE CONTRADICTION.

### NCGS-F-007 source schema drift detail

The AI provenance duplication is more inconsistent than initially classified. contract-record lacks `minLength:1` for `provider`, `model_version`, `tool_calls.call_id` and `tool_calls.tool_name`; evidence-bundle enforces all four and closes the AI provenance/tool-call objects. Candidate strict and namespaced sets now align these field constraints in addition to the selected closure/extension policy. First candidate parity test failure E-045 is preserved; corrected CI pending.

### NCGS-F-005 / F-007 candidate verification event

Status: CANDIDATE TESTS PASS / OWNER POLICY DECISION REQUIRED / NOT NORMATIVE. All 12 schema-policy tests passed on EAX head `c368056bd4211dea5d75c6dcf3c903f6ff17269e` in push and PR CI (E-046). Both candidate sets close all 13 nested data-object schemas. Namespaced candidate permits only the optional `extensions` map with `x-*` keys. Source AI provenance drift is characterized; candidate copies harmonize four minLength constraints. No Documents schema changed.

### NCGS-F-014 — Owner-decision provenance gap across lifecycle transitions

Confirmed source gap: §24.3 requires an authorized owner decision for `reject`, `reopen_for_revision`, `withdraw` and `reinstate`, and every event binds decision/evidence references. The current transition-event schema requires `owner_decision_ref` only for `approve`; all four other owner-controlled transition types can validate without it.

EAX candidate correction:
- `owner-decision.schema.json` supports REJECT, REOPEN, WITHDRAW and REINSTATE with exact contract_id, revision and spec_hash binding, decision maker, timestamp, scope, rationale, authority/authenticated identity refs, evidence refs and signature envelope;
- `rejection-decision.schema.json` is a REJECT-specific profile;
- event candidate requires owner_decision_ref plus owner_decision_sha256 for approve, reject, reopen_for_revision, withdraw and reinstate;
- independent oracle checks event/decision type mapping, allowed state pair, exact revision/hash, reference, exact stored-byte digest, authorized decision maker and timestamp ordering.

Candidate event-writer policy: a HUMAN event actor must match decision_maker_id; AI/AUTOMATION may only persist a separately authenticated owner decision. This separates decision authority from event persistence and is a candidate choice, not a normative interpretation.

Status: CANDIDATE CREATED / CI PENDING / NOT NORMATIVE.

### NCGS-F-014 candidate verification event

Status: SOURCE GAP CONFIRMED / CANDIDATE TESTS PASS / NOT NORMATIVE. The current schema permits owner-decision transitions reject, reopen_for_revision, withdraw and reinstate without owner_decision_ref. The candidate event schema requires reference plus digest for all four. All 14 candidate tests passed in push and PR CI on EAX head `fe8be2d629bbe3fd6d112ddfb18db179dd5e5a8e` (E-049). No Documents schema changed. Signature verification and trusted authority resolution remain NOT EXECUTED.

### NCGS-F-014 final candidate CI confirmation

EAX head `a143eeb9448550b0e71b6cfa2250e3d03465b0cf`: push run 49176452134 SUCCESS (312 tests); PR run 49176460287 SUCCESS (322 tests). All 14 owner-decision tests passed. Candidate binds reject/reopen/withdraw/reinstate to exact owner decision references and digests. Source gap remains; no Documents patch or owner approval.

### NCGS-F-015 candidate verification event

Status: RESEARCH ORACLE EXTENSION PASS / PRODUCTION NOT VERIFIED / POLICY UNDERSPECIFIED. All 20 graph-governance tests passed on EAX head `f7f45bacafd7fbe7733afa06343fb7c938eceea2` in push and PR CI (E-052). The candidate covers supersession cycles, configured reciprocity, hard-prerequisite readiness/bootstrap and lifecycle impact. Reciprocity matrix, non-hard dependency resolution, migration compatibility proof, conflict persistence and requirement-risk projection remain open.

### NCGS-F-010 / F-007 integrated candidate update

The original F-010 relation candidate was not integrated with F-007 nested-schema closure and AI provenance harmonization. Two integrated full contract-record candidates now exist:
- strict: relation edge object closed with `additionalProperties:false`;
- namespaced: relation edge object closed, with optional `extensions` map restricted to `x-*` keys.

Both retain source_requirement_id, target_requirement_id and exit_condition as required fields and carry F-007 AI provenance minLength harmonization. dependency_type remains optional because §24.2 does not state with complete precision whether every edge requires it. This is an explicit unresolved policy item, not an accidental omission.

Status: INTEGRATED CANDIDATES CREATED / CI PENDING / NOT NORMATIVE.

### NCGS-F-015 corrected-fixture verification

All 20 graph-governance tests passed on EAX head `08ee40cc12e8eb64de1e7af4c814e339c3bb6b23` in push and PR CI (E-054). Supersession fixtures now have valid requirement endpoints, eliminating unrelated dangling-reference noise. F-015 remains partially open for reciprocity matrix, non-hard dependency semantics, migration compatibility proof and append-only conflict persistence.

### NCGS-F-010 / F-007 integrated candidate verification

Status: INTEGRATED CANDIDATE TESTS PASS / OWNER POLICY OPEN / NOT NORMATIVE. Both strict and namespaced relation schemas pass Draft 2020-12 validation, retain the three required relation fields, enforce closed relation objects, preserve AI provenance harmonization and validate their respective extension behavior. All nine integration tests and 15 relation-oracle tests passed on EAX head `351b65676d360899ce35f766c178e15aa5c996b8` (E-055). dependency_type remains optional pending owner decision. No Documents source changed.

## NCGS-F-016 — Event hash-chain integrity not covered by lifecycle oracle

The existing lifecycle oracle validates state/event/target transitions but does not calculate event_hash or verify previous_event_hash linkage, contiguous sequence, duplicate event IDs or chain identity. Candidate raw-byte verifier added with RFC 8785 JCS and SHA-256; it omits only event_hash and retains previous_event_hash, matching §24.4. It rejects duplicate JSON keys, non-finite numbers, invalid UTF-8/Unicode and malformed chains.

Added independent Node 22 ECMAScript canonicalization reference and pinned Python rfc8785 0.1.4 implementation. Test suite includes RFC Appendix B number vectors, RFC primitive serialization sample, UTF-16 property ordering, cross-implementation parity and chain corruption cases.

Status: CANDIDATE CREATED / CI PENDING / PRODUCTION NOT VERIFIED. AC-016 remains NOT EXECUTED until append-only storage and authorization/transition integration are verified. AC-017 remains NOT EXECUTED until cross-platform vector runs are retained.

### NCGS-F-016 — Candidate verification extension

Candidate verifier now:
- calculates event hashes from RFC 8785 JCS UTF-8 bytes after omitting only `event_hash`, retaining `previous_event_hash`;
- verifies duplicate IDs, contiguous sequence, fixed contract/revision/spec_hash identity, genesis shape, previous-hash linkage and state continuity (`from_state` must equal the preceding event's `to_state`);
- optionally validates each parsed event against a supplied Draft 2020-12 event schema with `FormatChecker`, including owner-decision reference and digest requirements for approve/reject/reopen_for_revision/withdraw/reinstate;
- reports missing schema properties in deterministic diagnostics.

Exact-head CI PASS on EAX `30a6045e9e34669aecaa829d0ff5662fde622bb5`: push run 49218891898 (372 tests) and PR run 49218897475 (382 tests); GigaChat Runner PR regression run 49218898155 also SUCCESS (382 tests). All six added HRA-011 tests passed. Earlier failures and corrections are preserved in E-058 / HRA-011.

Status remains CANDIDATE VERIFIED IN RESEARCH CI / NOT PRODUCTION-VERIFIED. AC-016 is not satisfied until immutable append-only persistence, transaction/fork/truncation controls, transition guard integration and trusted actor/decision authority are verified. AC-017 is not satisfied until canonicalization vectors pass on separate supported OS/runtime environments. No Documents file changed.

| NCGS-F-017 | HIGH | Append-only event-store integrity / implementation evidence | Rev0.3.2 §24.3 requires immutable append-only lifecycle transition events; HRA-011 shows a valid hash-chain prefix cannot reveal tail truncation without an external trusted head/sequence | Hash-chain verification proves internal consistency of supplied bytes, not persistent append-only behavior, tail completeness, atomicity or concurrency safety | EAX HRA-012 abstract model and HRA-013 SQLite prototype add immutable event rows, transaction/CAS checks and external-anchor validation. 32 combined tests pass. External checkpoint custody, cross-process/crash proof and production deployment remain absent. | CANDIDATE VERIFIED / NOT PRODUCTION-VERIFIED |

### NCGS-F-017 — Append-only event-store verification gap

A self-contained hash chain cannot detect truncation of a valid suffix: the remaining prefix still verifies. HRA-012 adds a candidate protocol model that binds a snapshot to a separately trusted head hash and expected sequence, rejects stale compare-and-swap writers, preserves prior event bytes as an exact prefix and rejects invalid candidates. This does not establish a real persistent store. A protected checkpoint, atomic event+head commit, crash recovery and actual concurrency behavior remain unimplemented and unverified. AC-016 remains NOT EXECUTED end-to-end.

| NCGS-F-018 | HIGH | Trusted checkpoint custody / crash-consistency evidence | HRA-012/013 require a trusted head hash and sequence supplied independently of the SQLite event database; the prototype updates only its in-memory checkpoint after commit and returns it to the caller | Event database and checkpoint are not committed through one independently protected transaction; crash after database commit but before external checkpoint persistence can leave a stale witness. A party able to roll back both can defeat truncation detection. | Keep checkpoint custody as a separate unresolved integration requirement. Prototype must not claim end-to-end AC-016 until a durable witness/anchor protocol, crash recovery and cross-process concurrency are independently tested. | OPEN / NOT IMPLEMENTED |

### NCGS-F-017 / F-018 — SQLite prototype verification

HRA-013 adds a research-only SQLite implementation with WAL, synchronous=FULL, immutable event-row triggers, immutable store identity fields, `BEGIN IMMEDIATE`, expected-head/sequence checks, atomic event-row plus metadata update, and rollback on failure. The prototype was tested for close/reopen byte fidelity, UPDATE/DELETE rejection, stale second connection, rollback, direct trigger-bypass truncation detection using the external anchor, and malformed/duplicate candidates.

The SQLite database is not its own trusted witness. The caller supplies the trusted head/sequence at open and receives the next checkpoint after commit; independent durable checkpoint custody is not implemented. F-017 is therefore candidate-prototyped, not closed. F-018 remains OPEN.



### NCGS-F-018 — HRA-014 protocol model refinement

The HRA-013 checkpoint is not sufficient for local-store reconstruction because it stores only a trusted head/sequence, not the event payloads. A viable candidate protocol needs a durable external witness log that retains exact event bytes (or an independently durable payload reference), provides atomic append/CAS, and is the commit linearization point. The local store becomes a rebuildable projection. HRA-014 models crash recovery, idempotent lost-response retry, conflicting event quarantine and witness rollback detection against a separate anchor.

Status: PROTOCOL MODEL ADDED / CI PENDING / PHYSICAL WITNESS CUSTODY NOT ESTABLISHED. The model assumes witness durability, linearizability and anti-rollback custody; it does not prove them. F-017 and F-018 remain OPEN.


### HRA-015 — SQLite witness prototype evidence update

A separate file-backed SQLite witness prototype now exercises exact-byte event custody, transactional head advancement, process termination at three commit windows, and two-process compare-and-swap. Initial exact-head CI failed only at T-233's backup-restore fixture; 20/21 witness tests passed individually. The fixture was corrected to remove stale WAL/SHM sidecars before restoring the older database image; corrected CI is pending. This is not yet evidence of independent trust custody because both primary and witness files share the same host and administrative boundary. F-017/F-018 remain OPEN.


### HRA-015 corrected witness backend result

The separate SQLite witness prototype passed its corrected 21-method suite on exact-head CI E-068, including process-crash rollback windows, ambiguous-response idempotency, cross-process CAS and backup rollback detection against an external expected head. The first run's T-233 failure is preserved in E-067; the fixture correction clears stale WAL/SHM sidecars and passed on rerun. This prototype remains on the same host/filesystem/admin boundary and is not an independent trust domain. F-017/F-018 remain OPEN.


### HRA-016 — witness quorum safety constraint

Under a Byzantine fault bound f, a quorum threshold q must satisfy 2q−n≥f+1 to ensure any two quorums intersect in at least one correct replica, assuming each correct replica durably votes at most once per stream sequence. Availability with f unavailable replicas requires q≤n−f. Both are feasible exactly when n≥3f+1. Therefore 2-of-3 is NOT safe against one Byzantine replica; 3-of-4 is the smallest safe-and-available profile for f=1 under the stated assumptions. HRA-016 tests pass E-070. This is a candidate trust-model constraint, not owner selection or normative policy. F-018 remains OPEN.

### EAX-SRC-001 — NCGS source-copy provenance drift (INFORMATIONAL / RELATED)

The Documents PR #4 source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d exactly matches EAX source copy docs/ncgs/source/revisions/Rev0.3.2-candidate-02/NCGS_Contract_Governance_Standard_Rev0.3.2.md (same blob SHA). The separate EAX copy under docs/ncgs/source/revisions/Rev0.3.2/ has blob ada08305479286482475d92a43a09bcbe681f9d6 and differs by exactly one line, line 1004: it says Rev0.3.1 where the Documents source says Rev0.3.2. Treat the latter path as a stale/historical snapshot, not as the normative source. It is retained unchanged; no silent overwrite. The Documents/main branch still lacks the NCGS source; the current normative working source is on Documents PR #4.


### EAX-REG-001 — Master Test Register ID gaps (INFORMATIONAL / GOVERNANCE)

The current register contains IDs 001–080, 092–106 and 127 onward. Ranges 081–091 and 107–126 have no rows and no reservation/retirement/supersession note. The first gap appears in commit 49e2b2df25da97514e880cde0824997c9458cdac, where the only added row is T-092; the second appears in commit 351b65676d360899ce35f766c178e15aa5c996b8, where the new rows start at T-127 after the prior T-106. The historical reason is UNKNOWN. Do not infer missing tests or fabricate register rows. Master Test Register remains DRAFT / NOT FROZEN until provenance is recovered.


### HRA-017 — exact NCGS spec_hash computed

The §24.4 canonicalizer passed seven tests on exact source mirror. Documents PR #4 source and EAX candidate-02 have identical Git blob SHA 2eab2b84e087d60aba96e736aa000d7ae119d95d. Computed spec_hash: 75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a. Raw and canonical SHA-256 match. This does not fill the missing metadata sidecar or prove approval/lifecycle state. No Documents change.


### EAX-REG-002 — duplicate audit-register synchronization (INFORMATIONAL / PROCESS)

Repeated document synchronization created duplicate copies of T-241..T-260 and duplicate HRA-016/source-provenance and ledger/evidence rows. Current registries are being normalized to unique canonical entries; the duplicate-bearing commit 5d7655c8fc48ff247b28f2031afd4796703e27c remains in Git history. No test result or original failed evidence is discarded. This is an auditor process defect, not an NCGS normative finding.


EAX-REG-002 correction status: CORRECTED / READ-BACK VERIFIED at commit 037fae2b8150013213b195bbe0aa613c343b9c30. Current MTR has 236 rows / 236 unique IDs; duplicate rows and repeated HRA-016/source-provenance sections are absent. Historical duplicate-bearing commit remains in Git history. Unexplained ID gaps remain UNKNOWN.


## EAX-REG-003 — stale MTR execution-state labels (AUDITOR PROCESS / MEDIUM)

The Master Test Register retained NOT EXECUTED / CI PENDING labels for multiple candidate suites after later exact-head CI had executed them. This made the current register materially inconsistent with the evidence register and reports. The mismatch affected existing rows from the bootstrap, relation, approval, adoption inventory, graph governance, JCS/event chain, append-only store, SQLite witness, quorum and spec-hash research tranches.

Correction: HRA-018 reconciles 211 existing test rows to exact evidence IDs and explicitly marks broad end-to-end criteria PARTIAL or NOT EXECUTED where component tests do not satisfy the full acceptance scope. No test ID was invented, no failed evidence was deleted, and the historical stale labels remain recoverable in Git history.

Status: CORRECTED / VERIFIED BY E-076. This is an auditor process finding, not an NCGS normative finding. E-075 is baseline CI for the pre-reconciliation HEAD only.


## NCGS-F-019 — Evidence authorship does not guarantee human attestation for all AI/MIXED evidence (HIGH / REQUIRED)

**Normative location:** Rev0.3.2 §24.8; AC-021.

**Source location:** `contracts/NCGS/schemas/evidence-bundle.schema.json`, Documents source blob `f80c16400481b1e2ce878da0a720cb0d506785e9`.

**Defect:** The schema requires `ai_provenance` only when `actor_type=AI` and requires `human_review_attestation_ref` only when `actor_type=AI AND result=PASS`. It has no `author_type` field. §24.8 requires a separate human attestation for AI-authored or materially AI-assisted evidence regardless of whether its result is PASS, FAIL, INCONCLUSIVE or another result.

**Counterexamples:** CE-019-A: AI actor + FAIL + valid AI provenance + no attestation is accepted. CE-019-B: materially AI-assisted evidence represented as HUMAN with no author_type/provenance/attestation is accepted. Both were reproduced against the exact source schema in HRA-019 / T-268 / T-269.

**Root cause:** actor/executor identity is used as a proxy for authorship class; the attestation condition is incorrectly narrowed to PASS results.

**Correction:** EAX-only candidate introduces required `author_type` HUMAN/AI/MIXED; AI/MIXED require AI provenance and human attestation irrespective of result; AI actor must correspond to AI/MIXED authorship. Candidate schema, independent procedural oracle and 16 tests pass in E-077 and E-078.

**Limits:** Candidate is not normative. Signature authenticity, trusted reviewer authority, attestation-to-artifact byte binding and durable storage are not verified. Documents source and PR #4 were not changed.

**Status:** SOURCE FALSE ACCEPTANCE VERIFIED / EAX CANDIDATE TESTED / OWNER REVIEW REQUIRED / AC-021 NOT SATISFIED.


## NCGS-F-020 — Revocation schema cannot express full affected impact scope (HIGH / REQUIRED)

**Normative location:** Rev0.3.2 §24.7; AC-019.

**Source location:** `contracts/NCGS/schemas/revocation-record.schema.json`, Documents source blob `c84e14f12e9d9283a14d398918b5b585ab909fd5`.

**Defect:** §24.7 requires a revocation record to identify affected contracts, requirements, decisions and baselines. The current closed source schema defines only `affected_contract_ids`; it cannot represent the other three impact categories. A source-schema-valid revocation record with only affected_contract_ids and no requirement/decision/baseline scope was accepted (CE-020-A).

**Correction:** EAX-only candidate adds required typed arrays `affected_requirement_ids`, `affected_decision_ids`, `affected_baseline_ids`, and strengthens all four impact arrays to reject whitespace-only identifiers. Empty arrays remain allowed where a category has no affected records. A separate semantic oracle and 15 tests pass in E-080, E-081 and E-082. Initial whitespace-vector failure is preserved in E-079 and corrected without weakening the test.

**Limits:** Candidate is not normative. Issuer authority/authenticity, cryptographic signatures, impact discovery, downstream verification recomputation and durable storage are not verified. Documents source was not modified.

**Status:** SOURCE FALSE ACCEPTANCE VERIFIED / EAX CANDIDATE TESTED / OWNER REVIEW REQUIRED / AC-019 NOT SATISFIED.


## NCGS-F-021 — Delegation validity interval has no non-empty ordering rule (MEDIUM / REQUIRED)

**Normative location:** Rev0.3.2 §24.8; AC-020.

**Source location:** `contracts/NCGS/schemas/delegation-record.schema.json`, Documents source blob `c7faa19c0cf25c47be5b292b599580c0519e8793`.

**Defect:** The schema validates `valid_from` and `expires_at` individually as date-time values but does not require `valid_from < expires_at`. A full source-schema-valid delegation with a reversed interval, and one with equal endpoints, were accepted (CE-021-A). No separate semantic interval validator was found in the EAX research artifacts.

**Correction:** EAX-only semantic oracle requires timezone-aware timestamps and rejects missing, malformed, equal or reversed intervals; it evaluates a supplied instant against the interval. Eleven tests pass in E-083 and E-084. The proposed `[valid_from, expires_at)` boundary convention remains a hypothesis because endpoint inclusivity is not explicit in §24.8.

**Limits:** Signature/key verification, authority, approval, scope, capabilities, revocation and production authorization integration remain unverified. Documents source was not modified.

**Status:** SOURCE FALSE ACCEPTANCE VERIFIED / EAX SEMANTIC ORACLE TESTED / TIME BOUNDARY UNDERSPECIFIED / AC-020 NOT SATISFIED.


## NCGS-F-022 — Evidence bundle cannot link a correction to its replaced record (MEDIUM / REQUIRED)

**Normative location:** Rev0.3.2 §24.5.

**Source location:** `contracts/NCGS/schemas/evidence-bundle.schema.json`, Documents source blob `f80c16400481b1e2ce878da0a720cb0d506785e9`.

**Defect:** §24.5 requires corrections to create a new evidence ID and link to the replaced record. The closed evidence-bundle schema contains no record-kind or replacement-reference property, so a correction cannot be represented with a typed link in the evidence item.

**Correction:** EAX-only candidate extends the HRA-019 evidence candidate with `record_kind=ORIGINAL|CORRECTION` and conditional `replaces_evidence_id`. An independent graph oracle checks target existence, self-reference, duplicate IDs and cycles. Twelve tests pass in E-086, E-087, E-089 and E-090.

**Limits:** Candidate is not normative. Artifact-byte immutability, signature authenticity, distributed uniqueness, atomic writes and durable storage are not verified. Documents source unchanged.

**Status:** SOURCE SCHEMA GAP VERIFIED / EAX CANDIDATE TESTED / OWNER REVIEW REQUIRED.


## NCGS-F-023 — No independent executable model for evidence-revocation recomputation and gate blocking (MEDIUM / REQUIRED)

**Normative location:** Rev0.3.2 §24.5; related to AC-019.

**Gap:** §24.5 requires revocation to preserve historical evidence, derive REVOKED status, recompute requirement verification from remaining valid evidence, set UNVERIFIED when no sufficient evidence remains, and block dependent approval/activation/release/acceptance gates. Before HRA-023, no independent executable reference model or tests covered the complete transition.

**Correction:** EAX-only reference oracle computes derived validity from effective_from, preserves original result and artifact references, accepts an injected sufficiency predicate, recomputes VERIFIED/UNVERIFIED, and blocks dependent gates when any required requirement is unverified. Fourteen tests pass in E-088, E-089 and E-090.

**Limits:** Oracle assumes issuer/authenticity verification has already succeeded. It does not implement a production service, persist append-only records, discover the complete impact graph, verify signatures or define the sufficiency policy.

**Status:** REFERENCE MODEL VERIFIED / PRODUCTION REVOCATION SERVICE NOT VERIFIED / AC-019 NOT SATISFIED.


## NCGS-F-024 — Human-attestation reference is not resolved and bound to exact evidence content (MEDIUM / REQUIRED)

**Normative location:** Rev0.3.2 §24.8; AC-021.

**Source:** Documents evidence-bundle schema blob `f80c16400481b1e2ce878da0a720cb0d506785e9`; human-review-attestation schema blob `66db236bb9e7e3e6640ebb0813d4b20d58048bac`.

**Defect boundary:** The source evidence schema represents `human_review_attestation_ref` as a string. The HRA-019 EAX candidate oracle checked only that the string was non-empty; it did not resolve the referenced attestation object or compare the exact contract/revision/spec identity, artifact hashes and reviewed diff required by §24.8. The schemas by themselves cannot perform this cross-record comparison.

**False-pass risk:** A non-empty but missing, stale, wrong-revision, wrong-artifact or wrong-diff attestation reference could pass the HRA-019 candidate semantic check. This demonstrates a candidate-verifier limitation. It does not establish that a deployed production gate accepted such a record; production validator integration was not available for inspection/execution.

**Correction:** Added a separate procedural cross-record verifier and 16 tests. It checks reference ID, contract identity, exact artifact hash set, externally supplied expected diff hash, human reviewer type, ATTESTED decision, identity/scope/checklist and signature metadata. E-091 exact-head CI passed.

**Limitations:** Ed25519 signature cryptography, trusted-key registry, reviewer authority, authenticated identity resolution, trusted derivation of the expected diff hash, durable storage and production integration remain NOT VERIFIED.

**Status:** EAX RESEARCH VERIFIER IMPLEMENTED / EXACT-HEAD CI VERIFIED / NOT PRODUCTION / AC-021 NOT SATISFIED.


## Whole-contract cross-schema delta — 2026-12-14

A separate research report records the full 2026-12-14 cross-contract scan and corrections: `docs/ncgs/reports/NCGS_WHOLE_CONTRACT_RESEARCH_DELTA_2026-12-14.md`. The scan identified 52 required string properties across the seven source schemas without `minLength`, `pattern` or `format`; additional findings cover lifecycle-oracle expected-identity self-comparison, missing typed evidence bindings for lifecycle guards, missing general review-record model, revision/change-classification provenance, legacy revision migration, per-revision event-chain paths, baseline manifest constraints, relation semantics, actor/writer authority and verification-state vocabulary. This report does not assign new official F-IDs or claim production impact. Corrections to prior F-025/F-026 statements and the 11-open/2-closed nested-object count are explicitly recorded. Normative source remains unchanged; owner decisions remain open.


## Baseline-manifest evidence correction

A fresh read of the exact EAX source mirror showed that the first whole-contract delta overstated two baseline-schema defects. The current schema DOES pattern-check `manifest_sha256` as 64 lowercase hexadecimal characters and DOES constrain `graph_status` to the enum `VALID|BLOCKED|INCOMPLETE` (although it omits an explicit `type`). Those two alleged defects are withdrawn. The remaining counterexamples are tested in NCGS-T-296: duplicate unresolved-conflict entries, duplicate contract/revision pairs, non-SemVer baseline revision and malformed transition_head. The nested contract item remains open to additional properties. This correction supersedes the earlier inaccurate wording; no source schema was changed.


## CHG-044 exact-head test outcome and audit corrections — 2026-12-14

The 52-field scan and concrete schema counterexamples are now reproduced in EAX CI. T-294..T-300 PASS only as defect-characterization tests: the seven source schemas accept the documented empty-string/duplicate/format counterexamples. They do not indicate conformance. The EAX lifecycle oracle self-comparison defect is corrected: missing external contract ID, revision or spec hash now fails closed, and mismatches are rejected for ordinary transitions, INITIALIZE and TRANSITION_REJECTED. T-301/T-302 pass as EAX research-oracle regressions, not production verification.

Exact final SHA `6bb6a3e30485caf2cfc797bef0ba102fe70b291c`: push run 49324597877 (567 tests), NCGS PR run 49324616610 (595 tests), GigaChat PR run 49324616561 (595 tests); all SUCCESS, with GigaChat analyze skipped. Initial failed run 49323932048/49323952373/49323952341 is retained as E-094; root cause was a Python indentation error in the added test file, fixed at `f5ba2c6...` before the final semantic oracle correction.

The baseline-manifest review also withdraws two inaccurate claims from the first whole-contract delta: `manifest_sha256` already has a 64-lowercase-hex pattern, and `graph_status` already has an enum restricting it to VALID/BLOCKED/INCOMPLETE. Remaining baseline gaps are separately characterized in T-296. No normative Documents artifact changed and no NCGS acceptance criterion is closed.


## CHG-046 cross-section characterization — E-096

Exact source-text/schema comparisons and six EAX tests reproduced these gaps/ambiguities:

1. The source transition-event schema accepts reject, withdraw, reopen_for_revision and reinstate events without `owner_decision_ref`, although the contract assigns owner-decision guards to these transitions.
2. The event schema lacks typed references for baseline manifest, withdrawal impact, successor/migration, deprecation notice and review assignment/scope/finding evidence.
3. The contract requires a general review record distinguishing findings, recommendations, owner decisions and verified corrections, but the seven source schemas contain no dedicated general review-record schema. The human-review-attestation schema is a different mechanism.
4. The contract says a new revision identifies predecessor and change classification, but neither contract-record nor baseline contract-item schema encodes those fields.
5. §8.2's verification list omits `UNVERIFIED` and `BLOCKED`, while the metadata schema's `verification_state` enum permits both.
6. The event schema permits `actor_type=AI|AUTOMATION`, while §24.8 prohibits AI from creating/modifying/signing transition records. This is recorded as actor-vs-writer/signer UNDERSPECIFICATION; actor_type may denote the initiating actor and the test does not assume otherwise.

EAX HEAD `f6a0a664cb9ef6148125b8b47e21f8f62270377d`: push 576 tests SUCCESS; PR 604 SUCCESS; GigaChat 604 SUCCESS (analyze skipped). E-096 contains exact run/job/merge provenance. These are source-schema/contract cross-reference findings, not production-service claims. No official new F-ID or AC PASS is assigned.


## CHG-046 synchronized-head confirmation — E-097

The complete EAX regression suite was rerun after register synchronization on exact HEAD `a4099176edd15bd2811b1bd9eb9e725a5777261d`: push run 49326629400/job 151784143494, 576 tests SUCCESS; PR run 49326637934/job 151784169787, 604 tests SUCCESS; GigaChat run 49326637907/job 151784169632, 604 tests SUCCESS (analyze skipped). PR merge checkout `aa69dcde9a0b0b2e36cf44d9cdd00302b37b22ea`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. This confirms the synchronized registers and cross-section tests coexist on the same verified head. It does not change the characterization-only nature of T-304..T-309 or close any NCGS AC.


## Final synchronized-head confirmation — E-098

Exact EAX HEAD `1f6c3924ec946476539389e69fcecc7b04f79a80` passed push 576 tests, PR 604 tests and GigaChat 604 tests. Runs/jobs: 49327121837/151785896539, 49327138476/151785954366, 49327138410/151785954850. PR merge checkout `8bed39ce6b173d1edfbce9486b01a1d2c189d62f`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat analyze skipped. E-098 confirms the synchronized registers and whole-contract report on the same tested head. No source schema changed; T-304..T-309 remain characterization findings; no AC closure.


## Final synchronized-head confirmation — E-099

Exact EAX HEAD `bd10c4536b81ea18a2363da043e740f04c74d951` passed push 576 tests, PR 604 tests and GigaChat 604 tests. Runs/jobs: 49327501269/151787254582, 49327518051/151787318613, 49327518042/151787318527. PR merge checkout `6b65f00ff5bad662d0dba25c32e09bc640e75d62`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat analyze skipped. E-099 confirms the complete current suite, including T-303 and T-304..T-309, on the final synchronized head. No normative Documents mutation or NCGS AC closure.


## Final research-head confirmation — E-100

Exact EAX HEAD `f67432892897ef61d76a2454080d338bc3cc6275` passed push 576 tests, PR 604 tests and GigaChat 604 tests. Runs/jobs: 49328028330/151789137607, 49328046450/151789202627, 49328046424/151789201601. PR merge checkout `2227c27e05bc843fc78fb4f50087c16ec1f536ab`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat analyze skipped. E-100 verifies the final research commit and complete current suite; no normative Documents mutation or AC closure.


## Exact final-branch confirmation — E-101

Exact EAX HEAD `3a35a6fd5d8ac8af532bc8b35e5529e951b46f96` passed push 576 tests, PR 604 tests and GigaChat 604 tests. Runs/jobs: 49328388420/151790437216, 49328409058/151790511420, 49328408644/151790510133. PR merge checkout `0e52fa2d6415b51cce25897cd7c8b9e2cfec0bbc`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat analyze skipped. E-101 confirms the complete current suite on the exact branch head containing the synchronized research package. No normative Documents mutation or NCGS AC closure.


## Final exact synchronized-head confirmation — E-102

Exact EAX HEAD `dbf660753608fdfbbef05136150932c2515370c4` passed push 576 tests, PR 604 tests and GigaChat 604 tests. Runs/jobs: 49328872319/151792199015, 49328893236/151792273696, 49328893232/151792274215. PR merge checkout `dd26d2bc6c3765128559e9e0fcc8d4e8ca6468bc`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat analyze skipped. E-102 confirms the full current test suite on the exact head containing all synchronized research artifacts. No normative Documents mutation or NCGS AC closure.


## Final exact branch-head confirmation — E-103

Exact EAX HEAD `ab910d438c12f0cf5138401bb52b0098cbd7d7d1` passed push 576 tests, PR 604 tests and GigaChat 604 tests. Runs/jobs: 49329278940/151793624259, 49329300199/151793699536, 49329300109/151793700545. PR merge checkout `919db4a48b43dd27051f44d460b45645efc9cca7`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat analyze skipped. E-103 confirms the final branch head and complete current suite. No normative Documents mutation or NCGS AC closure.


## NCGS-F-025 — Owner-decision research oracles accepted duplicate JSON properties (MEDIUM / EAX RESEARCH VERIFIER DEFECT)

**Normative context:** Rev0.3.2 §24.4 explicitly requires duplicate-key rejection for RFC 8785 JCS metadata/event hash inputs. The owner-decision artifact verifier also interprets immutable JSON bytes and compares the parsed object with a separately supplied decision object before binding the exact-byte digest.

**Defect:** Both `.github/scripts/ncgs_owner_decision_oracle.py` and `.github/scripts/ncgs_approval_binding_oracle.py` used ordinary `json.loads` without duplicate-property detection. Python's default last-value-wins behavior allowed an input containing the same top-level property twice to decode to the same object as the supplied decision. If the event digest was computed over those exact bytes, the prior verifier could accept the ambiguous byte representation.

**Correction:** Both EAX oracles now parse with an `object_pairs_hook` that raises on a repeated key. Invalid/ambiguous decision bytes produce `DECISION_BYTES_INVALID_JSON`. Added NCGS-T-310 and T-311; each regression fixture deliberately keeps the later value equal to the expected object and binds the exact ambiguous bytes by digest, isolating the duplicate-key failure.

**Verification:** E-104. Exact code HEAD `456a0727a1a89e118f95bdfd862d26d7c534d85e`: push run 49357914211/job 151896712063 — 578 tests SUCCESS; PR run 49357928236/job 151896752707 — 606 tests SUCCESS; GigaChat run 49357928218/job 151896750143 — 606 tests SUCCESS, analyze skipped. Both new tests are visible as `ok` in all three job logs.

**Limits:** EAX research-oracle defect only. No claim is made that the normative decision schema violates a directly stated duplicate-key rule, that a production service accepted such an artifact, or that signature cryptography, owner authority, trusted identity, durable storage or end-to-end AC-016 are verified. No Documents artifact changed. NCGS ACs remain open.

**Status:** CORRECTED IN EAX RESEARCH / EXACT-SHA CI VERIFIED / NOT PRODUCTION / NO AC CLOSED.


**Final synchronized-head confirmation — E-105:** After all research registers and the whole-contract report were synchronized, exact EAX HEAD `7a3d4f9ebac8fa6de1c98a5bb268c6d4d79bbf4e` passed push 578, PR 606 and GigaChat 606 tests, all SUCCESS. Runs/jobs: 49358514915/151898837237, 49358527082/151898885224, 49358527093/151898885715. PR merge checkout `eade6624d14121a3edd21ed7f29166337bf51cfa`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. Both T-310/T-311 passed in all logs; GigaChat analyze skipped. This is final synchronized-head evidence, not production verification or AC closure.

## NCGS-F-026 — §24.6 baseline provenance is not representable in the source baseline schema (HIGH / SOURCE SCHEMA GAP)

The normative text requires immutable baseline identity (repository, branch/tag/commit), source artifact identities, approved exceptions/conflicts and associated test/evidence baseline (§14.3). The current source baseline-manifest schema has no corresponding provenance object. The EAX immutable-baseline candidate now pins each source/evidence entry independently by repository URL, full commit SHA and path; source bytes are checked using Git blob SHA-1 and evidence bytes using SHA-256. Seven resolver unit tests pass (T-320/E-117). However, the resolver is callback-driven: a production GitHub API adapter and resolution of the complete real artifact set have not been executed. The source schema gap remains unchanged. PARTIALLY MITIGATED IN EAX CANDIDATE; F-026 remains OPEN.

## NCGS-F-027 — initial bootstrap candidate did not bind the exact Rev0.2.0 approval to the registry row (HIGH / EAX CANDIDATE DEFECT)

The initial bootstrap candidate accepted a Rev0.3.2 fixture and did not require a matching NAGAPLAS-CGF-001 Rev0.2.0 APPROVED row with the same spec_hash. Source §24.10 limits the one-time exception to Rev0.2.0. The EAX candidate now fixes contract ID/revision, requires exactly one matching APPROVED row, compares spec_hash and requires a non-null SHA-256 transition head. T-312 / E-106. CORRECTED IN EAX CANDIDATE / EXACT-HEAD CI VERIFIED. Actual approval/event artifact resolution and transition_head semantics remain open.

## NCGS-F-028 — reviewer authority accepted whitespace-only identity/key/scope values (MEDIUM / EAX CANDIDATE DEFECT)

The first reviewer-authority candidate allowed whitespace-only identity_ref, key_id and scope values because minLength alone does not reject whitespace. The EAX oracle and schema now reject these values and test membership, scope, validity, revocation and independence. T-314 / E-108. The T-322 candidate now also verifies Ed25519 human-review-attestation signatures against a digest-pinned reviewer key registry, with domain-separated JCS payload bytes and 18 passing regression tests (E-121). T-322 remains PARTIAL: registry digest origin/custody, real reviewer registry, key enrollment/rotation/revocation history, delegation signatures and owner-approval signatures are NOT VERIFIED. NCGS-F-028 remains OPEN / PARTIALLY CORRECTED IN EAX CANDIDATE; no independent closure.

## NCGS-F-029 — revision lineage oracle could raise on malformed input (MEDIUM / EAX CANDIDATE DEFECT)

List/dict predecessor or change-classification values could reach hash/set membership and raise uncaught TypeError; extremely large SemVer numeric components could raise ValueError. The EAX oracle now validates types before membership, skips malformed predecessor nodes with explicit errors and catches numeric conversion limits. T-315 / E-109. CORRECTED IN EAX CANDIDATE. HRA-037 / T-326 / E-131 adds an exact before/after source and section hash oracle, complete changed-section coverage, UNKNOWN-impact fail-closed behavior, reviewed impact-to-MAJOR/MINOR/PATCH consistency, version increment checks and required migration/consumer/test/Owner-decision references; 24 tests pass, including the exact pinned current Rev0.3.2 source snapshot parser check. No predecessor NCGS revision exists in Documents main, so no real historical diff or migration was tested. Semantic impact and evidence refs remain reviewer-declared/unverified. F-029 OPEN / PARTIALLY CORRECTED IN EAX CANDIDATE; T-326 PARTIAL; T-315 remains PARTIAL.

## NCGS-F-030 — event-store address has no normative canonical resolution/persistence contract (HIGH / UNDERSPECIFIED)

The source event reference fields remain plain strings and do not define a canonical address format, repository/store identity, stream partition, sequence addressing or exact byte resolution. EAX candidates now include a structured address tuple, exact raw-byte digest, SQLite append-only event store, separate SQLite witness prototype and a SQLite witnessed-store integration with replay after a witness commit/local projection failure. T-316/T-317/T-320/T-324 / E-110/E-111/E-124/E-130. The new integration is research-only: both SQLite databases share host/admin control, while the external checkpoint and event-authority verifier are injected. Canonical URI/path, independently administered witness, authenticated receipt, trusted anti-rollback root, cross-host consensus and production lifecycle integration remain unresolved. OPEN / UNDERSPECIFIED.

## NCGS-F-031 — transition_head representation differs between EAX candidate oracles (HIGH / CANDIDATE INCONSISTENCY)

The baseline generator requires transition_head to be a SHA-256 string; the approval-binding oracle compares transition_head to event_id. Source §24.6 says event-chain heads but does not specify whether the field is event ID, event hash or another reference; source schema permits string/null without a format. T-318 / E-111 reproduces both candidate behaviors. OPEN / OWNER DECISION REQUIRED. No unilateral representation selected.

## NCGS-F-032 — conditional lifecycle guards were not evaluated by the initial typed-reference resolver (HIGH / EAX CANDIDATE DEFECT, PARTIALLY CORRECTED)

The policy defined conditional HUMAN_ATTESTATION for AI/MIXED approvals and WITHDRAWAL_IMPACT for selected withdrawal source states, but the initial resolver considered only unconditional required_kinds_by_event. EAX now evaluates explicit conditional_guards, requires explicit context, rejects missing/invalid context and never infers author_type from actor_type. T-319 / E-107. Conditional evaluation is corrected in the EAX candidate. T-321 now derives author_type/from_state from exact metadata/event bytes, verifies JCS hashes against independent pins, and binds event ID/state to the metadata projection. Thirteen candidate tests pass in exact-head CI (E-119). T-321 remains PARTIAL because trusted-pin acquisition is not integrated and real metadata/event records are absent. NCGS-F-032 remains OPEN / PARTIALLY CORRECTED IN EAX CANDIDATE; no independent closure.

## NCGS-F-033 — general review-record lifecycle has no source schema (MEDIUM / SOURCE MODEL GAP)

The contract describes review assignment, scope, findings, recommendations, owner decisions, correction and closure, but the source schema set has no general review-record schema. Reviewer-authority registry entries do not replace the review record. T-317/T-323 / E-111. OPEN; a full review-record model and cross-record lifecycle tests remain NOT EXECUTED.

## NCGS-F-034 — initiator, decision-maker, record author, writer and signer are not fully separated (HIGH / UNDERSPECIFIED)

Existing actor/decision/reviewer fields do not establish an unambiguous mapping among operation initiator, authorized decision-maker, record author, persistence writer and cryptographic signer. No inference from actor_type or author_type is permitted. T-317/T-325 / E-111. OPEN / UNDERSPECIFIED; owner-approved identity/authority model and cross-record tests are required.

Historical ID clarification: earlier §4 statements that no F-025/F-026 IDs were assigned describe only the initial scan snapshot. F-025 was formally assigned later in §17. The provisional F-026 wording in the initial draft was non-official; the official F-026 above is the §24.6 baseline-provenance source-schema gap. No prior evidence or historical report is deleted.


## NCGS-F-032 / T-321 provenance correction update — E-119

The public typed-guard verifier no longer accepts caller-provided guard_context. It derives author_type from exact metadata bytes and from_state from exact event bytes; recomputes meta_hash/event_hash using RFC 8785 JCS; compares both to separately supplied trusted pins; checks shared contract identity; and binds the event ID and to_state to the metadata projection. The candidate event schema adds typed guard references without changing the Documents source schema. Thirteen regression tests pass on EAX HEAD d389ad1215478980465ed27fe0a757f17d9fb09b (push 716, PR 744, GigaChat validate 744). Trust-pin origin and live artifact resolution remain unverified; T-320/T-321 PARTIAL. See HRA-027 and E-119. Issue #126 remains OPEN; no independent verification or NCGS AC closure.


## GitHub audit-issue reconciliation — 2026-12-14

The prior register contained 34 stable NCGS Finding IDs but no corresponding NCGS GitHub Issues. The 34 findings have now been imported without changing their IDs or erasing their original descriptions/evidence. Each canonical Issue is OPEN and has a persistent engineering ACKNOWLEDGED comment. A single duplicate intake record for F-011 (#137) was explicitly marked DUPLICATE and closed as duplicate; canonical F-011 Issue is #138. The duplicate record and comment are retained.

| Finding ID | Severity | Canonical GitHub Issue | Engineering response | Register disposition |
|---|---|---:|---|---|
| NCGS-F-001 | HIGH | [#127](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/127) | ACKNOWLEDGED | CORRECTED IN PROPOSAL / OWNER APPROVAL PENDING |
| NCGS-F-002 | HIGH | [#128](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/128) | ACKNOWLEDGED | CORRECTED IN PROPOSAL / OWNER APPROVAL PENDING |
| NCGS-F-003 | MEDIUM | [#129](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/129) | ACKNOWLEDGED | CORRECTED IN PROPOSAL / OWNER APPROVAL PENDING |
| NCGS-F-004 | MEDIUM | [#130](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/130) | ACKNOWLEDGED | UNDERSPECIFIED |
| NCGS-F-005 | MEDIUM | [#131](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/131) | ACKNOWLEDGED | INVESTIGATING |
| NCGS-F-006 | HIGH | [#132](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/132) | ACKNOWLEDGED | CORRECTED IN PROPOSAL / OWNER APPROVAL PENDING |
| NCGS-F-007 | MEDIUM | [#133](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/133) | ACKNOWLEDGED | INVESTIGATING / OWNER POLICY DECISION REQUIRED |
| NCGS-F-008 | MEDIUM | [#134](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/134) | ACKNOWLEDGED | CORRECTED IN PROPOSAL / OWNER APPROVAL PENDING |
| NCGS-F-009 | MEDIUM | [#135](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/135) | ACKNOWLEDGED | CORRECTED IN PROPOSAL / OWNER APPROVAL PENDING |
| NCGS-F-010 | HIGH | [#136](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/136) | ACKNOWLEDGED | INTEGRATED CANDIDATE TESTS PASS / OWNER POLICY OPEN |
| NCGS-F-011 | HIGH | [#138](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/138) | ACKNOWLEDGED | APPROVAL SIGNATURE CANDIDATE / EXACT-HEAD CI VERIFIED / OWNER TRUST ROOT & AUTHORITY POLICY OPEN |
| NCGS-F-012 | MEDIUM | [#139](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/139) | ACKNOWLEDGED | VERIFIED ABSENCE / ADOPTION GAP |
| NCGS-F-013 | HIGH | [#140](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/140) | ACKNOWLEDGED | UNDERSPECIFIED / OWNER DECISION REQUIRED |
| NCGS-F-014 | HIGH | [#141](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/141) | ACKNOWLEDGED | SOURCE GAP CONFIRMED / CANDIDATE TESTS PASS |
| NCGS-F-015 | UNCLASSIFIED | [#142](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/142) | ACKNOWLEDGED | RESEARCH ORACLE PASS / POLICY UNDERSPECIFIED |
| NCGS-F-016 | UNCLASSIFIED | [#143](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/143) | ACKNOWLEDGED | CANDIDATE VERIFIED / NOT PRODUCTION-VERIFIED |
| NCGS-F-017 | HIGH | [#144](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/144) | ACKNOWLEDGED | CANDIDATE VERIFIED / NOT PRODUCTION-VERIFIED |
| NCGS-F-018 | HIGH | [#145](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/145) | ACKNOWLEDGED | OPEN / NOT IMPLEMENTED |
| NCGS-F-019 | HIGH | [#146](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/146) | ACKNOWLEDGED | SOURCE SCHEMA GAP / REQUIRED |
| NCGS-F-020 | HIGH | [#147](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/147) | ACKNOWLEDGED | SOURCE SCHEMA GAP / REQUIRED |
| NCGS-F-021 | MEDIUM | [#148](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/148) | ACKNOWLEDGED | SOURCE SCHEMA GAP / REQUIRED |
| NCGS-F-022 | MEDIUM | [#149](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/149) | ACKNOWLEDGED | SOURCE SCHEMA GAP / REQUIRED |
| NCGS-F-023 | MEDIUM | [#150](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/150) | ACKNOWLEDGED | EAX RESEARCH ORACLE / NOT PRODUCTION |
| NCGS-F-024 | MEDIUM | [#151](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/151) | ACKNOWLEDGED | EAX RESEARCH VERIFIER / NOT PRODUCTION |
| NCGS-F-025 | MEDIUM | [#152](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/152) | ACKNOWLEDGED | CORRECTED IN EAX RESEARCH / NOT PRODUCTION |
| NCGS-F-026 | HIGH | [#153](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/153) | ACKNOWLEDGED | PARTIALLY MITIGATED / OPEN |
| NCGS-F-027 | HIGH | [#154](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/154) | ACKNOWLEDGED | CORRECTED IN EAX CANDIDATE / REAL ARTIFACTS OPEN |
| NCGS-F-028 | MEDIUM | [#155](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/155) | ACKNOWLEDGED | T-322/T-323 SIGNATURE VERIFICATION + REVIEW-RECORD BINDING CANDIDATE / TRUST ROOT OPEN |
| NCGS-F-029 | MEDIUM | [#156](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/156) | ACKNOWLEDGED | CORRECTED IN EAX CANDIDATE / SEMANTIC CLASSIFICATION OPEN |
| NCGS-F-030 | HIGH | [#157](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/157) | ACKNOWLEDGED | OPEN / UNDERSPECIFIED |
| NCGS-F-031 | HIGH | [#158](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/158) | ACKNOWLEDGED | OPEN / OWNER DECISION REQUIRED |
| NCGS-F-032 | HIGH | [#126](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/126) | ACKNOWLEDGED | PARTIALLY CORRECTED IN EAX CANDIDATE / OPEN |
| NCGS-F-033 | MEDIUM | [#159](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/159) | ACKNOWLEDGED | EAX REVIEW-RECORD + SIGNED-ATTESTATION BINDING CANDIDATE / CANONICAL SOURCE GAP OPEN |
| NCGS-F-034 | HIGH | [#160](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/160) | ACKNOWLEDGED | OPEN / UNDERSPECIFIED |

Intake totals: 34 canonical findings / 34 canonical open Issues / 34 engineering acknowledgements / 0 disputes / 0 clarification responses / 0 independently closed findings. Severity: 17 HIGH, 15 MEDIUM, 2 UNCLASSIFIED; 0 BLOCKER and 0 CRITICAL. The repository has no `ncgs`, `audit-finding`, `engineering-action-required`, or `status:*` labels; only generic labels are available. No misleading generic label was applied to the finding Issues. The duplicate issue #137 is closed with the existing `duplicate` label and points to canonical F-011 Issue #138.


## NCGS-F-028 / T-322 signature verification update — E-121

The EAX candidate now cryptographically verifies human-review-attestation Ed25519 signatures using a candidate canonical payload (domain-separated RFC 8785 JCS with only signature.value omitted), a digest-pinned candidate reviewer-key registry, reviewer identity/scope/validity/revocation checks and independent-review enforcement. Eighteen tests, including RFC 8032 known-answer, tampering, replay, revocation, expiry, identity, scope, duplicate-key and runtime-failure cases, pass on EAX HEAD a5469c2877e2b5e0ef81801981e129b012f54701 (push 734; PR 762; GigaChat validate 762). T-322 remains PARTIAL because the registry digest trust anchor and key custody are external/unimplemented; owner-approval and delegation signatures are not covered. No normative source or AC closure.


## NCGS-F-033 / T-323 update — HRA-030 / E-123

An EAX-only general review-record schema and lifecycle oracle have been added. Thirty-four new tests pass on exact HEAD `5e3e5edc298216b463cb10f48c1a19bbd85f806f` (push 768 total; PR and GigaChat validation 796 total). The candidate separates findings, recommendations, owner-decision references, corrections, verification and closure, binds the record to contract/revision/spec_hash, and applies §24.8 AI/MIXED provenance requirements. External reviewer/owner-decision artifact resolution, trusted signatures, append-only persistence and independent verification remain NOT EXECUTED. F-033 remains OPEN; no source schema or AC closure.

## NCGS-F-030 / F-017 / F-018 / T-324 update — HRA-031 / E-124

The prior T-324 `NOT IMPLEMENTED / NOT EXECUTED` label was stale. Existing EAX candidates include the T-316 event-address oracle, HRA-012 append-only model, HRA-013 SQLite event store, HRA-014 witness protocol model, HRA-015 SQLite witness/process-fault prototype and HRA-016 quorum model. The five store/witness test classes total 94 methods and all pass in the current exact-head CI (push 768; PR/GigaChat validate 796). T-324 is therefore PARTIAL, not complete. Independent witness custody, authenticated receipts/trusted key registry, anti-rollback checkpoint custody, cross-host consensus, production integration and AC-016 end-to-end remain unverified. F-030, F-017 and F-018 remain OPEN.


## NCGS-F-034 / T-325 update — HRA-032 / E-126

An EAX-only actor-separation context schema, cross-record oracle and 32 regression tests now exist. The candidate explicitly records request initiator, action performer, authenticated identity, authorized identity, responsible authority, reviewer, approver, decision-maker, record author, event creator, persistence writer and cryptographic signer. It binds external references to the operation and exact contract ID/revision/spec_hash, and refuses to infer roles from actor_type or author_type. The source event actor mapping, authority capabilities and distinct-role constraints are explicit policy inputs rather than invented defaults.

Final exact HEAD `7655937e85906ce8879fa47b86c5f0778fcee52c`: push 800 tests, NCGS PR 828 tests and GigaChat validation 828 tests all SUCCESS (E-126). Initial six-test failure was preserved and corrected. The resolver/signature interfaces are injected; no live trusted identity/authority registry, trusted authority root, production signature/key custody, durable write receipt or event-store adapter has been verified. Owner-controlled role/capability/event-actor policies remain unresolved. T-325 PARTIAL; F-034 OPEN; no normative Documents change or NCGS acceptance criterion closure.


## Engineering source-authority gap — HRA-033 / E-127 (no auditor Finding ID assigned)

The current Documents main tree at `32c829fca9c33a6fcc44867ee819f3586f3a6679` contains the owner-designated canonical NCGS Markdown at `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`. Its contents exactly match the EAX Rev0.3.2 candidate-02 source snapshot. The older root EAX source manifest still points to a Rev0.3.0 snapshot; it is retained as historical, not treated as current.

The canonical Markdown's §27 points to `contracts/NCGS/NAGAPLAS-CGF-001.meta.json` and `contracts/NCGS/events/`. Neither exists in Documents main. The complete main tree contains seven entries and no NCGS schema package. The non-merged Documents PR #4 branch contains seven schema files and a candidate transition schema but no metadata sidecar or lifecycle event records; PR #4 remains OPEN / DRAFT / UNMERGED. Approval/lifecycle state is therefore NOT VERIFIED under §0 and §27. This is an engineering source gap, not a new auditor Finding ID.


## NCGS-F-026 / T-320 update — HRA-034 / E-128

Added a read-only GitHub Git-object resolver that traverses a pinned commit tree and verifies exact blob bytes using Git blob SHA-1. Nine adapter unit tests and one live same-repository integration test pass. The live test resolved one source artifact and one HRA-026 evidence report from private EAX at exact commit `cbcfe9a1ea94942fda8f8e05c5c9301403479b14`.

Final exact code HEAD `e9a3df468c57ff42d3d1f3884377d63948d393e7`: push run 49729228858 (810 tests) SUCCESS; NCGS PR run 49729235203 (838 tests) SUCCESS; GigaChat validation 49729235210 (838 tests) SUCCESS, with the live test SKIPPED in GigaChat because no token is provided there. Initial adapter failure runs 49729094502 / 49729100447 / 49729100477 are preserved and corrected.

T-320 remains PARTIAL: EAX GITHUB_TOKEN cannot read private Documents; no cross-repository token was created. The full real source/evidence set, §14.3 provenance object in the source schema, approved-exception/conflict resolution and actual baseline generation remain NOT EXECUTED. F-026 remains HIGH / OPEN; no normative Documents change or NCGS acceptance closure.


## NCGS-F-032 / T-321 update — HRA-035 / E-129

Added one live integration test connecting the read-only GitHub exact-pin resolver to the authenticated guard-context oracle and typed lifecycle guard policy. It resolves three pinned EAX artifacts at immutable commit `cbcfe9a1ea94942fda8f8e05c5c9301403479b14`: historical metadata schema, candidate transition-event guard schema and candidate lifecycle guard policy. It then validates synthetic in-memory metadata/event/evidence records using the fetched schemas and policy.

Final code HEAD `0821e8ea5e471198f588b82a7fab2c1b588c032b`: push 49730639594 (811 tests) SUCCESS; NCGS PR 49730645717 (839 tests) SUCCESS; GigaChat validation 49730645761 (839 tests) SUCCESS with live tests skipped due no token. Initial fixture digest failure at 6c949ec is preserved and corrected.

T-321 remains PARTIAL: no real Documents metadata/event records, no independent trusted-pin root, and no canonical current schema package in Documents main. F-032 remains HIGH / OPEN; no NCGS acceptance criterion closed.


## NCGS-F-030 / F-017 / F-018 / T-324 update — HRA-036 / E-130

The EAX research branch now includes a SQLite witnessed-store integration candidate and 12 exact-head integration tests. The candidate verifies a supplied checkpoint as a witness prefix, validates event schema and an injected authority callback, rejects divergent local projection state, supports exact retry, and replays witness-committed events after a local projection commit failure. Push 49736642461 (823 tests), NCGS PR 49736649409 (851 tests) and GigaChat validation 49736649291 (851 tests, 2 skipped) all succeeded on branch HEAD `789f0bef276dec2a47333930e730241606643bf0`. This is a material EAX candidate improvement, not a normative source correction. Both SQLite stores remain same-host/same-administration; no independent trust root, authenticated witness receipt, cross-host consensus or production integration exists. T-324 PARTIAL; F-030/F-017/F-018 remain OPEN; AC-016 remains NOT EXECUTED end-to-end.


HRA-036 / E-130 register synchronization commit `845222b4be65f1af643ba92bbe1444596cd84c73` passed push 49737118427 (823), NCGS PR 49737126322 (851) and GigaChat validation 49737126265 (851; two skipped). This is documentation synchronization only; F-030/F-017/F-018 remain OPEN.

## NCGS-F-029 / T-326 update — HRA-037 / E-131

The new semantic revision-diff candidate is implemented and exact-head CI verified. It proves source-byte and numbered-section hash/coverage consistency, rejects unlisted or invented changed sections and unresolved semantic impact, maps reviewed impact declarations to version class, and checks required migration/compatibility/Owner-reference presence. It does not infer semantic meaning or authenticate the referenced approvals/evidence. Only the current Rev0.3.2 canonical source snapshot is available; no predecessor revision exists in Documents main, so no real historical diff or migration was executed. T-326 PARTIAL; T-315 PARTIAL; F-029 remains OPEN / PARTIALLY CORRECTED IN EAX CANDIDATE.

## NCGS-F-033 / F-028 / T-323 cross-binding update — HRA-038 / E-132

HRA-038 adds an EAX-only cross-binding layer from every general review-record `reviewer_attestation_ref` to the T-322 Ed25519 verifier. Twenty-two new tests verify exact contract/revision/spec_hash binding, reviewer assignment, attested decision, exact reviewed-artifact set, deterministic review-record snapshot digest, trusted-registry pin enforcement, signature verification, resolver failures and self-review rejection. Initial fixture-only CI failure is preserved in HRA-038; the fixture was corrected without weakening assertions.

Final implementation/test HEAD `1d03df5d6b707bb68ad90423b0d7f9a837f99754`: push 49797871164 (869 tests) SUCCESS; NCGS PR 49797880385 (897 tests) SUCCESS; GigaChat validation 49797880423 (897 tests, 2 skipped; analyze SKIPPED). This is a candidate-level integration only. The resolver, registry bytes and trusted digest are supplied externally; no real trusted root, production identity/key custody, canonical lifecycle records or durable review-record store is verified. T-323 PARTIAL; F-033 OPEN. T-322 PARTIAL; F-028 OPEN. No normative source or acceptance status changed.


## NCGS-F-011 / T-329 update — HRA-039 / E-133

Added a separate EAX-only Ed25519 signature profile for immutable owner approval decisions. The candidate uses its own domain separator, strict exact-byte parsing, an independently pinned owner-key registry snapshot, owner identity/authority/scope/validity/revocation checks, cryptographic signature verification and the existing exact decision-to-approval-event binding oracle. Fourteen tests pass on implementation/test HEAD `11f39385835428f8174a488153ee443ff46ab6ae`; push 49801860190 (883 tests) SUCCESS; NCGS PR 49801868946 (911) SUCCESS; GigaChat validation 49801868991 (911) SUCCESS, analyze SKIPPED. F-011 remains OPEN; T-329 PARTIAL. Registry trust-root origin/custody, real owner identity/key enrollment, rotation/revocation history and Owner approval of the Ed25519 policy remain unresolved. No Documents normative source/schema change or acceptance closure.


## HRA-039 register synchronization verification — EAX commit e0a75b9c28116f1a4063da88a6ad254588eb9398

The HRA-039 report, Findings Register, Master Test Register, Evidence Register, Change Ledger, Master Research, Document Sync and Audit Handoff were committed together at EAX research branch HEAD `e0a75b9c28116f1a4063da88a6ad254588eb9398`, parent implementation/test HEAD `11f39385835428f8174a488153ee443ff46ab6ae`. Read-back confirmed all eight files contain the HRA-039 update.
- Push run [49802524165](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802524165), job `153438125320`: SUCCESS; 883 tests; checked-out SHA exactly equals sync commit.
- NCGS PR run [49802535467](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535467), job `153438163077`: SUCCESS; 911 tests; PR head equals sync commit. Merge checkout `c54fe8cee415ad2e98c87bdfe7bbbf2c01d26e7d`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + sync commit; PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat PR validation [49802535477](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535477): SUCCESS; 911 tests; analyze SKIPPED.

This verifies the synchronized register/report snapshot, not normative NCGS acceptance. F-011 remains OPEN; T-329 PARTIAL; no Owner approval, independent closure or Documents source change.


## NCGS-F-011 / T-329 fail-closed hardening — HRA-039 / E-133

A post-implementation robustness review found that schema-invalid owner-registry structures could reach set operations after schema errors were collected. The verifier now returns schema errors before semantic iteration; a malformed owner_id regression confirms fail-closed behavior without an uncaught TypeError. Latest implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f`; 15 owner-approval tests pass. Push 49803268110 (884 tests) SUCCESS; NCGS PR 49803282300 (912) SUCCESS; GigaChat validation 49803281814 (912) SUCCESS, analyze SKIPPED. F-011 remains OPEN; T-329 PARTIAL. Documents main is now `ecbdbd8784aa63882b3ae900c39596fce8a330b3`; canonical NCGS source blob remains `2eab2b84e087d60aba96e736aa000d7ae119d95d`. No normative source change or closure.


HRA-039 final synchronization: implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f` (15 tests; push 49803268110 / 884 SUCCESS; NCGS PR 49803282300 / 912 SUCCESS; GigaChat 49803281814 / 912 SUCCESS, analyze SKIPPED). Final register/report sync commit `2eb2a56ec912b8d799936e89f08e3dc980e053bb`: push 49803715092 / 884 SUCCESS; NCGS PR 49803727540 / 912 SUCCESS; GigaChat 49803727699 / 912 SUCCESS, analyze SKIPPED. All final run heads and PR head were checked against the exact commit.


## HRA-040 cross-reference — NCGS-F-034 (2026-12-25)

HRA-040 observed a candidate-level enforcement gap in the EAX actor-separation oracle: AUTOMATION record authorship can pass for protected governance artifact kinds when an optional policy object is present; event_creator and cryptographic_signer actor types are not independently restricted for those kinds. This is relevant to the existing NCGS-F-034 scope. It does not establish a defect in canonical NCGS Rev0.3.2 and does not create a new Finding ID.

Disposition unchanged: NCGS-F-034 OPEN / UNDERSPECIFIED; engineering acknowledgement is not correction or acceptance; independent verification and Owner authority remain outstanding. Evidence/report: HRA-040, E-134. Proposed test: T-330 NOT EXECUTED.


## HRA-040-CORR-001 — interpretation correction under NCGS-F-034 (2026-12-25)

The initial HRA-040 summary overstated §24.8 by applying the AI-only prohibition in line 770 to AUTOMATION. Corrected reading: AI is expressly prohibited from creating/modifying/signing the protected records; the inspected clauses do not establish the same categorical ban for AUTOMATION. Automation authority remains UNKNOWN / UNDERSPECIFIED; do not infer permission from the candidate's optional policy object. The AI event_creator and AI cryptographic_signer candidate coverage gaps remain. NCGS-F-034 remains OPEN / UNDERSPECIFIED. See docs/ncgs/reports/NCGS_HRA_040_CORRECTION_001.md.
