# NCGS Master Research — Independent Audit

Mission: NAGAPLAS-NCGS-AUDIT-001
Target: NAGAPLAS-CGF-001 / NCGS Rev0.3.0
Normative source: 2nw8m4zf5y-jpg/Documents
Research source: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
Baseline Documents commit: 49b827ce6efa25bffeba2b066623ebee7079376d
Baseline source blob: f57473e73ec14195c8fb7b674033590f75fcf404
Baseline status: PROPOSED / NOT OWNER-APPROVED; PR #4 DRAFT / OPEN / UNMERGED

## Scope and authority
This audit is authorized by the owner-provided NCGS Continuous Research, Development & Zero-Loss Governance Mandate in the current turn. It covers the normative source, seven JSON Schemas, schema tests, CI workflow, revision history and observed contract inventory. No owner approval, merge, release or change to Documents/main is authorized or implied.

Finite first tranche:
- immutable normative identity versus mutable lifecycle/approval metadata;
- lifecycle transition table and schema semantics;
- INITIALIZE and TRANSITION_REJECTED event definitions;
- current schema/CI coverage and false-pass paths;
- AC-018 / AC-022 bootstrap consistency.

## Source provenance
An immutable source snapshot is stored under docs/ncgs/source/. It was retrieved from Documents branch contracts/120-functions-and-ai-copilot-20261213 at commit 49b827ce6efa25bffeba2b066623ebee7079376d. The source contract blob SHA is f57473e73ec14195c8fb7b674033590f75fcf404. Seven schema blobs, source tests and workflow are enumerated in source-manifest.json. These are evidence snapshots, not alternative normative contracts.

## Observed baseline
- Rev0.3.0 is a proposal, not owner-approved.
- Documents PR #4 is Draft/Open/Unmerged.
- Documents/main at baseline is 58b4bc2b2f5ee63867f4d8f878b17379c7d3b102.
- Exact PR-head CI run 49124758209 completed SUCCESS.
- It executed eight tests in 0.045 seconds; all eight passed.
- Those tests check schema meta-validity and selected structural/negative examples. They do not execute the full NCGS acceptance criteria, graph validator, lifecycle transition engine, hash verifier, signature verifier, revocation engine, delegation engine or deterministic baseline generator.
- NCGS-AC-001 through NCGS-AC-022 remain NOT EXECUTED in the normative source. The eight schema tests do not change those statuses.

## Confirmed findings

### NCGS-F-001 — Mutable approval status conflicts with immutable spec_hash
Severity: HIGH. Category: normative identity/hash model. Status: VERIFIED.

Rev0.2 §24.4 says normative Markdown MUST NOT contain mutable lifecycle state, approval state or generated timestamps; these belong in metadata and append-only records. It also says lifecycle transitions MUST NOT alter spec_hash.

Rev0.3.0 retains Status: PROPOSED / NOT OWNER-APPROVED in the Markdown header and a current approval record in §27 with proposed status, owner approval PENDING and effective date NONE. These values necessarily change when the same revision is approved or rejected.

Counterexample: hash the Rev0.3.0 Markdown while PROPOSED. Owner then approves that exact revision. If the header/§27 are changed to APPROVED, Markdown bytes and spec_hash change. If they are not changed, the source displays stale PENDING status. Either path violates the intended separation or produces misleading status.

Correction: remove mutable current lifecycle/approval fields from normative Markdown. Keep them only in metadata sidecars and append-only decision/transition records. Preserve old Rev0.3.0 bytes in Git history and record predecessor blob SHA.

### NCGS-F-002 — Transition schema accepts impossible lifecycle transitions
Severity: HIGH. Category: state-machine integrity/schema false positive. Status: VERIFIED by exact-content local execution.

Rev0.3 §24.3 defines an explicit transition table. The source event schema constrains the approve actor and escalation state pair but not the complete from/event/to relation. It accepts from_state=DRAFT, event_type=approve, to_state=ACTIVE, although only IN_REVIEW→approve→APPROVED is allowed.

Evidence:
- source schema blob SHA 7c27e786d3094bb8f4a69471e55990bc30102734;
- candidate schema blob SHA e512cb71acb13de45d93275512c12441358e8c4d;
- independent oracle blob SHA 1ab332110de2d97fcdbf7d37ec4ed1b17ec75894;
- test file blob SHA d17028f1bf40140a82883442d542717b0de24ce9;
- local run NCGS-LIFECYCLE-LOCAL-001: 15 tests PASS; 972 state/event/target combinations checked; all 19 normative rows accepted by candidate schema; invalid approval rejected.

Correction: encode the full transition matrix in schema and independently in a semantic validator. Cross-record authorization, conflict, hash, graph and migration checks remain semantic checks; JSON Schema alone cannot prove them.

### NCGS-F-003 — INITIALIZE and TRANSITION_REJECTED are schema-visible but normatively undefined
Severity: MEDIUM. Category: lifecycle completeness. Status: VERIFIED as a specification gap; candidate remedy tested.

The schema enum includes INITIALIZE and TRANSITION_REJECTED. §26.8 requires an initial lifecycle event, but §24.3 does not define INITIALIZE. The document says failed transitions MUST NOT mutate current state, but it does not define TRANSITION_REJECTED event/projection semantics.

Candidate semantics (PROPOSED, not owner-approved):
- INITIALIZE: first event; from_state=null; to_state=DRAFT; sequence=1; previous_event_hash=null; authorized creator.
- TRANSITION_REJECTED: append-only audit event; from_state and to_state equal unchanged current state; non-empty reason; no state projection mutation.

Correction: define both event types and enforce them in the schema and semantic validator.

### NCGS-F-004 — Bootstrap/acceptance criteria need an executable pre-approval path
Severity: MEDIUM. Category: adoption/acceptance. Status: UNDERSPECIFIED.

AC-018 concerns a baseline manifest for the initial approved contract set and is deferred by the one-time exception in §24.10. AC-022 requires two pilot contracts to pass metadata, graph, lifecycle, evidence and baseline validation before ratification. The source does not define whether AC-022 uses a provisional test manifest or the approved baseline governed by AC-018. The exception names initial ratification of Rev0.2.0, while the current proposal is Rev0.3.0.

Correction: define a provisional, non-normative pilot-validation manifest distinct from the first approved baseline; state exactly which revision may use the one-time exception and how Rev0.3.0 is adopted after Rev0.2.0. Do not waive AC-018 or infer approval.

### NCGS-F-005 — Nested schema extension policy is inconsistent
Severity: MEDIUM. Category: schema strictness. Status: INVESTIGATING.

Several nested object schemas omit additionalProperties, whose JSON Schema default is true. Top-level records reject unknown fields, but nested metadata, relations, baseline contract items, evidence source/execution/artifact references, delegation, revocation and human-attestation objects may accept unrecognized nested properties. Whether this is a defect depends on the intended extension/version policy; the normative source does not yet settle that policy.

## Local test execution evidence
The exact source schema, candidate schema, oracle and test-file bytes were reconstructed in a temporary local test tree and checked against their Git blob SHA-1 values before execution. Command:
python -m unittest discover -s .github/scripts -p test_ncgs_lifecycle_oracle.py -v

Environment: Linux x86_64; Python 3.13.5; jsonschema 4.26.0. Result: exit code 0; 15 tests in 0.089 seconds; OK. Stdout was empty; stderr contained the unittest report plus a non-fatal spreadsheet-runtime warmup traceback from the host Python environment. The traceback did not affect test execution. This is local execution, not GitHub Actions CI.

GitHub Actions for EAX PR #96: no workflow run was returned for the audit branch at the time of this record. Do not claim CI verification.

## Candidate correction boundary
The candidate schema and lifecycle oracle do not verify signatures, event hashes, graph closure, authority identity, evidence revocation, delegation validity, deterministic JCS hashes or baseline generation. They are not a full NCGS conformance validator.

## Documents proposal patch and exact-commit verification

The verified corrections were applied to the existing NCGS source file in Documents PR #4, not to an alternate main document. The file now identifies itself as Rev0.3.1; the predecessor Rev0.3.0 blob is preserved in Git history. The same PR branch contains the candidate transition-event schema, four additional tests and updated navigation references.

Documents branch commit: aa230554a5ca307fe2f27337c8ec973f37d53bbc. Exact read-back confirmed the contract blob SHA 3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c, schema SHA e512cb71acb13de45d93275512c12441358e8c4d and test SHA b589e8473ec5f8ab8d36e18f4ff1934b7d3920c8.

CI on the exact commit: PR run 49139424769 SUCCESS, 12 tests in 0.213 seconds; push run 49139419114 SUCCESS, 12 tests in 0.157 seconds. Both runs validate schema syntax, the full 19-row transition matrix, invalid-pair rejection, initialization/rejected-event semantics and immutable-status separation. The EAX semantic-oracle guard tests remain local-only; the full AC-016 event-chain criterion remains NOT EXECUTED.

Documents PR #4 remains DRAFT / OPEN / UNMERGED; Documents/main remains 58b4bc2b2f5ee63867f4d8f878b17379c7d3b102. The changes are synchronized between EAX research evidence and the Documents PR branch, not merged or owner-approved.

## Next bounded action

Continue with nested-schema extension policy, JCS hash identity vectors, append-only event-chain semantics, and the AC-018/AC-022 bootstrap path. Keep NCGS-AC-001..022 acceptance states unchanged until each criterion has complete evidence.


## Holistic research update — 2026-12-13 — HRA-001

### Live source identity and scope

The existing normative source remains `Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md`. Its current proposal content identifies revision 0.3.2. Documents branch `contracts/120-functions-and-ai-copilot-20261213` is at `d4dbb3c34d12bbf28941425eca99df43a149a954`; source blob SHA is `ada08305479286482475d92a43a09bcbe681f9d6`. Documents PR #4 remains DRAFT / OPEN / UNMERGED; Documents/main remains `58b4bc2b2f5ee63867f4d8f878b17379c7d3b102`. EAX PR #96 remains DRAFT / OPEN / UNMERGED; EAX/main remains `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.

The complete Rev0.3.2 source and its test/workflow/README snapshots are preserved under `docs/ncgs/source/revisions/Rev0.3.2/`. Manifest blob: `d09b80a90e0b773c8ecdb4cd4e7077593e723233`. The six unchanged schemas reuse their exact source snapshot blobs; the transition-event schema uses the candidate schema blob already stored in EAX. This is a research snapshot, not an alternative normative contract.

### Whole-document architecture map

The full normative source was read from its opening control clauses through §§29. The current cross-section map is:

- §§0–5: document identity, scope, normative language, taxonomy and hierarchy.
- §§6–7 and §24.2: typed relations, dependency semantics, precedence and conflict resolution.
- §§8 and 24.3–24.4, 28.1–28.2: lifecycle state machine, immutable event history and hash identity.
- §§9–10: contract structure and requirement quality/identity.
- §§11–12 and 24.5: traceability, evidence provenance and independent review.
- §§13–14 and 24.6: change control, compatibility, revision and baseline identity.
- §§15–18 and 24.7–24.8: repository package, security/IP, deviations, roles, AI provenance, attestation and delegation.
- §§19–20 and 24.9–24.11: acceptance criteria, adoption, bootstrap and operational prerequisites.
- §§21–25: unresolved issues and historical proposal/approval records.
- §§26–29: observed contract inventory, metadata/event authority, lifecycle corrections and Rev0.3.2 document-control reconciliation.

### Cross-section results

1. **§9 ↔ §§24.4/28.2:** direct ambiguity over mutable status/reviewer/date fields in normative Markdown. Corrected in proposed Rev0.3.2 §29.1.
2. **§6/§24.2 ↔ contract-record schema:** typed edge metadata cannot currently express required source/target requirement IDs and exit condition. NCGS-F-010.
3. **§24.4/§27 ↔ live repository:** metadata and event paths are declared but absent. NCGS-F-012; approval/activation remains unestablished.
4. **§28.3 ↔ seven-schema package:** approval decision is required but has no dedicated schema or fully specified record model. NCGS-F-011.
5. **§24.4/§24.5/§24.8 ↔ schema CI:** format keywords previously were not asserted; corrected with FormatChecker and 12 field-level negative cases.
6. **§19/§24.9 ↔ test parser:** duplicate AC IDs could evade the prior set-based check; corrected with table-row parsing and raw-count uniqueness.
7. **§24.2 ↔ nested schema policy:** 11 nested objects accept undeclared properties. Strictness versus namespaced extensibility remains a policy decision; no compatibility-breaking closure was applied.

### Initial status across the 20 mandated research directions

| Direction | Current evidence state |
|---|---|
| Contract Identity Model | Partially specified; metadata sidecar absent |
| Contract Type System | Taxonomy present; full registry records not verified |
| Contract Hierarchy | Conceptual model present; exact edges incomplete |
| Normative Precedence | Scoped rules present; conflict oracle not implemented |
| Contract Dependency Graph | Schema/model gap NCGS-F-010; validator not implemented |
| Contract Lifecycle State Machine | 19 normal rows plus INITIALIZE/TRANSITION_REJECTED candidate semantics tested; full event chain not verified |
| Versioning and Compatibility | Rules present; consumer migration and compatibility oracle not executed |
| Approval and Authorization Model | Roles and guards specified; approval-decision schema/key registry absent |
| Change Control | Normative process present; end-to-end change workflow not executed |
| Conflict Resolution | Normative process present; persistent conflict records and graph propagation not implemented |
| Evidence and Provenance | Schema package exists; artifact hash verification/revocation service not executed |
| Validation Architecture | Schema tests exist; semantic/graph/authorization validators incomplete |
| Registry and Discovery | Inventory snapshot exists; canonical generated registry absent |
| CI/CD Enforcement | Limited schema/structure CI exists; broad NCGS conformance gates absent |
| Audit and Recovery | EAX archive exists; NCGS event-chain recovery verifier not implemented |
| Deprecation and Supersession | Transition rules exist; cross-contract impact engine not executed |
| Contract Integrity | Hash rules specified; full JCS cross-implementation vectors not executed |
| Cross-Repository Consistency | Exact source/test/schema sync recorded for PR branch; not merged |
| Machine-Readable Metadata | Seven schemas exist; metadata sidecar and approval record absent |
| Automated Compliance Verification | Partial schema/lifecycle tests only; full AC-001…022 not executed |

This is a coverage map, not a completion claim. The Master Test Register remains DRAFT / NOT FROZEN. No acceptance criterion is promoted to PASS by the inventory or by schema CI.

### Current test evidence

- Documents PR run 49146757782 and push run 49146752118 on exact head `d4dbb3c34d12bbf28941425eca99df43a149a954`: SUCCESS; 13 tests; 0.141 seconds; Python 3.12.16 / jsonschema 4.23.0 with format extras. The combined Actions log shows all 13 test methods passing; stdout/stderr are not separately surfaced.
- EAX PR run 49147071528 and push run 49147066357 on exact head `6fc2ce86ec824e8b725ae0d28fa912870644a1af`: SUCCESS; 232 tests; 0.092 seconds in the recorded unittest run. Five holistic NCGS tests passed, including 11 nested-schema counterexamples, relation-schema gap, missing approval schema and source snapshot Git-blob identity.
- Failed Documents runs 49146477316 / 49146540009 and EAX runs 49147016557 / 49147020742 are retained as failure evidence. Corrections were applied and rerun; no failed result was deleted.

### Non-claims

No full graph validator, approval-decision schema, trusted actor/key registry, metadata sidecar, event-chain verifier, JCS cross-platform vector suite, revocation engine, delegation verifier or baseline generator has been completed. NCGS-AC-001…022 remain NOT EXECUTED unless a criterion-specific record says otherwise. NCGS remains PROPOSED / NOT OWNER-APPROVED; no implementation authorization, merge, activation or release is established.


## Final read-back checkpoint — HRA-001

The complete EAX research branch at commit `51db275af297016bebd7f703bc10abd51fcdb3ed` passed the NCGS audit workflow on the exact commit: PR run 49147475652 and push run 49147469416, 232 tests in 0.127 seconds, job 151186405208. The repository validation workflow also passed its `validate` job in PR run 49147475661 (job 151186405352); its separate `analyze` job was SKIPPED by workflow policy. This is not a GigaChat review. Documents CI remains verified on exact Documents commit `d4dbb3c34d12bbf28941425eca99df43a149a954` (PR 49146757782 / push 49146752118, 13 tests). Both PRs remain open Drafts; both main branches are unchanged.


## Final branch verification — 2026-12-13

After the research artifacts and handoff were committed at EAX head `27e315f9d7e945ecc07f0e3bc3f40450be1a557b`, the NCGS audit workflow passed on that exact commit: PR run 49147575638 (job 151186727148) and push run 49147571554 (job 151186714490). The PR run executed 232 tests in 0.159 seconds; the push run executed 232 tests in 0.129 seconds. Both outputs ended `OK`. The repository validation PR run 49147575630 passed its `validate` job; `analyze` was SKIPPED by workflow policy. This is not a GigaChat review.


## Holistic bootstrap analysis — HRA-002

### NCGS-F-013 / AC-018 / AC-022 dependency chain

The current clauses create a revision-sensitive bootstrap problem:

1. §24.9 defines AC-018 as generation and validation of a deterministic baseline manifest for the initial approved contract set.
2. §24.10 says the manifest includes the exact NCGS Rev0.2.0 spec_hash, approval record and APPROVED event, and therefore is generated after owner approval.
3. §24.10 permits a one-time exception only for initial ratification of Rev0.2.0; it is not reusable for later NCGS revisions.
4. §24.9 defines AC-022 as requiring two pilot contracts to pass metadata, graph, lifecycle, evidence and baseline validation.
5. §24.10 requires AC-022 PASS before the owner can approve the exact revision.

Under interpretation I-1, where AC-022 baseline validation requires the final AC-018 manifest, the pre-approval state cannot satisfy AC-022 because the final manifest requires an approval event, while approval itself requires AC-022. A small finite-state characterization test reproduces this conditional deadlock. This is an INFERRED conditional result, not a PROVEN universal impossibility.

Under interpretation I-2, AC-022 may use a provisional candidate baseline, and AC-018 later creates the final manifest. That could break the cycle, but no normative definition currently distinguishes the two artifacts, their hash identities, their acceptance evidence or the owner-authority boundary. The standard also does not state whether Rev0.2.0 must first be approved and then followed by a controlled revision to 0.3.2, or whether the bootstrap exception should be retargeted to the first exact revision actually submitted for initial ratification.

Candidate options for owner review (not adopted):
- A. Preserve the explicit Rev0.2.0 exception; define how an initial Rev0.2.0 approval can be performed and how Rev0.3.2 is subsequently reviewed, migrated and baselined.
- B. Retarget the one-time exception to the first exact NCGS revision submitted for initial ratification, with immutable owner decision and no reuse thereafter.
- C. Define a provisional candidate baseline for pre-approval AC-022, then a distinct final authoritative baseline after approval for AC-018. Specify separate IDs, hashes, validation scope and conversion rules.

No option is selected. This is a normative authority decision, not a mere schema implementation detail.

### Rev0.3.2 section identity correction

The first Rev0.3.2 proposal snapshot had a stale §27 heading naming Rev0.3.1 while its identity table named Rev0.3.2. The heading was corrected in the existing Documents source and a CI marker test added. The original candidate snapshot remains preserved; candidate-02 snapshot records the correction. Documents commit `3250d017b83ae67d3f2e97bdfa0fb4641f070054`, source blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`.


## HRA-002 verification checkpoint

- Documents source Rev0.3.2 corrected candidate-02: commit `3250d017b83ae67d3f2e97bdfa0fb4641f070054`, source blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`; PR and push CI both PASS, 13 tests (0.082s PR / 0.224s push).
- EAX current research checkpoint: `b86b13bc4cb68df9db9247b09ce1fd02b410960b`; NCGS audit PR/push CI PASS, 234 tests (0.182s PR / 0.121s push). Repository validate PR job PASS; Analyze SKIPPED by workflow policy.
- HRA-002 adds NCGS-F-013: conditional AC-018/AC-022 bootstrap cycle and Rev0.2.0-only exception ambiguity. This is UNDERSPECIFIED, not a proven universal deadlock and not resolved by the current patch.
- Documents PR #4 and EAX PR #96 remain DRAFT / OPEN / UNMERGED; main branches unchanged.

## HRA-003 — Finite-state comparison of NCGS bootstrap options A/B/C

Source: Documents proposed Rev0.3.2, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`, §§24.9–24.10. Full report: `docs/ncgs/reports/NCGS_HRA_003_BOOTSTRAP_VARIANTS.md`.

The literal §24.10 one-time exception is limited to Rev0.2.0; it does not apply to the currently proposed Rev0.3.2. The finite-state model distinguishes C (provisional candidate baseline), P (AC-022 PASS), A (exact owner approval), F (final AC-018 manifest) and X (activation), with safety invariant X ⇒ A ∧ F.

| Option | Exception scope | AC-022 baseline | Rev0.3.2 activation |
|---|---|---|---|
| A | Rev0.2.0 only | Final manifest | Unreachable |
| B | Retargeted to first ratification | Unspecified / final interpretation | Unreachable |
| C | Rev0.2.0 only | Provisional candidate | Unreachable |
| B+C | Retargeted once | Distinct provisional candidate | Reachable in model |

B+C trace: candidate generation → two-pilot AC-022 PASS → owner approval of exact pinned revision → distinct final AC-018 manifest → activation. A/B/C are not equivalent complete alternatives; B+C is a combined candidate policy, not selected or normative. Option B alone leaves the AC-022 artifact undefined; C alone leaves the exception scope unchanged. Candidate and final artifacts must have distinct IDs/hashes; candidate is non-authoritative and never implies approval/activation.

This is conditional on the explicit model guards and the literal final-manifest approval-event requirement. It does not prove B+C is the owner's intended or only policy. Owner decision remains required. No Documents source was changed.

## HRA-003 CI source-identity correction / EAX-CI-F-001

The prior E-029/E-030 entries described the push/PR test-count delta as unexplained. That diagnosis is superseded by direct source-tree evidence.

- Push run 49170158848 checked out commit `523db0837d19b385b60d16e2930e69a46670e35c`; 241 tests.
- PR run 49170165747 checked out synthetic merge commit `9cb5a94d7e69f247d8079d7f03c4ea8771154a0e`, with head parent `523db0837d19b385b60d16e2930e69a46670e35c` and base parent `74c0383a8c35c318cd0784334f2d9ac70e010260`; 244 tests.
- The merged test file blob `e709829a6f1242e582476de3159eeb5ead4d90a3` adds exactly three pre-existing GigaChat Runner tests compared with branch-head blob `f95a3d330f17c43272899e650b9fd9a8d587435b`.
- Conclusion: both runs succeeded on different trees. The three-test delta is an expected PR integration-tree difference, not nondeterministic discovery. Earlier records remain immutable but their UNKNOWN-cause interpretation is superseded.
- The previous workflow step name "Checkout exact revision" was inaccurate for pull_request events because checkout@v4 defaults to refs/pull/<n>/merge. The workflow correction now records checked-out SHA, event SHA, and PR head/base SHA, and broadens path filters to `.github/scripts/**`.
- Exact-commit CI for the workflow correction remains pending until runs on the new EAX commit complete.

## HRA-004 — NCGS relation-edge schema and graph-oracle research

Exact Rev0.3.2 §24.2 and source schema blob `f8fdae16428374bb006444b9537bc4e94320e443` show the relation item lacks source_requirement_id, target_requirement_id and exit_condition. EAX candidate schema `docs/ncgs/candidate/contract-record-relations-candidate.schema.json` adds these as required non-empty values and pins target ID/revision formats. The candidate retains optional dependency_type and open nested-object behavior pending explicit policy decisions.

A separate Tarjan SCC graph oracle and 14 candidate/negative tests have been added. It checks global relation ID uniqueness, source/target requirement references, exact target revision references and HARD_PREREQUISITE cycles while allowing other relation cycles. It does not claim reciprocal-link semantics or activation/bootstrap readiness.

Status: candidate/test source persisted in uncommitted blobs; CI pending. No Documents normative change.

## HRA-004 first CI attempt and correction

The first EAX run on `4b86f26066077846246f85848604f75643b3b5c5` exposed a candidate-schema defect: whitespace-only strings passed the new relation fields because `minLength: 1` does not trim. Push, PR and GigaChat regression jobs reproduced the same three failures; details and exact job IDs are in E-033. The correction adds a non-whitespace regex to all relation ID/owner/rationale/requirement/exit fields. Code review also identified recursion-depth risk in recursive SCC traversal, replaced with iterative Kosaraju and a 1,200-node chain regression. The corrected candidate and expanded tests are prepared; CI remains pending.

## HRA-004 exact-head CI result

On EAX head `ff3445eda8f47fcf6180abca3ae9c3b8b99b8313`:
- Push run `49171734825`, job `151263880276`: SUCCESS; 256 tests in 0.190s; checked-out SHA equals head.
- PR run `49171742621`, job `151263903260`: SUCCESS; 264 tests in 0.164s; checked-out merge SHA `310eb6561de401fa98cbeff10f3e00778c73c344`; parents are base `1301c95df04aa909749b06ac770e5e203fe66951` and head `ff3445eda8f47fcf6180abca3ae9c3b8b99b8313`.
- All 15 relation-oracle tests passed in both, including 1,200-node chain and whitespace-only rejection.
- Merge tree contains eight existing GigaChat test methods absent from branch head. This explains the 8-test difference.
- The PR event payload's base SHA `5a913d3b42721c7be047d9f1177a9f023a0c4c2c` differs from the merge commit's actual first parent `1301c95df04aa909749b06ac770e5e203fe66951`. This is consistent with the base moving after event creation, but exact timing is not proven. Workflow now logs merge parents separately and labels payload base as PR_EVENT_BASE_SHA.

## HRA-005 — Approval-decision artifact and binding research

Exact Rev0.3.2 §28.3 requires a separate immutable approval-decision artifact bound to contract_id, exact revision and spec_hash, and referenced by the approval transition. Current schema package lacks this artifact schema; transition event has only an untyped owner_decision_ref; baseline manifest has no declared bootstrap_approval binding. EAX candidate schemas, event digest extension, initial-bootstrap manifest schema and independent semantic oracle have been prepared.

A separate defect NCGS-F-014 was discovered: current transition schema accepts a reject event without owner_decision_ref despite §24.3 requiring an authorized owner decision and decision/evidence references.

The first candidate test run failed due an incorrect source snapshot path assumption (E-038). Correct paths now use the source-manifest-declared files. CI pending.

## HRA-005 exact-head CI result

On EAX head `2390537f8efd556a067781d4f98206b7b9b138ef`:
- Push run `49173447680`, job `151269374369`: SUCCESS; 279 tests in 0.401s; checked-out SHA equals head.
- PR run `49173454756`, job `151269397877`: SUCCESS; 289 tests in 0.273s; checked-out merge SHA `3a297c49981067cbbfde748222dba4380dcb7ede`; parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `2390537f8efd556a067781d4f98206b7b9b138ef`.
- Git Data API confirms exact PR merge parents. PR_EVENT_BASE_SHA remains an event-time snapshot.
- All 23 approval-binding tests passed in both, including T-069 and the F-014 reject-event counterexample.
- E-038 initial source-path failures remain preserved; corrected exact source-manifest paths pass.
- Candidate tests do not establish signature validity, authority-registry trust, append-only storage or full event-chain conformance.

## HRA-006 — NCGS metadata sidecar and lifecycle event adoption inventory

The complete Documents branch tree at commit `3250d017b83ae67d3f2e97bdfa0fb4641f070054` (tree `356d7835cbc0df355b7704f298cb66ee988f12b3`) contains 35 paths and is not truncated. It contains zero `.meta.json` sidecars, zero lifecycle event record/catalogue paths, one event schema definition, seven NCGS schemas, no generated baseline manifest instance and no pilot validation artifacts. Two non-schema JSON artifacts were inspected and contain no event_id/event_hash/owner_decision_ref/meta_hash fields.

F-012 is therefore VERIFIED as an adoption/implementation evidence gap. It is not a contradiction in the proposed NCGS while the standard remains PROPOSED / NOT OWNER-APPROVED. AC-016, AC-018 and AC-022 remain NOT EXECUTED. No Documents file was modified.

## HRA-006 first CI attempt and correction

Initial EAX CI on commit `8e0527f1f5389f6b12c84aa298b0c13bc090070b` failed one test in push and PR. The path classifier treated `AI-COPILOT-CPP20` as a pilot artifact because it used substring matching. This was a false positive in the classifier, not in the captured inventory. The classifier now uses token-boundary matching; no test or evidence was removed.

## HRA-007 — Nested schema extension policy analysis

Seven current NCGS Draft 2020-12 schemas contain 13 nested data-object schemas in scope: 11 omit `additionalProperties` (unknown fields accepted by default), two are already closed. Conditional/union schema fragments are excluded. The duplicated AI provenance shape has inconsistent unknown-property policy between contract-record and evidence-bundle.

Two full candidate sets are prepared:
- strict closure: close all 13 nested data objects; no extension map;
- namespaced extension: close all 13 direct objects and add optional `extensions` map restricted to `x-*` keys.

All seven schemas are included in each candidate set. Tests cover current counterexamples, candidate rejection, extension-key policy, meta-schema validity and conditional-fragment preservation. No Documents source changed; owner policy decision required.

## HRA-007 source drift correction

First CI exposed that duplicated AI provenance definitions differ beyond unknown-property policy: contract-record omits four minLength:1 constraints present in evidence-bundle. Candidate strict and namespaced schemas now harmonize those fields. The original source-parity assertion was corrected to characterize the divergence, and a separate candidate-parity regression was added. Failed run E-045 is preserved.

## HRA-007 exact-head CI result

On EAX head `c368056bd4211dea5d75c6dcf3c903f6ff17269e`:
- Push run `49175280110`, job `151275240510`: SUCCESS; 298 tests in 0.491s.
- PR run `49175284981`, job `151275255631`: SUCCESS; 308 tests in 0.434s.
- All 12 schema-policy tests passed in both.
- PR merge checkout `ab4a9a472de19fe130a4c5b3a840df8ea3bffd72`, parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `c368056bd4211dea5d75c6dcf3c903f6ff17269e`; Git Data API confirms.
- E-045 initial AI provenance parity assertion failure remains preserved; source drift is now characterized and candidate sets harmonize four minLength constraints.
- Strict vs namespaced extension policy remains an owner decision. No Documents source changed.

## HRA-008 — Owner-decision provenance across lifecycle transitions

§24.3 requires owner decisions for reject, reopen_for_revision, withdraw and reinstate, but the current event schema requires owner_decision_ref only for approve. EAX candidate adds a common owner-decision schema for REJECT/REOPEN/WITHDRAW/REINSTATE, a REJECT-specific profile, event ref+digest requirements for all four, and an independent semantic oracle. The event writer may be AI/AUTOMATION only when the owner decision artifact is separately authenticated; a HUMAN event actor must match decision_maker_id. This is candidate policy only. CI pending.

## HRA-008 exact-head CI result

On EAX head `fe8be2d629bbe3fd6d112ddfb18db179dd5e5a8e`:
- Push run `49176267898`, job `151278397373`: SUCCESS; 312 tests in 0.519s.
- PR run `49176273031`, job `151278412879`: SUCCESS; 322 tests in 0.394s.
- All 14 owner-decision tests passed in both.
- Push checkout fe8be2... with parent 49e2b2....
- PR merge checkout `ac6f7cd36a40dcc6e6fa97fcbc63553d53b0a4cf`, parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `fe8be2d629bbe3fd6d112ddfb18db179dd5e5a8e`; Git Data API confirms.
- Candidate covers reject, reopen_for_revision, withdraw and reinstate; all seven WITHDRAW source states tested.
- No Documents patch. Cryptographic signatures and authority registry remain NOT EXECUTED.

## HRA-009 — Graph governance and lifecycle impact oracle

The existing relation oracle covers reference integrity, duplicate IDs and HARD_PREREQUISITE cycles but not the remaining §24.2 obligations. A separate candidate oracle now checks supersession cycles, externally configured reciprocal relation types, hard-prerequisite readiness/bootstrap, and lifecycle impact for WITHDRAWN/SUPERSEDED/DEPRECATED targets. It emits deterministic conflict records, identifies affected requirements, does not mutate lifecycle state and blocks activation/release while an OPEN BLOCKING conflict remains.

Reciprocity mapping and non-hard dependency resolution remain underspecified. Migration compatibility, trusted approval evidence, append-only conflict persistence and production integration are not proven. 19 tests added; CI pending.

## HRA-009 verified checkpoint

- Current EAX research HEAD: `f7f45bacafd7fbe7733afa06343fb7c938eceea2`.
- Push run `49177256815` / job `151281525860`: SUCCESS, 332 tests in 0.726s.
- PR run `49177263838` / job `151281549326`: SUCCESS, 342 tests in 0.889s.
- All 20 graph-governance tests passed in both.
- PR merge parent list verified against Git Data API.
- F-015 candidate covers all currently specified graph/lifecycle checks except unresolved reciprocity matrix, non-hard dependency semantics, migration compatibility proof and persistent conflict-event handling.
- Next: integrate F-010 relation fields with F-007 strict/namespaced schema policies to avoid candidate drift, then continue production evidence/AC-016 gaps.

## HRA-010 continuation checkpoint

- Current task: integrate F-010 relation completeness with F-007 nested-schema extension policies.
- Added full strict and namespaced contract-record relation candidates; both require source_requirement_id, target_requirement_id and exit_condition.
- Strict relation object rejects unknown direct fields; namespaced candidate supports optional `extensions` with `x-*` keys.
- Both preserve AI provenance minLength harmonization.
- dependency_type remains optional pending exact owner policy interpretation.
- Nine integration tests added; CI pending.
- No Documents patch. Next: commit integrated candidates and test, verify exact-head CI, then continue remaining production proof/AC-016 and approval-authority gaps.



## HRA-011 — Lifecycle event-chain integrity and schema binding

The candidate verifier now validates raw UTF-8 event records using RFC 8785 JCS and SHA-256, omitting only event_hash while retaining previous_event_hash. It verifies unique event IDs, contiguous sequence, stable contract/revision/spec_hash identity, genesis shape, previous-hash linkage and state continuity. When supplied the owner-decision candidate event schema, it also validates required fields, transition pairs, date-time formats and owner-decision reference+digest requirements.

The 31-method event-chain suite includes RFC 8785 Appendix B and primitive vectors, Node/Python parity, valid and corrupted chains, all five owner-controlled transitions on valid state paths, missing decision reference/digest counterexamples, date-time rejection and state discontinuity.

Exact EAX head `30a6045e9e34669aecaa829d0ff5662fde622bb5`:
- NCGS push run 49218891898 / job 151415660885: SUCCESS, 372 tests.
- NCGS PR run 49218897475 / job 151415679770: SUCCESS, 382 tests.
- GigaChat Runner PR regression run 49218898155 / job 151415681887: SUCCESS, 382 tests.

The ten-test push/PR delta is explained by the main merge parent at `46ffe107036aee3b8078387722dc10f7a75d6b98`, which includes merged PR #105 and exactly ten additional GigaChat issue-runner test methods absent from the feature branch. The PR merge checkout `0267ef527d66232bd987b4d9086fed79dfa3a2b7` has parents main 46ffe... and branch head 30a6045.... Both test sets passed.

AC-016 and AC-017 remain NOT EXECUTED end-to-end: candidate verification does not establish append-only persistent storage, transaction/fork/truncation protection, trusted actor authority, cryptographic signature verification or cross-OS/runtime conformance. No Documents source changed.

## EAX-ART-001 — Research register path recovery

At the live research branch before this correction, `NCGS_MASTER_RESEARCH.md` and `NAGAPLAS_AUDIT_HANDOFF.md` both began with an Evidence Register body, duplicating the dedicated `NCGS_EVIDENCE_REGISTER.md` and losing their intended roles. The full Master Research content was recovered from the verified historical artifact at EAX commit `351b65676d360899ce35f766c178e15aa5c996b8`, path `docs/ncgs/NAGAPLAS_AUDIT_HANDOFF.md`, blob `403660a727d44d0e48d63d5f0634e3e403403ab1`. That content is restored to `NCGS_MASTER_RESEARCH.md` and extended with HRA-011. The dedicated Evidence Register remains separate. `NAGAPLAS_AUDIT_HANDOFF.md` is reconstructed as a concise current-state handoff. The mistaken prior blobs remain in Git history; no historical record was deleted or rewritten.

## HRA-011 final register synchronization — exact-head verification

The HRA-011 evidence, test, finding, requirements and document-sync registers were updated. The Master Research and Handoff paths were restored to their intended distinct roles. Final EAX HEAD `73cf8eaac72e92bf2405c39413f1d39a14a2ac76` passed:
- Push NCGS CI run 49219401570: SUCCESS, 372 tests in 1.554s.
- PR NCGS CI run 49219406617: SUCCESS, 382 tests in 1.587s.
- GigaChat Runner PR run 49219406695: SUCCESS, 382 tests in 1.872s.
The PR merge checkout is `46b291d3e303cd6e714581544642b30320d946bc`, parents main `46ffe107036aee3b8078387722dc10f7a75d6b98` and branch head 73cf8e.... The ten additional tests are inherited from merged PR #105 on main, as documented in E-058.

## HRA-012 — Append-only event-store protocol model

HRA-011 established that a valid hash chain can be truncated to a valid prefix without producing a hash error if no trusted external head/sequence is supplied. HRA-012 adds a finite abstract model:
- frozen snapshot identity and tuple of immutable raw event bytes;
- validation against separately supplied trusted head hash and expected sequence;
- compare-and-swap expected-head precondition;
- candidate identity, next sequence, previous hash, event schema and full-chain validation;
- accepted append returns a new snapshot whose prior raw bytes are an exact prefix;
- stale writers, sequence gaps, replay, identity drift, tampering and malformed snapshots fail closed.

18 tests passed on EAX head `ee9ee28d9fbd34b86cb05e3651943a5e254be697`: push 390 tests (run 49220428620), PR 400 tests (run 49220436943), GigaChat Runner PR 400 tests (run 49220436997). The exact CI evidence is E-060.

This is an abstract model, not a persistent backend. The trusted head checkpoint is an externally supplied assumption. The model does not prove that the checkpoint is protected, that event bytes and checkpoint update atomically, or that a real database/filesystem prevents update/delete/truncation across crashes and concurrent processes. AC-016 remains NOT EXECUTED end-to-end.

## NCGS-F-017 — Append-only event-store implementation evidence gap

The normative requirement is clear, but no persistent event-store implementation or protected head checkpoint is present in the current Documents source tree. HRA-012 supplies a candidate protocol model and a counterexample demonstrating why hash-chain validity alone cannot prove tail completeness. Persistent implementation and independent operational verification remain open.

## HRA-013 — SQLite persistent event-store prototype

A research-only SQLite backend was added after the abstract HRA-012 model. It uses WAL with synchronous=FULL, event rows protected by UPDATE/DELETE triggers, immutable store identity metadata, `BEGIN IMMEDIATE`, compare-and-swap expected head/sequence, complete event-chain/schema validation, and an atomic transaction containing both event insertion and metadata-head update. Failed metadata update rolls back the inserted event.

14 tests passed on EAX head `35029c83c3fdb2c039833683817d01e27e96ac34`: push run 49221226599 (404 tests), PR run 49221234355 (414 tests), GigaChat Runner PR run 49221234412 (414 tests). Exact evidence E-061.

The prototype does not persist or authenticate the external trusted checkpoint. It returns the new head/sequence to the caller after database commit. Cross-process concurrency, crash/power-loss recovery, external checkpoint atomicity, signature/authority validation and production integration remain NOT VERIFIED. NCGS-F-017 remains candidate-prototyped; NCGS-F-018 remains OPEN.



## HRA-014 — External witness commit and crash-recovery protocol model

HRA-013 proves a local SQLite transaction can atomically insert an event and update the database's local head metadata. It does not atomically update the caller-managed external checkpoint. The append operation returns the new checkpoint only after the SQLite commit. A process crash between those operations leaves a committed local row set and a stale external checkpoint. Reopening with that stale checkpoint fails closed, but the prototype has no recovery protocol to determine whether the event committed.

A checkpoint containing only (sequence, head_hash) detects truncation while independently protected, but it does not contain the event bytes needed to rebuild a lost local database. HRA-014 therefore models an external witness as a durable append-only event archive and makes witness acceptance the commit linearization point.

## 2. Normative basis and scope

Rev0.3.2 §24.3 requires an authoritative append-only sequence of immutable lifecycle transition-event records, with a mutable lifecycle state only as a generated projection. §24.4 defines event hashing and requires previous_event_hash to remain in the event-hash input. Neither section specifies the physical custody protocol, distributed commit ordering, recovery after a lost response, or witness rollback protection.

HRA-014 does not amend NCGS. It is a candidate operational protocol for satisfying existing append-only and recovery obligations. Cryptographic algorithms, authority registry, deployment topology, witness quorum and retention policy remain unresolved implementation choices.

## 3. Candidate protocol

### 3.1 Components

- Lifecycle writer: validates the proposed event and its actor/decision authority before persistence.
- Local projection store: rebuildable cache/projection. It may stage a pending event but cannot make that event authoritative.
- External witness log: independent trust domain with a linearizable append operation, monotonic per-stream sequence, unique event IDs, exact event bytes and durable append receipts.
- External anti-rollback anchor: a separately protected monotonic head or quorum/transparency checkpoint. Its custody is an explicit assumption until implemented and independently tested.

### 3.2 Commit point and write sequence

1. Validate the event against the NCGS transition relation, schema, JCS hash and authority evidence.
2. Stage the exact raw event bytes locally as PREPARED. Do not advance the authoritative lifecycle projection.
3. Submit the event to the witness with (stream_id, expected_sequence, expected_head_hash, event_id, event_hash, raw_bytes, raw_bytes_digest).
4. The witness performs one atomic compare-and-swap append. It accepts only the next sequence and matching previous head. This durable append is the protocol's **commit linearization point**.
5. The witness returns a receipt binding stream, sequence, event ID/hash, exact raw-byte digest and witness generation.
6. The local store verifies the receipt and atomically finalizes its projection. A crash before this step does not undo witness commitment.
7. On restart, the local store reconciles against the witness log before serving lifecycle reads or writes.

The witness must preserve the event bytes or a separately durable content-addressed payload whose digest and retention are bound by the witness record. A head hash alone is insufficient for full event-history reconstruction.

### 3.3 Idempotency and concurrency

- Repeating the same event ID with identical raw bytes returns the original receipt, including after a lost response.
- Reusing an event ID with different bytes is rejected.
- The witness serializes competing appends through a compare-and-swap on expected sequence and head.
- Of two different candidates based on the same head, at most one can commit. The loser must refresh and revalidate; it must not silently rebase an owner decision.
- A stale replay cannot advance the witness because its expected head is no longer current.

### 3.4 Recovery

At startup, verify the witness stream and compare the local committed history with the witness history:

- If local history is an exact prefix, replay the witness suffix into the local projection.
- If a local PREPARED event exactly matches an event already committed by the witness, finalize it idempotently.
- If a local pending event conflicts with the witness event at that sequence, quarantine the pending event and use the witness event.
- If local history is ahead of or differs from the witness, quarantine the local projection; do not infer authority from local metadata.
- If local storage is lost, reconstruct the projection from the witness event payloads.
- If the witness is unavailable or fails integrity/anchor checks, fail closed. Do not approve, activate or expose a new lifecycle state from an unverified local projection.

### 3.5 Crash-window classification

| Crash window | Durable witness state | Recovery result |
|---|---|---|
| Before local prepare | Old head | No event committed; retry may start |
| After local prepare, before witness append | Old head | Pending is uncommitted; retry exact bytes or retain for review |
| Request sent, response lost before/after witness commit | Query by event ID | Exact existing event returns original receipt; absent event may retry only against unchanged expected head |
| After witness append, before local finalize | New head and payload | Replay witness event; local projection catches up |
| After local finalize, response lost | New head and local event | Reconciliation is idempotent |
| Local DB rollback/loss after witness commit | New head and payload | Rebuild local projection from witness |
| Witness unavailable | Unknown/current witness state | Fail closed; do not claim commit |

## 4. Invariants and proof sketch

Let W be the witness sequence, L the local committed projection, and prefix(X,Y) mean X is an exact byte-for-byte prefix of Y.

- **W-MONO:** witness sequence increases by exactly one on a successful new append and never decreases.
- **W-CAS:** an append is accepted only when the caller's expected sequence and head equal the current witness head.
- **W-IDEMP:** one event ID maps to one exact raw-byte payload; exact retries return the same receipt, altered retries reject.
- **W-BYTES:** every witness entry binds the raw event bytes to their SHA-256 digest and event identity.
- **L-PREFIX:** after successful reconciliation, L is an exact prefix of W; after complete recovery, L = W.
- **NO-LOCAL-COMMIT:** local preparation alone never changes authoritative lifecycle state.
- **WITNESS-COMMIT:** lifecycle commitment occurs only at successful witness append.

**Inductive argument under the model assumptions:** Base state has empty W and L, so all prefix and sequence invariants hold. For a new append, W-CAS checks the unique current predecessor and next sequence; the witness adds exactly one entry, preserving all prior bytes and W-MONO. W-IDEMP prevents a second payload for the same event ID. The local store finalizes only from a matching receipt, so it can append only the exact next witness entry. Recovery first verifies that local history is a witness prefix, then copies the missing witness suffix; therefore L = W after complete recovery. Conflicting or ahead local state is quarantined rather than promoted.

This is a proof of the abstract state model only. It assumes the witness append itself is atomic, linearizable, durable and not rolled back; it does not prove those physical properties.

HRA-014 model and test specification are committed in EAX. Corrected 21-method suite passed exact-head CI E-066 on dd2e35537a0907682e6113c63c7140283470295b. No Documents normative file changed.


## HRA-014 exact-head model verification — E-064

Corrected research snapshot before the test-quality follow-up: EAX HEAD 5e5a4415a541202b239b38f96e26e0bcf3c20902. Push run 49252451017/job 151525662889: SUCCESS, 424 tests in 4.336s. NCGS PR run 49252465363/job 151525711078: SUCCESS, 452 tests in 7.169s. GigaChat Runner PR run 49252465280/job 151525711658: SUCCESS, 452 tests in 4.268s. The original 20 HRA-014 model tests passed. PR merge checkout 3e5bb254dd02fb4a2ba15da911037ae4a6aaef27 has parents main 65627f204275f984e2b133f7a7e912062b7a4a4c and head 5e5a4415a541202b239b38f96e26e0bcf3c20902; logs confirm. This is model CI only, not physical witness verification.

## HRA-014 self-audit follow-up

Post-CI inspection found T-201 did not rehydrate the pending payload on the simulated restart and the stored-history verifier lacked a duplicate event-ID check. Both are corrected in the next candidate revision; T-219 added. The original E-064 result remains preserved; corrected suite passed E-066. No normative source change.


## HRA-014 corrected 21-method exact-head verification — E-066

EAX HEAD dd2e35537a0907682e6113c63c7140283470295b: push run 49253033642/job 151527648879 SUCCESS, 425 tests in 6.966s; NCGS PR run 49253048055/job 151527695657 SUCCESS, 453 tests in 7.011s; GigaChat Runner PR run 49253048042/job 151527695748 SUCCESS, 453 tests in 5.987s. Push checked out exact HEAD dd2e355...; PR merge checkout 06f9dc9be98896949572d98e69624bd1aa46ad0c has parents main 65627f204275f984e2b133f7a7e912062b7a4a4c + branch head dd2e355...; logs confirm.
All 21 HRA-014 model tests passed, including corrected T-201 pending rehydration and new T-219 duplicate stored event-ID detection. The result establishes the abstract protocol model and test suite only. It does not establish a physical durable witness, independent custody, external anti-rollback root, power-loss guarantees or cross-process witness service implementation.


## HRA-015 — SQLite external witness backend first CI checkpoint

Added a separate file-backed SQLite witness store with WAL/synchronous=FULL, immutable event-row triggers, unique event IDs/hashes, exact raw payload custody, BEGIN IMMEDIATE and atomic event+metadata CAS. Added process-fault tests for crashes after event insertion, after metadata update before COMMIT, after COMMIT before receipt, and two independent processes racing the same expected head.

Initial EAX HEAD aecc070fa7e9e136aea79623f3dbdd9f970079af: push run 49253895979/job 151530572108 FAILED (446 tests); NCGS PR run 49253907402/job 151530611199 FAILED (474 tests); GigaChat Runner PR run 49253907380/job 151530611233 FAILED (474 tests). All three failed only at T-233, test_external_anchor_detects_consistent_database_rollback; 20 of 21 new witness-store tests passed individually. The fixture did not clear the old WAL/SHM sidecars before replacing the main DB file. Root cause is HYPOTHESIS until corrected CI passes. The restore fixture correction is committed at d11ed70505f21f3530fb177ccf92de8d4036180a; retest pending. Preserve E-067 as failed historical evidence.

Physical witness custody remains NOT ESTABLISHED: this prototype shares the same host/filesystem/admin domain as the primary process. F-017/F-018 remain OPEN; AC-016 NOT EXECUTED end-to-end.


## HRA-015 corrected exact-head verification — E-068

Corrected EAX HEAD d11ed70505f21f3530fb177ccf92de8d4036180a: push run 49254136224/job 151531371051 SUCCESS, 446 tests in 4.256s; NCGS PR run 49254148416/job 151531412659 SUCCESS, 474 tests in 4.465s; GigaChat Runner PR run 49254148341/job 151531412476 SUCCESS, 474 tests in 5.556s. Push checked out exact HEAD d11ed705...; PR merge checkout 382a6eb738d96639bbf830e0962b63baefd04db6 has parents main 65627f204275f984e2b133f7a7e912062b7a4a4c + branch head d11ed705...; logs confirm.
All 21 SQLite witness backend tests passed. This includes process termination after event insertion, after metadata update before COMMIT, after COMMIT before receipt, and two separate processes competing for the same head. T-233 now passes after a proper database restore clears stale WAL/SHM sidecars. E-067 remains as the original failed fixture attempt. The backend shares the host/filesystem/admin boundary with the primary store; independent custody and physical power-loss behavior remain unverified. F-017/F-018 OPEN; AC-016 NOT EXECUTED end-to-end.


## HRA-016 — Byzantine witness quorum arithmetic — E-070

EAX code HEAD 3afe92d13e48e1c465e9dd079eae1b82fa21a004: push run 49255067325/job 151534499599 SUCCESS, 466 tests in 7.519s; NCGS PR run 49255081496/job 151534550750 SUCCESS, 494 tests in 4.951s; GigaChat Runner PR run 49255081570/job 151534550903 SUCCESS, 494 tests in 3.506s. All 20 HRA-016 tests passed, including exhaustive quorum-intersection enumeration for n≤7.

Formal result: safe and available quorum threshold requires 2q−n≥f+1 and q≤n−f; feasible iff n≥3f+1; q_min=ceil((n+f+1)/2). This is arithmetic under stated assumptions, not a selected topology or consensus implementation. View-change, signatures and independent administration remain open.

## NCGS source-copy provenance

The Documents PR #4 source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d exactly matches EAX source copy docs/ncgs/source/revisions/Rev0.3.2-candidate-02/NCGS_Contract_Governance_Standard_Rev0.3.2.md. The separate EAX copy under docs/ncgs/source/revisions/Rev0.3.2/ has blob ada08305479286482475d92a43a09bcbe681f9d6 and differs by exactly one line, line 1004: it says Rev0.3.1 where the Documents source says Rev0.3.2. Treat the latter path as a stale/historical snapshot, not as the normative source. It is retained unchanged; no silent overwrite. The Documents/main branch still lacks the NCGS source; the current normative working source is on Documents PR #4.

Documents PR #4 recursive tree has 35 entries and no NCGS metadata sidecar or lifecycle events directory/records. The README identifies metadata sidecars and lifecycle event records as incomplete. No canonical roadmap or A-Z operational ledger path was found in the recursive trees of EAX research or Documents PR #4; no A-Z item is claimed updated. Broader product roadmap linkage remains UNKNOWN pending the canonical roadmap source.


## Master Test Register ID gaps — E-072

IDs 081–091 and 107–126 are absent from the current register. The first gap is visible at commit 49e2b2df25da97514e880cde0824997c9458cdac (after contiguous 001–080 in e32928e7124d407271c53be97a5a7e6c2c313a76); the second is visible at commit 351b65676d360899ce35f766c178e15aa5c996b8 (after 092–106 in 08ee40cc12e8eb64de1e7af4c814e339c3bb6b23). No rationale is recorded in the register. Do not invent or backfill rows. Keep MTR DRAFT / NOT FROZEN pending provenance recovery.


## HRA-017 — normative source spec_hash — E-073

Documents PR #4 source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d exactly matches the EAX candidate-02 mirror. The §24.4 canonicalizer and source probe passed all 7 tests. Exact spec_hash: 75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a. Raw SHA-256 is identical, confirming no BOM and no CRLF/bare-CR transformations were required. Source bytes: 76,574; splitlines count: 1,067.

CI on EAX HEAD 4331c627d461bc30343b821e1c04d1a6b8a51228: push run 49257253705/job 151541969284 SUCCESS, 473 tests; NCGS PR run 49257264703/job 151542006426 SUCCESS, 501 tests; GigaChat Runner PR run 49257264539/job 151542005775 SUCCESS, 501 tests. All 7 source-hash tests passed; all three runs emitted the same spec_hash.

The hash is a computed revision identifier only. It is not written to Documents because the metadata sidecar and lifecycle event record are absent and no owner-approved lifecycle event exists. No normative source change.


## EAX-REG-002 — audit artifact duplicate normalization

Self-audit of the synchronization commit found duplicate copies of HRA-016/source-provenance sections, duplicate T-241..T-260 rows, and exact duplicate CHG-032/CHG-033 and E-070/E-071 rows. The current MTR, findings, ledger, evidence and handoff are being normalized to unique canonical entries. Git commit 5d7655c8fc48ff247b28f2031afd4796703e27c3 preserves the pre-correction state. The initial E-068 pending row is retained as E-068-INITIAL, while final CI evidence remains E-068. This is an auditor synchronization defect, not an NCGS product finding. No underlying test or evidence result is discarded.


## EAX-REG-002 read-back verification

Corrective commit 037fae2b8150013213b195bbe0aa613c343b9c30 was read back from the research branch. MTR has 236 rows and 236 unique test IDs; duplicate T-241..T-260 rows are absent. Exact duplicate CHG/E rows are absent; one HRA-016 and one source-provenance section remain in Master Research, Findings and Handoff. E-068-INITIAL and final E-068 have unique identifiers. Git history retains the pre-correction state. The only unresolved test ID gaps are 081–091 and 107–126.


## HRA-018 — Master Test Register execution-state reconciliation

A live audit found stale NOT EXECUTED / CI PENDING labels for candidate suites already covered by exact-head CI. 211 existing MTR rows were reconciled against E-030, E-034, E-040, E-043, E-046, E-050, E-054, E-056, E-059, E-060, E-061, E-066, E-068, E-070 and E-073. T-023/T-024/T-026/T-027 are explicitly PARTIAL; T-025 is PASS only for same-Ubuntu Python/Node parity. AC-016..AC-022 end-to-end statuses are unchanged. Report: docs/ncgs/reports/NCGS_HRA_018_MTR_STATUS_RECONCILIATION.md. Baseline CI E-075 on HEAD e0777f24... passed 473 push / 501 PR / 501 GigaChat validation tests, but predates this reconciliation commit. No Documents change and no owner policy selected.


HRA-018 post-reconciliation verification: EAX HEAD e6d9085fb4875959ab539daef89c6be03945f952 passed push CI run 49263244698 (473 tests), NCGS PR run 49263258832 (501 tests) and GigaChat validation run 49263258712 (501 tests). Push checked out exact HEAD; PR merge parents verified. Evidence NCGS-E-076. MTR reconciliation is VERIFIED; NCGS AC-016..AC-022 end-to-end statuses remain open as stated in HRA-018.


## HRA-019 — Evidence authorship and human-attestation false acceptance

The exact Documents evidence-bundle schema accepts (1) AI-authored FAIL evidence without human attestation and (2) materially AI-assisted evidence encoded as HUMAN without author_type, AI provenance or attestation. Both counterexamples were reproduced. §24.8 requires AI/MIXED provenance and separate human review attestation regardless of result. EAX-only candidate schema adds author_type HUMAN/AI/MIXED and requires provenance plus attestation for AI/MIXED. A separate procedural oracle and 16 tests passed in E-077. NCGS-F-019 is HIGH / REQUIRED. Candidate is NOT NORMATIVE; Documents untouched; AC-021 remains NOT SATISFIED.


HRA-019 registry synchronization verified by E-078 on exact EAX HEAD 88c97327cab526ed3950684feca4ab816622e287: push 489 tests, NCGS PR 517 tests, GigaChat validation 517 tests, all SUCCESS. All 16 evidence-authorship tests passed. MTR rows T-268..T-271, F-019 and HRA-019 are synchronized. Candidate remains non-normative; AC-021 remains open.


## HRA-020 — Revocation record impact-scope completeness

§24.7 requires affected contracts, requirements, decisions and baselines, but the closed source revocation schema defines only affected_contract_ids. CE-020-A reproduces acceptance of an incomplete record. EAX-only candidate adds three typed impact arrays and validates all four categories. Initial whitespace-only vector failure was preserved in E-079; corrected candidate passed 15 tests in E-080. NCGS-F-020 is HIGH / REQUIRED. Issuer authenticity, impact discovery, downstream recomputation and durable revocation remain open. Candidate NOT NORMATIVE; Documents unchanged; AC-019 NOT SATISFIED.


HRA-020 register synchronization verified by E-081 on exact EAX HEAD 822597e6a8bfb1ece2d5ec6216b94f124f8601bf: push 504 tests, NCGS PR 532 tests, GigaChat validation 532 tests, all SUCCESS. All 15 revocation impact-scope tests passed. MTR rows T-272..T-276, F-020 and HRA-020 are synchronized. Candidate remains non-normative; AC-019 remains open.


## HRA-021 — Delegation validity interval semantics

The source delegation schema validates valid_from and expires_at as date-time fields but accepts equal or reversed endpoints; no separate semantic validator was found. CE-021-A reproduces acceptance. EAX-only temporal oracle requires timezone-aware timestamps and valid_from < expires_at, and evaluates an injected instant. Eleven tests pass in E-083. NCGS-F-021 MEDIUM / REQUIRED. The [start-inclusive, expiry-exclusive) convention remains HYPOTHESIS / owner confirmation required. Signatures, authority, scope, capabilities, revocation and production integration remain open; AC-020 NOT SATISFIED.


HRA-020 evidence-register synchronization verified by E-082 on exact EAX HEAD cf1185a62dbf0a6629fb055ca2ca6fc2a5cf0049: push 504 tests, NCGS PR 532 tests, GigaChat validation 532 tests, all SUCCESS. MTR T-272..T-276 now cite E-080/E-081/E-082. AC-019 remains open.


HRA-021 register synchronization verified by E-084 on exact EAX HEAD e0f8d7762577dbb46c863edb4bad70e161d049e8: push 515 tests, NCGS PR 543 tests, GigaChat validation 543 tests, all SUCCESS. All 11 delegation interval tests passed. MTR rows T-277..T-280, F-021 and HRA-021 are synchronized. Time boundary remains HYPOTHESIS; AC-020 remains open.


HRA-021 post-report synchronization verified by E-084 on exact EAX HEAD 13500f1de72eb6103fe0e48d46b28ad6ed28f0fc: push 515 tests, NCGS PR 543 tests, GigaChat validation 543 tests, all SUCCESS. MTR T-277..T-280 all cite E-083/E-084. Endpoint convention remains HYPOTHESIS; AC-020 remains open.


## HRA-022 — Immutable evidence correction-link completeness

§24.5 requires every correction to create a new evidence ID linked to the replaced record, but the closed source evidence-bundle schema has no record-kind or replacement-reference property. EAX candidate extends the HRA-019 schema with ORIGINAL/CORRECTION and replaces_evidence_id; independent graph oracle checks target existence, self-links, duplicates and cycles. Twelve tests passed in E-086. NCGS-F-022 MEDIUM / REQUIRED. Candidate NOT NORMATIVE; Documents unchanged; artifact-byte immutability and durable storage remain open.


## HRA-023 — Evidence revocation recomputation and gate blocking

Added an independent EAX reference model for §24.5. It preserves historical evidence and artifact references, derives REVOKED status at effective_from, recomputes requirement verification with an injected sufficiency predicate, sets UNVERIFIED when no remaining valid evidence is sufficient, and blocks dependent gates. It returns EVIDENCE_SUFFICIENT rather than approval. Fourteen tests passed in E-088. NCGS-F-023 MEDIUM / REQUIRED. The oracle assumes issuer/authenticity checks have already passed and is not a production service. AC-019 remains NOT SATISFIED pending trusted authority, durable append-only persistence, impact discovery and production gate integration.


HRA-023 register synchronization verified by E-089 on exact EAX HEAD 9097469c4a5eba8e17a7fe2b9003e5e56c41010f: push 541 tests, NCGS PR 569 tests, GigaChat validation 569 tests, all SUCCESS. All 14 revocation-recomputation tests passed. MTR T-285..T-289, F-023 and HRA-023 are synchronized. AC-019 remains open pending trusted authority, durable persistence and production integration.


HRA-023 final register synchronization verified by E-090 on exact EAX HEAD 1fa6ca8f785427a9d5814230f4332554357ef4fd: push 541 tests, NCGS PR 569 tests, GigaChat validation 569 tests, all SUCCESS. MTR T-285..T-289 cite E-088/E-089/E-090. AC-019 remains open pending trusted authority, durable persistence and production integration.


## HRA-024 — Human attestation cross-record binding

The HRA-019 candidate semantic oracle accepted any non-empty human_review_attestation_ref without resolving the referenced attestation. NCGS §24.8 requires exact binding to contract ID, revision, spec_hash, artifact hashes and reviewed diff, plus authenticated human reviewer and decision. Added a separate procedural cross-record verifier and 16 tests. E-091 exact-head CI passed (557 push, 585 NCGS PR, 585 GigaChat validation). The verifier checks semantic bindings and signature metadata shape only; it does not verify Ed25519 cryptography, trusted-key authority, identity authentication, trusted diff derivation, durable storage or production integration. NCGS-F-024 MEDIUM / REQUIRED; EAX research only; AC-021 remains NOT SATISFIED.


HRA-024 register synchronization verified by E-092 on exact EAX HEAD a22605083bae3f5b029e88a62ae8a387f4ec5d31: push 557 tests, NCGS PR 585 tests, GigaChat validation 585 tests, all SUCCESS. All 16 attestation-binding tests passed. MTR T-290..T-293, F-024 and HRA-024 are synchronized. Production cryptographic trust and integration remain NOT VERIFIED; AC-021 remains open.


## 2026-12-14 — Whole-contract cross-schema and lifecycle consistency pass

The complete delta is recorded in `reports/NCGS_WHOLE_CONTRACT_RESEARCH_DELTA_2026-12-14.md`. It extends the source-schema review from isolated candidate validators to cross-section consistency: 52 required string properties lack explicit lexical non-empty constraints; lifecycle expected identity can fall back to the event's own hash; guard booleans are not bound to typed immutable evidence; general review-record persistence is absent; revision/change-classification and per-revision chain provenance are underspecified; baseline, relation, actor/writer and verification-state models need reconciliation. The same report corrects earlier audit statements about F-025, F-026, F-001…F-005 and the exact nested-object count. These are research findings, not normative amendments. No acceptance criterion is closed by this pass.


## 2026-12-14 — baseline-manifest claim correction and counterexample tranche

The initial whole-contract delta overstated two baseline schema gaps. Current source blob enforces a 64-lowercase-hex pattern for manifest_sha256 and constrains graph_status to VALID/BLOCKED/INCOMPLETE. Those claims are withdrawn. Remaining gaps are duplicate unresolved_conflicts, duplicate (contract_id, revision), unvalidated contracts[].revision and unvalidated contracts[].transition_head. T-294..T-302 characterize the seven-schema empty-string surface, concrete schema false accepts and lifecycle oracle expected-identity bypass. Exact-head GitHub CI pending.


## 2026-12-14 — CHG-044 exact-head outcome

T-294..T-300 now have exact-head EAX CI evidence for their source-schema counterexamples. These PASS statuses mean the current normative schemas accept the documented false-complete/empty-string/duplicate/format inputs; they are not conformance passes. T-301/T-302 now pass after correcting the EAX lifecycle oracle to require externally supplied `contract_id`, `contract_revision` and `spec_hash` for every event type. Exact EAX HEAD `6bb6a3e30485caf2cfc797bef0ba102fe70b291c`: push run 49324597877 (567 tests), PR run 49324616610 (595 tests), GigaChat run 49324616561 (595 tests), all SUCCESS; GigaChat analyze skipped. Initial indentation failure and syntax-only correction are retained in E-094. Baseline `manifest_sha256` pattern and `graph_status` enum claims from the first delta were withdrawn after exact source reread. Documents source/schema unchanged; no NCGS AC closed.


## 2026-12-14 — source snapshot integrity gate added

Added MTR T-303 and `.github/scripts/test_ncgs_source_snapshot_integrity.py`. The test recomputes Git blob SHA-1 for every path in `Rev0.3.2-candidate-02/source-manifest.json`, checks path uniqueness/existence and pins the exact Documents source commit `3250d017b83ae67d3f2e97bdfa0fb4641f070054` and contract blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`. This is a provenance-integrity check, not contract conformance. CI pending. Historical Rev0.3.2 snapshot remains untouched.


## 2026-12-14 — CHG-045 source snapshot integrity verified

MTR T-303 passed on EAX exact HEAD `33e63d3c3313e9bac900fc7c7c8b6e3e90e2805e`. The test pins Documents HEAD `3250d017b83ae67d3f2e97bdfa0fb4641f070054`, contract blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`, verifies unique manifest paths and recomputes every manifested Git blob SHA. Push run 49325545041: 570 tests SUCCESS; PR run 49325573846: 598 tests SUCCESS; GigaChat run 49325573947: 598 tests SUCCESS (analyze skipped). E-095 records exact jobs and PR merge ancestry. This is source-provenance verification only; no NCGS AC is closed.


## 2026-12-14 — CHG-046 cross-section tests verified

Six tests T-304..T-309 reproduced additional whole-contract gaps: owner-controlled transitions accept missing owner-decision references; lifecycle event schema lacks typed evidence refs for several transition guards; general review-record schema is absent; revision predecessor/change classification are not represented in metadata schemas; verification-state vocabularies differ; and actor_type vs record writer/signer authority is underspecified. The actor/writer item is intentionally classified as ambiguity, not a proven direct contradiction.

Exact EAX HEAD `f6a0a664cb9ef6148125b8b47e21f8f62270377d`: push run 49326245677 (576 tests), PR run 49326266284 (604 tests), GigaChat run 49326266240 (604 tests), all SUCCESS; GigaChat analyze skipped. E-096 and MTR T-304..T-309 contain evidence. No Documents normative source/schema changed; no NCGS AC closed.


## 2026-12-14 — synchronized-head verification E-097

After CHG-046 registers and handoff were synchronized, exact EAX HEAD `a4099176edd15bd2811b1bd9eb9e725a5777261d` passed push 576 tests, PR 604 tests and GigaChat 604 tests (all SUCCESS; analyze skipped). E-097 records run/job identities and merge ancestry. The cross-section findings remain schema/contract characterization only; actor/writer/signer remains UNDERSPECIFIED. No Documents normative source or schema changed.


## 2026-12-14 — E-098 final synchronized-head verification

After all CHG-046 evidence and report updates, EAX exact HEAD `1f6c3924ec946476539389e69fcecc7b04f79a80` passed push (576), PR (604) and GigaChat (604) tests, all SUCCESS. E-098 records exact job IDs and PR merge ancestry. No NCGS source schema or normative contract changed. The 52-field scan and T-294..T-309 remain characterization evidence; the lifecycle oracle correction is EAX research-only; no acceptance criterion is closed.


## 2026-12-14 — E-099 final synchronized-head verification

The full suite passed on final research head `bd10c4536b81ea18a2363da043e740f04c74d951`: push 576 tests, PR 604 tests, GigaChat 604 tests, all SUCCESS. E-099 records exact run/job/merge provenance. T-294..T-309 remain counterexample/ambiguity characterization or EAX-oracle regression; none is a normative conformance claim. No Documents contract/schema changed and no AC closed.


## 2026-12-14 — E-100 final research-head verification

The complete current EAX suite passed on final research HEAD `f67432892897ef61d76a2454080d338bc3cc6275`: push 576 tests, PR 604 tests, GigaChat 604 tests, all SUCCESS. E-100 records exact job IDs and PR merge ancestry. This verifies the synchronized report/evidence commit; T-294..T-309 remain counterexample/ambiguity characterization or EAX-oracle regression. No Documents normative source/schema changed and no AC closed.


## 2026-12-14 — E-101 exact final-branch verification

The full EAX suite passed on final research HEAD `3a35a6fd5d8ac8af532bc8b35e5529e951b46f96`: push 576 tests, PR 604 tests, GigaChat 604 tests, all SUCCESS. E-101 records exact run/job/merge provenance. This head contains the synchronized MTR, evidence, change ledger, findings, master research, document sync, handoff and full report. No Documents normative source/schema changed; no acceptance criterion closed.


## 2026-12-14 — E-102 final exact-head verification

The complete EAX suite passed on final research HEAD `dbf660753608fdfbbef05136150932c2515370c4`: push 576 tests, PR 604 tests, GigaChat 604 tests, all SUCCESS. E-102 records exact job IDs and PR merge ancestry. The final synchronized package includes MTR T-294..T-309, E-093..E-102, CHG-044..046 and the full research delta. No Documents normative source/schema changed; no NCGS acceptance criterion closed.


## 2026-12-14 — E-103 final branch-head verification

The complete EAX suite passed on final research HEAD `ab910d438c12f0cf5138401bb52b0098cbd7d7d1`: push 576 tests, PR 604 tests, GigaChat 604 tests, all SUCCESS. E-103 records exact job IDs and PR merge ancestry. The final synchronized package includes MTR T-294..T-309, E-093..E-103, CHG-044..046 and the whole-contract report. No Documents normative source/schema changed; no NCGS acceptance criterion closed.


## 2026-12-14 — owner-decision duplicate-key parser defect corrected (NCGS-F-025)

Source and contract review identified a robustness defect in two EAX-only semantic verifiers: Python's default JSON decoder accepted duplicate object properties with last-value-wins semantics. A crafted decision byte sequence could decode to the same object as the caller-supplied decision while the event digest correctly bound the exact ambiguous bytes. This affected both the general owner-decision oracle and approval-binding oracle.

Added strict object-pairs parsing to both verifiers and two regression tests, NCGS-T-310/T-311. Each test includes a duplicate `decision_id` property, keeps the later value equal to the expected object, and updates the event digest to the exact ambiguous bytes. The verifier now returns `DECISION_BYTES_INVALID_JSON` before semantic binding. This is a research-oracle correction, not a normative-schema patch or proof of a production exploit.

E-104 records exact CI on code HEAD `456a0727a1a89e118f95bdfd862d26d7c534d85e`: push 578 tests, PR 606 tests and GigaChat 606 tests, all SUCCESS; both new tests passed in all three job logs. PR merge checkout `1ea909f67c1effb4ee97b76de5c4c358819f3c0c`. Documents source HEAD remains `3250d017b83ae67d3f2e97bdfa0fb4641f070054`; no normative Documents file/schema changed. No NCGS acceptance criterion closed.


## 2026-12-14 — E-105 final synchronized-head verification

After the F-025 correction and all register/report updates, exact EAX HEAD `7a3d4f9ebac8fa6de1c98a5bb268c6d4d79bbf4e` passed push 578 tests, PR 606 tests and GigaChat 606 tests, all SUCCESS. Runs/jobs: 49358514915/151898837237, 49358527082/151898885224, 49358527093/151898885715. PR merge checkout `eade6624d14121a3edd21ed7f29166337bf51cfa`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. The two duplicate-key regression tests passed in all three logs; GigaChat analyze skipped. This exact head contains the synchronized MTR, Evidence, Change Ledger, Findings, Master Research, Document Sync, Handoff and whole-contract report. Documents source remains `3250d017b83ae67d3f2e97bdfa0fb4641f070054`; no normative file changed and no AC closed.

## HRA-025 — 2026-12-14 continuous research continuation

Exact source: Documents PR #4 branch contracts/120-functions-and-ai-copilot-20261213, HEAD 3250d017b83ae67d3f2e97bdfa0fb4641f070054; Rev0.3.2 source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d; historical Rev0.2.0 source blob d5daba603be0a4a0ee81073b936bedb9f8170b91. Source spec_hash 75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a. Documents PR #4 remains OPEN / DRAFT / UNMERGED.

EAX code head: 20151806bdd0f4f6c3c2eb93ed26cf33f6b35d82, branch research/ncgs-governance-audit-20261213, PR #96 OPEN / DRAFT / UNMERGED.

Candidate work completed and verified:
- Deterministic baseline manifest generator/verifier and exact Rev0.2.0 bootstrap cross-record binding: 34 tests.
- Typed lifecycle evidence reference resolver: 17 core tests.
- Conditional lifecycle guard evaluator: 9 tests. AI/MIXED approvals require HUMAN_ATTESTATION; withdrawals from APPROVED/ACTIVE/DEPRECATED require WITHDRAWAL_IMPACT. Caller-supplied guard context is not authenticated by this oracle.
- Reviewer authority candidate: 19 tests; blank identity/key/scope rejected; cryptographic signature verification not implemented.
- Revision lineage candidate: 18 tests; malformed inputs fail closed; semantic diff classification not implemented.
- Event address tuple candidate: 10 tests; no canonical URI, physical storage or durability.
- Cross-section gap characterization: 8 tests; transition_head differential conflict: 1 test.

Exact-head CI:
- Push 49376184508/job 151962069357: exact HEAD 20151806bdd0f4f6c3c2eb93ed26cf33f6b35d82, 696 tests, SUCCESS.
- NCGS PR 49376198058/job 151962119265: merge checkout 4ed93a48e8c80c3efe47a89509b76c168e214cf6, parents main 65627f204275f984e2b133f7a7e912062b7a4a4c plus exact branch head, 724 tests, SUCCESS.
- GigaChat validate 49376198042/job 151962121145: 724 tests, SUCCESS; analyze 151962123941 SKIPPED.
- The 28-test difference is due to the PR merge checkout including tests from base main. Test results are not transferred between SHAs.
- Failed iterative runs are preserved in E-112; none were deleted or promoted to PASS.

New findings and limits:
F-026..F-034 are recorded in the Findings Register. Candidate defects F-027/F-028/F-029/F-032 have corrections in EAX only. F-026/F-030/F-031/F-033/F-034 remain source gaps or underspecified interfaces. T-320..T-328 remain NOT EXECUTED or BLOCKED. No NCGS AC is closed. No normative Documents file/schema was modified.

Next bounded work:
1. Resolve baseline source-artifact/test-evidence refs against exact GitHub commit bytes.
2. Authenticate guard_context provenance from exact contract metadata and event identity.
3. Add cryptographic reviewer signature verification and a full review-record lifecycle model.
4. Resolve transition_head representation by owner decision; do not infer event_id vs event_hash.
5. Define canonical event-store addressing and test durable append/recovery/concurrency.
6. Define initiator/decision-maker/record-author/writer/signer roles and cross-record binding.
7. Add semantic revision diff classification and migration compatibility oracle.
8. Execute actual Rev0.2.0 bootstrap and pilot baseline with real Documents records, once required artifacts exist.

## HRA-025 — Documents sidecar persistence

The HRA-025 NON-NORMATIVE audit memo has been persisted in Documents PR #4 under contracts/NCGS/research/NCGS_AUDIT_SYNC_2026-12-14_HRA-025.md. Documents commit 1e97bdd17fc838277fa1d0786ca3ef7811460de3, blob 3b2095e7801859534e553dcbdb446cad3f62194b. Both Documents push and PR validation passed 13 tests. Source blobs for Rev0.3.2 and Rev0.2.0 remain unchanged. This is a research sidecar, not an amendment or approval. EAX Document Sync records the back-reference; remaining gates T-320..T-328 remain open.


## HRA-026 — baseline provenance exact-pin resolver (2026-12-14)

The T-320 candidate has advanced from shape-only validation to an executable exact-pin resolver contract. Source-artifact and test-evidence entries now independently identify repository URL, full commit SHA and path, allowing the normative Documents source and EAX evidence to reside in separate repositories. The resolver callback is invoked with that exact tuple; it never resolves from a branch/tag label. Source artifacts are checked using Git blob SHA-1 over the Git object header and exact bytes; test-evidence files are checked using SHA-256 over exact bytes. Missing objects, resolver exceptions, non-byte results, malformed paths and digest mismatches fail closed.

Seven new resolver tests pass. Exact EAX HEAD `a338240a3ba1dda9f90267edbf8c758c8d24a191`: push run 49385276122/job 151994532887 (703 tests), NCGS PR run 49385291216/job 151994587912 (731 tests), GigaChat validate run 49385291200/job 151994585665 (731 tests), all SUCCESS; analyze job 151994588877 SKIPPED. Push checked out exact HEAD. PR merge checkout `083027f3d1da897b6d5386853d8f858b0b77c636`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.

Limit: the resolver is callback-driven; no live GitHub API adapter and no complete real baseline evidence set have been resolved by this candidate. The normative source baseline schema still lacks the provenance object; no Documents source/schema was changed. F-026 remains OPEN / PARTIALLY MITIGATED; T-320 PARTIAL; no NCGS AC closed; MTR remains DRAFT / NOT FROZEN.

### HRA-026 Documents synchronization — E-118

The NON-NORMATIVE HRA-026 memo is persisted and read back in Documents PR #4 at `contracts/NCGS/research/NCGS_AUDIT_SYNC_2026-12-14_HRA-026.md`; commit `67fedf396a6befb6e3ae4175267362ec724202de`, blob `d324af33ac43f909be4c79960f898092a129a179`. Documents push and PR validation each passed 13 tests (runs 49386147185/job 151997619065 and 49386162312/job 151997668903). Rev0.3.2 and historical Rev0.2.0 source blobs remain unchanged. Documents PR #4 remains OPEN / DRAFT / UNMERGED. T-320 remains PARTIAL; no NCGS AC closed.


## HRA-027 — authenticated guard-context provenance (2026-12-14)

**Finding:** NCGS-F-032 (HIGH), Issue #126. **Test:** T-321. **Result:** PARTIAL / EAX research candidate only.

The public typed guard verifier now takes raw metadata/event bytes and independently expected identity plus externally trusted meta_hash/event_hash pins; it does not accept caller-supplied guard_context. It validates the metadata and candidate event schemas, recomputes RFC 8785 hashes, binds both records to the exact contract identity, requires metadata.current_transition_event_id to equal event.event_id, requires that event ID in lifecycle_event_refs, and checks metadata.lifecycle_state == event.to_state. It derives author_type from metadata and from_state from the exact event. Thirteen tests cover valid derivation, missing pins, forged author_type/from_state, stale event ID, missing event reference, projection mismatch, identity mismatch, AI approval attestation and duplicate JSON properties. The source schema permits AUTOMATION author_type; the evaluator now accepts that value without misclassifying it as AI/MIXED.

Exact EAX HEAD `d389ad1215478980465ed27fe0a757f17d9fb09b`: push run 49391111660 (716 tests), NCGS PR run 49391126481 (744 tests), GigaChat validate run 49391126467 (744 tests), all SUCCESS. The PR merge checkout is `bf9db7c2cf9f8c1e1f3d466ba40a27568a69e443`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + exact branch head. Failed runs on `0a0e143...` and `e700380...` are retained; see E-112/E-119 and HRA-027.

**Trust boundary:** trusted_meta_hash must be sourced from an independently verified baseline/registry and trusted_event_hash from an independently trusted event-chain checkpoint/witness. The verifier checks these pins but does not retrieve or authenticate their origin. No real metadata sidecars/event records exist in the Documents tree; live resolution remains NOT EXECUTED. T-320/T-321 remain PARTIAL; F-031 transition_head representation remains unresolved. No NCGS AC closed and no normative Documents artifact changed.


## HRA-028 — whole-register GitHub finding intake reconciliation (2026-12-14)

The NCGS Finding Register contained 34 stable findings and no matching NCGS GitHub Issues. Created one canonical Issue for each original ID, preserving the IDs and register dispositions. All 34 canonical Issues are OPEN and have an engineering ACKNOWLEDGED comment. Mapping is recorded in the Finding Register and E-120. F-011's canonical Issue is #138; accidental duplicate #137 was commented as DUPLICATE, labelled with the existing `duplicate` label, and closed as duplicate without deleting history. Severity distribution: 17 HIGH, 15 MEDIUM, 2 UNCLASSIFIED; no BLOCKER/CRITICAL; 0 disputes; 0 clarification responses; 0 independent closures. Existing EAX labels are generic and no `ncgs`, `audit-finding`, `engineering-action-required` or `status:*` labels exist; no misleading labels were applied. This is intake/acknowledgement, not technical agreement, correction verification or Owner acceptance.


## HRA-029 — human-review Ed25519 signature candidate (2026-12-14)

**Test:** NCGS-T-322. **Finding:** NCGS-F-028 (MEDIUM), related open issues F-011, F-033 and F-034. **Result:** PARTIAL / EAX candidate only.

The Documents source human-review-attestation schema requires an Ed25519 envelope but does not define canonical signed bytes or a trusted key registry format. §§12.3 and 24.8 require authenticated reviewer authority and signed delegation records. The EAX candidate defines a domain-separated JCS payload for human-review attestations only, validates a candidate reviewer-key registry, pins its JCS digest externally, checks reviewer identity/scope/validity/revocation and independence, then verifies Ed25519 using Node `node:crypto`. The profile does not cover owner-approval or delegation signatures.

EAX HEAD `a5469c2877e2b5e0ef81801981e129b012f54701`: 18 new tests pass, including RFC8032 known-answer, tampered payload, cross-domain replay, missing/mismatched pin, revocation, expiry, scope, identity, independence, invalid key/signature and unavailable runtime. Push 49397514230/job 152038048505: 734 tests SUCCESS; PR 49397525256/job 152038086245: 762 tests SUCCESS; GigaChat validate 49397525258/job 152038086182: 762 tests SUCCESS; analyze job 152038088943 SKIPPED. PR merge checkout `0def412ac8aebe685a9c7babc454a171cbe774d7`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.

**Trust boundary:** expected registry digest must come from an independent trust anchor. No real reviewer registry, trusted digest source, key enrollment/rotation/revocation service or archival key history exists in the Documents PR tree. The candidate verifier does not prove custody. T-322 remains PARTIAL. F-011 owner-decision signature, delegation signatures, F-033 review-record lifecycle and F-034 actor separation remain open. No AC-021 end-to-end acceptance or normative Documents change.


## 2026-12-15 — Documents research archive consolidation

The complete EAX NCGS research package was synchronized into Documents PR #4 without changing the normative contract or source schemas.

- Documents commit: `6400f3a699eaf22bbdda492a0d254a5d7a7cc3de`.
- EAX source snapshot: branch `research/ncgs-governance-audit-20261213`, HEAD `5c4a4e06ed46e17361bd6f3dfeb9935ac9c49a1c`.
- 164 research files imported under `contracts/NCGS/research/eax-snapshot/`; all Git blob SHAs matched exactly.
- Added a single restoration dossier, research README, EAX snapshot manifest and raw conversation archive pointer.
- Documents push run 49428021928 and PR run 49428030285 both SUCCESS on the exact Documents commit; each ran 13 tests and logged `OK`.
- Normative source remains `contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`. PR #4 remains OPEN / DRAFT / UNMERGED.
- No NCGS acceptance criterion, finding, lifecycle state or Owner approval was changed by this synchronization. E-122 / CHG-062 record the evidence.


## HRA-030 — General review-record lifecycle candidate (2026-12-16)

F-033 / T-323 is PARTIAL. An EAX-only candidate schema and cross-record lifecycle oracle were added for review assignment, scope/SLA, reviewer roles, findings, recommendations, owner-decision references, corrections, verification and closure. AI/MIXED provenance is required by the candidate when applicable; human-attestation references are required before review completion. Thirty-four new tests pass on exact EAX HEAD `5e3e5edc298216b463cb10f48c1a19bbd85f806f`: push 768 total, NCGS PR 796 total and GigaChat validate 796 total, all SUCCESS. External artifact/authority resolution, trusted signatures, event-store persistence and independent verification remain open. No normative source or AC closure. See HRA-030 / E-123.

## HRA-031 — T-324 event-store evidence reconciliation (2026-12-16)

A stale MTR label was found: T-324 said NOT IMPLEMENTED / NOT EXECUTED although T-316 and HRA-012…HRA-016 already supplied event-address, append-only model, SQLite event store, witness protocol, SQLite witness and quorum candidates. Five store/witness test classes (18 + 14 + 21 + 21 + 20) total 94 tests and all pass in current exact-head CI. T-324 is corrected to PARTIAL. Independent witness custody, authenticated receipts/trusted keys, anti-rollback root, cross-host consensus, production integration and AC-016 end-to-end remain unverified. F-030/F-017/F-018 remain OPEN. See HRA-031 / E-124.


## E-125 — HRA-030 / HRA-031 full register synchronization verification

The consolidated research and register snapshot at EAX HEAD `7656c5dd864f4a1e3d61128ef0c9bef58c9cf9fd` passed exact-head CI: push 49716905159/job 153150746082 (768 tests) SUCCESS; NCGS PR 49716911325/job 153150767722 (796 tests) SUCCESS; GigaChat PR validation 49716911267/job 153150767143 (796 tests) SUCCESS; GigaChat analyze 153150769025 SKIPPED. PR merge checkout `324c0b882d3e25386c627db28c582eb0381c728c` has parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` and branch HEAD. T-323/T-324 remain PARTIAL; no finding or acceptance criterion is closed.


## HRA-032 — actor-role separation and cross-record binding candidate (2026-12-16)

F-034 / T-325 advanced from NOT IMPLEMENTED to PARTIAL. The EAX-only candidate schema and oracle explicitly represent 12 roles: request initiator, action performer, authenticated identity, authorized identity, responsible authority, reviewer, approver, decision-maker, record author, event creator, persistence writer and cryptographic signer. Each role is explicitly applicable or N/A with a reason. The source event actor_id/actor_type mapping, authority capability names, role-equivalence mapping and distinct-role requirements are explicit policy inputs; no identity or role is inferred from actor_type/author_type.

The oracle resolves typed identity, authentication, authority, decision, reviewed-artifact, authorship-provenance, human-attestation, event, write-receipt, signing-key and signature references, binding resolved records to one operation and exact contract ID/revision/spec_hash. It verifies actor/type, authenticated principal, authority principal/issuer/capability/action scope, decision-maker/authority links, event actor and creator, persistence writer and exact artifact digest, and signer/key/signature digest and scheme. AI/MIXED authoring requires provenance and a separate human attestation for contract/patch/evidence/review artifacts; AI/MIXED authoring of owner-decision, human-attestation, delegation or transition-event records is rejected. AUTOMATION is not silently equated with AI.

Thirty-two new T-325 tests pass on exact HEAD `7655937e85906ce8879fa47b86c5f0778fcee52c`: push 49727041880/job 153183948913 (800 tests) SUCCESS; NCGS PR 49727049270/job 153183972755 (828 tests) SUCCESS; GigaChat validation 49727049289/job 153183972283 (828 tests) SUCCESS; analyze 153183974907 SKIPPED. Initial six-test failure at HEAD `038b67d288aa3ed945fdf0fd8842b8bd80476995` is preserved; corrective commits and final verification are recorded in E-126.

Limitations: resolver/signature verifier are injected; real identity/authentication/authority registries, authority trust root, Owner-approved capability and distinct-role matrices, canonical event.actor role mapping, production signature/key custody, persistent write receipt and event-store integration are NOT VERIFIED. T-325 PARTIAL; F-034 OPEN; no NCGS AC closed and no Documents normative source/schema changed.


## HRA-033 — Canonical source authority and external lifecycle record gap (2026-12-16)

The current canonical Markdown is pinned to Documents main `32c829fca9c33a6fcc44867ee819f3586f3a6679`, path `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`. This is an exact blob match with the EAX Rev0.3.2 candidate-02 snapshot. The older EAX root source manifest remains a historical Rev0.3.0 pointer.

The Markdown's static header says repository location `contracts/NCGS/`; §27 declares the metadata record at `contracts/NCGS/NAGAPLAS-CGF-001.meta.json` and event chain at `contracts/NCGS/events/`. Documents main has seven tree entries and no such metadata, events or schema package. Documents PR #4 branch HEAD `6400f3a699eaf22bbdda492a0d254a5d7a7cc3de` contains seven schemas and a candidate transition schema, but no metadata sidecar or lifecycle event records; it is OPEN / DRAFT / UNMERGED.

§0 and §27 prohibit inferring APPROVED or ACTIVE when external records are absent or unverifiable. Source text identity is VERIFIED; lifecycle/approval authority is BLOCKED / NOT VERIFIED. No approval, activation or implementation authorization is inferred. This is an engineering source gap, not a newly assigned auditor Finding ID.

The event schema field names used in HRA-032 are observed in a non-merged PR #4 candidate schema blob `e512cb71acb13de45d93275512c12441358e8c4d` and a historical Rev0.3.0 schema blob `7c27e786d3094bb8f4a69471e55990bc30102734`. Neither is a current canonical schema file in Documents main. T-325 therefore remains exploratory and PARTIAL pending a current authoritative schema and Owner policy for event.actor semantics.


## HRA-034 — live exact-pin GitHub resolver (2026-12-16)

T-320 advanced from callback-only to a read-only GitHub API adapter. The resolver accepts exact repository URL, full commit SHA and repository-relative path; traverses commit/tree objects; resolves the blob; decodes bytes; validates blob size and recomputes Git blob SHA-1. It rejects malformed pins, missing token, truncated trees, invalid blob metadata, size mismatch and digest mismatch. The NCGS workflow passes its read-only `github.token` only to the test step; no secret or credential was created or modified.

Nine adapter unit tests and one live EAX same-repository source/evidence test pass on code HEAD `e9a3df468c57ff42d3d1f3884377d63948d393e7`. Exact CI: push 49729228858/job 153191079513 (810) SUCCESS; PR 49729235203/job 153191099261 (838) SUCCESS; GigaChat validation 49729235210/job 153191099806 (838) SUCCESS; GigaChat live test skipped due no token; analyze skipped.

The live test pinned the EAX source script blob and HRA-026 evidence report to immutable commit `cbcfe9a1ea94942fda8f8e05c5c9301403479b14`. This is a sample, not the complete NCGS source/evidence set. Documents is private and EAX GITHUB_TOKEN is scoped to EAX; cross-repository Documents access is BLOCKED without Owner-controlled read-only credential provisioning. The source baseline schema still lacks the §14.3 provenance object. T-320 PARTIAL; F-026 OPEN.


## HRA-035 — T-321 live exact-pin guard-context integration (2026-12-16)

The new live integration test resolves the historical metadata schema, candidate transition-event guard-evidence schema and candidate guard policy from immutable EAX commit `cbcfe9a1ea94942fda8f8e05c5c9301403479b14`, verifies each Git blob SHA-1, and passes the fetched schema/policy into the authenticated guard-context and typed evidence oracles. Synthetic in-memory metadata, event and evidence fixtures are used. This verifies adapter/oracle integration only; it does not prove real metadata/event retrieval, independent trusted-pin acquisition or production trust.

Fourteen T-321 candidate tests pass when live integration is enabled. Exact code HEAD `0821e8ea5e471198f588b82a7fab2c1b588c032b`: push 49730639594/job 153195665726 (811) SUCCESS; PR 49730645717/job 153195685548 (839) SUCCESS; GigaChat validation 49730645761/job 153195685611 (839) SUCCESS with live tests skipped; analyze skipped. Initial test-fixture NUL separator defect at 6c949ec was corrected and preserved.

T-321 PARTIAL; F-032 OPEN. Documents main still lacks actual metadata/event records and current schema package; HRA-033 applies. No normative change or NCGS acceptance closure.


## HRA-036 — T-324 SQLite witnessed event-store integration (2026-12-16)

The EAX-only `SQLiteWitnessedEventStore` coordinates the existing SQLite lifecycle-event projection and a separate SQLite witness log. It treats witness append as the commit point, validates the witness chain against the contract event schema and an injected event-authority verifier, checks an externally supplied checkpoint as an exact witness prefix, rejects local projection divergence, and replays witness-committed events missing from the local projection. Exact retries return the original witness receipt; event-ID reuse with different bytes is rejected. A local projection failure after witness commit is reported as pending and recovered on retry.

Twelve new integration tests pass on exact branch HEAD `789f0bef276dec2a47333930e730241606643bf0`: push 49736642461/job 153215212743 (823 total) SUCCESS; NCGS PR 49736649409 (851 total) SUCCESS; GigaChat validation 49736649291 (851 total) SUCCESS with two skipped tests and analyze skipped.

The event-authority callback and external checkpoint are injected interfaces; tests use synthetic fixtures. The two SQLite files share host and administrative control. Independent witness custody, authenticated receipts, anti-rollback root custody, cross-host consensus, hardware durability and production integration remain NOT VERIFIED. T-324 PARTIAL; F-030/F-017/F-018 OPEN; AC-016 NOT EXECUTED end-to-end. No Documents source change or NCGS acceptance closure.


HRA-036 / E-130 register synchronization commit `845222b4be65f1af643ba92bbe1444596cd84c73` passed exact-head push CI 49737118427 (823), NCGS PR CI 49737126322 (851), and GigaChat validation 49737126265 (851; two skipped; analyze skipped). Code/test evidence remains tied to `789f0bef276dec2a47333930e730241606643bf0`.

## HRA-037 — T-326 semantic revision-diff and migration-evidence candidate (2026-12-16)

Added an EAX-only candidate oracle/schema that binds exact before/after source bytes and changed numbered sections to a declared semantic impact class. It requires exact section coverage and hashes, fails closed on UNKNOWN impact, derives MAJOR/MINOR/PATCH consistently with §§13.1/14.1, checks version increments and requires the relevant migration, consumer, regression, compatibility, Owner-approval or no-semantic-change review references. Twenty-four tests pass on implementation/test HEAD `214efd908d5897e14545d802739d223f8c42e7ee`; one test verifies the exact Git blob SHA of the current Rev0.3.2 canonical source snapshot and parses §§13.1, 14.1 and 24.6.

CI: push 49739027996/job 153223000228 (847) SUCCESS; NCGS PR 49739034564/job 153223019428 (875) SUCCESS; GigaChat 49739034354/job 153223018908 (875) SUCCESS, 2 skipped, analyze skipped.

The semantic class is not inferred; it is declared by a reviewer/Owner and only consistency is validated. The oracle does not authenticate or resolve evidence references. Documents main has no predecessor NCGS revision, so no real historical diff or migration was verified. T-326 PARTIAL; F-029 OPEN; T-315 PARTIAL. No canonical source changes or NCGS acceptance closure.

## HRA-038 — T-323 review-record / signed-attestation cross-binding (2026-12-16)

The EAX-only binding oracle resolves each `reviewer_attestation_ref` through an injected resolver, strictly parses the attestation, binds it to an assigned reviewer and exact contract_id/contract_revision/spec_hash, requires the configured review scope and ATTESTED decision, and requires exact coverage of the review record plus its declared scope artifacts. It computes a deterministic SHA-256(JCS) digest of the review-record snapshot excluding only the reference list to avoid a circular reference, then invokes the existing T-322 Ed25519 verifier against a digest-pinned reviewer registry.

Twenty-two new regression tests pass on exact implementation/test HEAD `1d03df5d6b707bb68ad90423b0d7f9a837f99754`. Push 49797871164/job 153421989897: 869 tests SUCCESS; NCGS PR 49797880385/job 153422020368: 897 tests SUCCESS, PR head exact; GigaChat validation 49797880423/job 153422020821: 897 tests SUCCESS, 2 skipped, analyze SKIPPED. Initial fixture-only failure on 1f1d839d was preserved and corrected by recomputing/re-signing the fixture; no assertions were weakened.

T-323 remains PARTIAL; F-033 and F-028 remain OPEN. The resolver and trusted registry digest are injected; real registry trust-root custody, authenticated identity/key lifecycle, production external records, canonical lifecycle metadata/event chain, durable review-record persistence and independent Auditor verification remain NOT VERIFIED. No Documents normative source or schema changed; no NCGS acceptance criterion closed.


## HRA-039 — Signed owner approval-decision cross-binding candidate (2026-12-16)

The EAX-only verifier adds a separate owner-approval Ed25519 domain, strict exact-byte decision parsing, schema validation with date-time format checks, a candidate trusted-owner key registry pinned by SHA-256(JCS), owner identity and authority-reference binding, allowed approval-scope/requirement checks, owner/key validity and revocation checks, cryptographic verification using the existing Node.js Ed25519 primitive, and exact decision-to-approval-event binding through the existing T-322 oracle. The owner-approval profile is deliberately separate from the human-review attestation profile; the two registries and signature domains are not interchangeable.

Fourteen new regression tests pass on exact implementation/test HEAD `11f39385835428f8174a488153ee443ff46ab6ae`: push 49801860190/job 153435819081 (883 tests) SUCCESS; NCGS PR 49801868946/job 153435849164 (911 tests) SUCCESS, PR head exact, merge checkout `c6c3eca2e5c4d6b3a1691d6fb4b1b1f69ab14386`; GigaChat validation 49801868991/job 153435850013 (911 tests) SUCCESS, analyze SKIPPED.

F-011 remains OPEN; T-329 PARTIAL. Expected owner-registry digest is injected; no real Owner trust-root custody, authenticated identity proofing, key enrollment/rotation/revocation history, hardware custody or Owner approval of the candidate Ed25519 policy exists. The source contract does not explicitly mandate Ed25519 for owner approvals. No Documents normative source/schema change, approval record, lifecycle event, activation or Owner acceptance was made.


## HRA-039 register synchronization verification — EAX commit e0a75b9c28116f1a4063da88a6ad254588eb9398

The HRA-039 report, Findings Register, Master Test Register, Evidence Register, Change Ledger, Master Research, Document Sync and Audit Handoff were committed together at EAX research branch HEAD `e0a75b9c28116f1a4063da88a6ad254588eb9398`, parent implementation/test HEAD `11f39385835428f8174a488153ee443ff46ab6ae`. Read-back confirmed all eight files contain the HRA-039 update.
- Push run [49802524165](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802524165), job `153438125320`: SUCCESS; 883 tests; checked-out SHA exactly equals sync commit.
- NCGS PR run [49802535467](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535467), job `153438163077`: SUCCESS; 911 tests; PR head equals sync commit. Merge checkout `c54fe8cee415ad2e98c87bdfe7bbbf2c01d26e7d`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + sync commit; PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat PR validation [49802535477](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535477): SUCCESS; 911 tests; analyze SKIPPED.

This verifies the synchronized register/report snapshot, not normative NCGS acceptance. F-011 remains OPEN; T-329 PARTIAL; no Owner approval, independent closure or Documents source change.


## HRA-039 follow-up — malformed owner-registry fail-closed correction (2026-12-16)

The verifier now returns decision/registry schema errors before owner/key semantic iteration. This prevents schema-invalid structures (for example a non-string owner_id) from reaching set operations and raising uncaught exceptions. Added one negative regression. Latest implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f`; 15 new tests pass. Push 49803268110 (884) SUCCESS; NCGS PR 49803282300 (912) SUCCESS; GigaChat validation 49803281814 (912) SUCCESS, analyze SKIPPED. This improves EAX candidate robustness only; trust-root custody and Owner policy remain unresolved.


HRA-039 final synchronization: implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f` (15 tests; push 49803268110 / 884 SUCCESS; NCGS PR 49803282300 / 912 SUCCESS; GigaChat 49803281814 / 912 SUCCESS, analyze SKIPPED). Final register/report sync commit `2eb2a56ec912b8d799936e89f08e3dc980e053bb`: push 49803715092 / 884 SUCCESS; NCGS PR 49803727540 / 912 SUCCESS; GigaChat 49803727699 / 912 SUCCESS, analyze SKIPPED. All final run heads and PR head were checked against the exact commit.


## HRA-040 — Protected governance actor-role enforcement gap (2026-12-25)

A bounded static review compared canonical NCGS §24.8 with the EAX actor-separation candidate and tests. The canonical source at Documents commit ecbdbd8784aa63882b3ae900c39596fce8a330b3, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d, prohibits AI/automation from creating, modifying or signing human approval, attestation, delegation and transition records (lines 768–778). EAX oracle blob 1702e1bdd5cffe337e8e3c293d3a7683e40343b3 blocks AI/MIXED authoring for protected kinds, but its AUTOMATION author branch permits the operation when an optional policy object exists (lines 121–122). Its event_creator and cryptographic_signer branches bind identity/digest but do not restrict AI/AUTOMATION actor types (lines 123–147). Tests blob 1bbe9c01953efb62769264ff0bf436e1ba041f7e checks AI author rejection but tests AUTOMATION only on a PATCH and omits protected event_creator/signer negative cases (lines 164–182).

Disposition: OBSERVED EAX CANDIDATE COVERAGE GAP; runtime counterexample NOT EXECUTED; no canonical NCGS defect established. NCGS-F-034 remains OPEN / UNDERSPECIFIED; T-325 remains PARTIAL. See docs/ncgs/reports/NCGS_HRA_040_PROTECTED_GOVERNANCE_ACTOR_ROLE_ENFORCEMENT.md. Proposed T-330 is NOT EXECUTED; no NCGS acceptance criterion closed.


## HRA-040-CORR-001 — correction to automation interpretation (2026-12-25)

Correction: canonical NCGS §24.8 line 770 prohibits AI from creating, modifying or signing human approval, attestation, delegation and transition records. It does not expressly extend that same prohibition to AUTOMATION. Line 778 separately restricts delegation of specified Owner actions to AI/automation. The original HRA-040/E-134/CHG-074 wording that combined both actors was too broad. AI event_creator and AI cryptographic_signer remain uncovered by the EAX candidate's explicit role checks and existing negative tests. Automation record-author/event-creator/signer authority is UNKNOWN / UNDERSPECIFIED pending Owner policy; persistence_writer must remain a distinct role. See docs/ncgs/reports/NCGS_HRA_040_CORRECTION_001.md. T-330's broad matrix is superseded; T-331 is the narrowed AI-only test proposal. No test run or AC closure.
