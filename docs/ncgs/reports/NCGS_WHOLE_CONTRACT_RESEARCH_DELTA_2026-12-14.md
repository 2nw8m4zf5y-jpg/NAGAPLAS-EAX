# NCGS Whole-Contract Research Delta — 2026-12-14

Status: RESEARCH FINDINGS RECORDED / NORMATIVE DOCUMENTS NOT MODIFIED / OWNER DECISIONS OPEN

## 1. Provenance and scope

- Normative source repository: `2nw8m4zf5y-jpg/Documents`.
- Source branch: `contracts/120-functions-and-ai-copilot-20261213`.
- Source branch HEAD inspected: `3250d017b83ae67d3f2e97bdfa0fb4641f070054`.
- NCGS contract file: `contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- EAX research branch before this delta: `research/ncgs-governance-audit-20261213` at `476ae70f751918f69868f269fd087a02615d05eb`.
- Documents PR #4 and EAX PR #96 are OPEN and UNMERGED at inspection time.
- The EAX research branch is evidence and candidate work only. This delta does not amend the normative contract, approve a candidate schema, or satisfy an acceptance criterion.

## 2. Cross-schema empty-string scan

A machine-assisted traversal of all seven Documents source schemas identified **52 required string properties** for which the schema does not declare `minLength`, `pattern`, or `format`. Presence in a JSON object therefore does not guarantee a non-empty or syntactically meaningful value.

Affected groups include:

- **baseline-manifest:** `manifest_id`, `generator_version`, `contracts[].contract_id`, `contracts[].revision`.
- **contract-record:** AI `provider` / `model_version`, tool-call IDs and names, relation IDs/endpoints, `target_revision`, `rationale`, `owner`.
- **transition-event:** `event_id`, `contract_id`, `contract_revision`, `actor_id`.
- **delegation:** delegation ID, principal/delegate IDs, scope contract ID, issuer, approval reference, signature key ID/value.
- **evidence-bundle:** evidence/contract/requirement/actor IDs, repository, command, stdout/stderr references, environment, artifact ID/URI/media type.
- **human-review-attestation:** attestation/reviewer/contract IDs, review scope, checklist IDs/notes, authenticated identity reference, signature key ID/value.
- **revocation-record:** revocation ID, target ID, reason, issuer.

This is a schema-level false-acceptance surface, not proof that every field is exploitable in production. Existing EAX candidate oracles cover some narrow semantics, but coverage is uneven. For example, the delegation oracle checks interval semantics; the evidence-authorship oracle does not establish that source and artifact references resolve. No unified production validator enforcing all cross-record and semantic constraints was established.

**Required next proof:** map each field to an explicit non-empty lexical rule, reject whitespace-only identifiers/references where appropriate, define URI and identifier formats, and connect schema validation to semantic and cross-record validation with negative vectors.

## 3. Additional cross-section and oracle findings

### 3.1 Lifecycle oracle can self-validate spec_hash when expected identity is omitted

In `.github/scripts/ncgs_lifecycle_oracle.py`, the comparison uses `context.get("current_spec_hash", event.get("spec_hash"))`. When the caller omits `current_spec_hash`, the event supplies its own comparison value. The comparison can therefore become a self-comparison.

The FULL test fixture in `test_ncgs_lifecycle_oracle.py` omits `current_spec_hash`; the matrix test uses a synthetic hash and does not bind it to the actual contract source. `verify_event_chain()` checks internal consistency across a chain but does not receive the expected external contract identity. INITIALIZE and TRANSITION_REJECTED are excluded from the hash comparison.

**Correction criterion:** require externally supplied expected `contract_id`, revision and `spec_hash`; missing expected identity must fail closed; validate every event type; add negative tests for absent and incorrect expected identity. This is an EAX research-oracle defect, not evidence that a production service accepted an invalid event.

### 3.2 Lifecycle event schema does not bind guard execution to typed evidence

The contract requires decision/evidence references, but the closed transition-event schema exposes only a limited set of references (owner decision, review attestation, SLA and escalation target). It lacks typed references for such guard evidence as activation baseline, withdrawal impact, supersession successor/migration, deprecation notice/migration/sunset, and review assignment/scope/finding.

The EAX oracle represents some of these requirements as context booleans (for example `baseline_manifest_valid`, `impact_recorded`, `migrations_recorded`, `notice_recorded`, `graph_checks_passed`). A boolean does not itself bind an immutable proof object.

**Correction criterion:** each evidence-bearing guard must resolve a typed evidence reference with verifiable content identity, or a formally specified external evidence registry.

### 3.3 General review-record model is absent

The contract describes reviewer identities, assignments, outcomes, findings, decisions, scope and SLA, but the seven source schemas contain no general review-record schema. The human-review-attestation schema is a separate AI-evidence attestation mechanism and does not substitute for the general review protocol. The contract-record and transition-event schemas do not provide the required assignment/scope/finding linkage.

### 3.4 Revision provenance omits change classification

The contract requires each revision to identify its predecessor and change classification. The current contract text identifies predecessor revision/blob, but the change classification is not recorded. The closed contract-record schema has no predecessor/change-classification fields; the baseline schema does not define them either. A normative machine location for this mandatory datum is missing.

### 3.5 Legacy revision labels lack a migration mapping

The contract requires MAJOR.MINOR.PATCH, and the contract-record schema enforces that form. Existing registered contracts retain labels such as ADR-006 Rev2.1/Rev2.6/Rev2.7 and SEC-001 Rev0.4/Rev0.5. The contract does not define how original labels map to normalized SemVer metadata. Silent renaming is not acceptable; an explicit provenance-preserving migration policy is required.

### 3.6 Per-revision metadata and event-chain paths are underspecified

The contract refers to a sibling `<CONTRACT-ID>.meta.json`, per-revision sidecars, baseline transition heads and an events directory, while the metadata record represents one revision and the EAX chain oracle expects one contract/revision/spec identity per chain. The path/key for each revision, genesis/event placement and predecessor-to-successor chain relation are not defined. Classification: UNDERSPECIFIED, not permission to invent a layout.

### 3.7 Baseline manifest schema underconstrains required data — corrected against current source blob

A fresh exact read of `docs/ncgs/source/schemas/baseline-manifest.schema.json` (blob `f19c3ffe5fae4bd863fd6937404e2f10a9a5d675`) corrects two inaccurate statements in the first draft of this report:

- `manifest_sha256` **does** enforce a 64-character lowercase hexadecimal pattern.
- `graph_status` is constrained by an enum (`VALID|BLOCKED|INCOMPLETE`), so it does **not** accept arbitrary JSON values; its schema omits an explicit `type`, but the enum still restricts valid values.

The following gaps are directly reproduced by the new source-schema counterexample test: `unresolved_conflicts` has no `uniqueItems`; `contracts[].transition_head` has no hash pattern; `contracts[].revision` has no SemVer pattern; and no uniqueness constraint applies to the `(contract_id, revision)` pair. The `contracts[].items` object remains open because `additionalProperties` is omitted. Root repository/branch/commit and test/evidence-baseline identity are not declared as typed root properties; nested extension fields are technically possible but are not typed or required. Ordering and `manifest_id` derivation remain unspecified.

The test is a characterization probe, not a normative amendment.

### 3.8 Relation schema retains false-acceptance and semantic ambiguity

The source relation item lacks source/target requirement IDs and exit condition. Relation IDs, target IDs/revisions, rationale and owner do not have non-whitespace constraints; target revision lacks SemVer validation. EAX strict/namespaced candidates cover some gaps but remain non-normative. Dependency-type optionality, reciprocity, relation direction and machine semantics of statuses remain unresolved.

### 3.9 Actor versus writer authority is ambiguous

The contract prohibits AI/automation from creating, modifying or signing transition records, while the event schema permits AI/AUTOMATION actor types and the oracle only explicitly requires HUMAN for approval. A candidate model allows AI/automation to persist a separately authenticated owner decision. The model must distinguish action initiator, owner-decision author, technical writer and event signer. The candidate must not be promoted without resolving the apparent conflict with the normative prohibition.

### 3.10 Verification-state vocabulary is inconsistent

The contract's verification-state list omits UNVERIFIED and BLOCKED, while the contract-record schema permits both and the revocation clause requires UNVERIFIED when no sufficient evidence remains. The vocabulary must distinguish verification state from evidence state and define BLOCKED explicitly.

## 4. Corrections to prior audit statements

1. **Candidate F-026 wording corrected (not an official finding ID):** the baseline root object is closed, but `contracts[].items` is open because `additionalProperties` is not set there. Repository/commit/test-baseline fields can technically be nested, but their type and requiredness are not specified. This is a model/validation gap, not an absolute impossibility.
2. **Candidate F-025 rationale corrected (not an official finding ID):** the English-only clause alone does not classify every schema as normative. The connection to normative enforcement follows from the schema-enforcement and normative-artifact hashing clauses; explicit classification of each schema is still missing. F-025 remains UNDERSPECIFIED.
3. **F-001…F-005 are present** in the opening Findings Register table; the later heading sequence starting at F-006 was not evidence that they were missing.
4. **Contract-record revision SemVer is already constrained.** The gaps are in relation `target_revision` and baseline `contracts[].revision`, not the primary contract-record revision field.
5. The exact count of nested data-object schemas is **11 open and 2 closed**. Earlier larger counts included conditional/union fragments rather than data-object schemas.

## 5. Existing state and non-claims

- MTR: 277 unique rows, IDs spanning T-001…T-309; T-081…T-091 and T-107…T-126 remain UNKNOWN. MTR is DRAFT / NOT FROZEN. CHG-044 T-294..T-302, CHG-045 T-303 and CHG-046 T-304..T-309 have exact-head EAX CI evidence.
- Documents inventory: 35 paths; no metadata sidecars, lifecycle event records/catalogue, generated baseline instance or pilot validation artifacts were found.
- NCGS-AC-001…AC-022 remain NOT EXECUTED end-to-end.
- F-019…F-024 have EAX candidate/oracle evidence only; AC-019/020/021 remain NOT SATISFIED end-to-end.
- F-013 remains OPEN / UNDERSPECIFIED because provisional pilot baseline and bootstrap sequencing are unresolved.
- Historical EAX baseline CI at HEAD `476ae70f751918f69868f269fd087a02615d05eb`: push run 49271218395 SUCCESS (557 tests); NCGS PR run 49271227290 SUCCESS (585 tests); GigaChat validation 49271227294 SUCCESS (585 tests; analyze skipped).
- CHG-044 / lifecycle oracle correction exact test HEAD `6bb6a3e30485caf2cfc797bef0ba102fe70b291c`: push 49324597877 SUCCESS (567 tests); PR 49324616610 SUCCESS (595 tests); GigaChat 49324616561 SUCCESS (595 tests; analyze skipped).
- CHG-045 source snapshot integrity exact test HEAD `33e63d3c3313e9bac900fc7c7c8b6e3e90e2805e`: push 49325545041 SUCCESS (570 tests); PR 49325573846 SUCCESS (598 tests); GigaChat 49325573947 SUCCESS (598 tests; analyze skipped).
- CHG-046 cross-section tests exact HEAD `f6a0a664cb9ef6148125b8b47e21f8f62270377d`: push 49326245677/job 151782739827 SUCCESS (576 tests); PR 49326266284/job 151782816805 SUCCESS (604 tests); GigaChat 49326266240/job 151782816523 SUCCESS (604 tests; analyze skipped). PR merge checkout `637b5da2c5ecdba5e9dfddacb46eeba93ff0ec95`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. These results validate configured EAX suites only and do not close NCGS acceptance.
- Documents PR #4 and EAX PR #96 were both OPEN / UNMERGED when checked.

## 6. Disposition

This delta records cross-contract findings and corrections in EAX research only. No Documents contract, source schema, normative registry or protected branch was changed. No new official finding ID, acceptance PASS, owner decision, implementation authorization or production-conformance claim is assigned by this report.

Next research focus: continue whole-contract test coverage across deterministic baseline derivation, revision-specific metadata/event-chain addressing, graph closure, delegation/revocation temporal semantics, evidence resolvability and end-to-end AC traceability. T-294..T-309 are now represented by exact-head EAX CI evidence; characterization PASS is not normative conformance.


## 8. Exact-head test execution and corrections — 2026-12-14

The new EAX tests now run on exact HEAD `6bb6a3e30485caf2cfc797bef0ba102fe70b291c`:

- Push run 49324597877 / job 151776891701: **567 tests, SUCCESS**, 7.719 seconds.
- NCGS PR run 49324616610 / job 151776960048: **595 tests, SUCCESS**, 7.706 seconds. Checkout `e8407bbbd4680810ffcf0e2fa1f391f6d2ea5364`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` and branch HEAD `6bb6a3e...`.
- GigaChat PR validation 49324616561 / job 151776958905: **595 tests, SUCCESS**, 5.739 seconds; analyze job skipped.

The initial commit `228e6f9c61e499f6b1c915b66024e78e56fec33b` failed all three test jobs because of an unexpected indentation in the lifecycle test module (E-094). The syntax correction at `f5ba2c6cdd57dd71bfdab5074cb30ba1849a4c55` passed push/PR/GigaChat; a subsequent commit `6bb6a3e...` removed the self-comparison fallback and added fail-closed external identity checks. All failed attempts remain recorded.

T-294..T-300 demonstrate source-schema false accepts: empty required strings, incomplete evidence references, duplicate baseline conflicts/contract revisions, unvalidated nested transition hash and revision, relation whitespace/target revision, delegation identity/scope/signature, human attestation fields and revocation references. These PASS only as counterexample reproduction, not normative conformance. T-301/T-302 pass as EAX oracle regression checks: every event kind requires external contract ID, revision and spec hash; missing identity and mismatches are rejected, including INITIALIZE and TRANSITION_REJECTED.

**Baseline correction:** the initial delta incorrectly claimed that `manifest_sha256` lacked a SHA-256 pattern and that `graph_status` accepted arbitrary values. Exact current source shows a lowercase 64-hex pattern and enum `VALID|BLOCKED|INCOMPLETE`; those two claims are withdrawn. Remaining gaps are duplicate `unresolved_conflicts`, duplicate contract/revision pairs, non-SemVer `contracts[].revision` and unconstrained `contracts[].transition_head`.

**Finding-ID correction:** references to official F-025/F-026 in the first delta were erroneous. The official Findings Register at that point ended at F-024. No F-025 or F-026 is assigned by this tranche.

Documents push/PR CI on exact source HEAD `3250d017...` passed 13 tests (runs 49148371499 and 49148376907). EAX research tests do not alter Documents source/schema. MTR remains DRAFT / NOT FROZEN; no NCGS AC is closed.


## 9. Cross-section test tranche — exact-head evidence E-096

Six additional EAX tests now characterize the following source-text/schema gaps on exact HEAD `f6a0a664cb9ef6148125b8b47e21f8f62270377d`:

- **Owner decision linkage:** source event schema accepts `reject`, `withdraw`, `reopen_for_revision` and `reinstate` without `owner_decision_ref`.
- **Typed guard evidence:** no event properties bind several contract-mandated guard artifacts (baseline manifest, withdrawal impact, successor/migration, deprecation notice, review assignment/scope/finding).
- **General review record:** the contract requires a review record distinguishing findings, recommendations, owner decisions and verified corrections, but no general review-record schema exists among the seven source schemas. Human-review-attestation is not a substitute for the general review model.
- **Revision provenance:** the contract requires predecessor and change classification for a new revision, but neither contract-record nor baseline contract-item schema contains corresponding properties.
- **Verification vocabulary:** §8.2 omits `UNVERIFIED` and `BLOCKED` from its verification list, while `contract-record.verification_state` allows both.
- **Actor/writer/signer:** event schema allows actor_type AI/AUTOMATION, while §24.8 prohibits AI from creating/modifying/signing transition records. This remains UNDERSPECIFIED because actor_type may identify the initiator rather than the technical record writer/signer; the test does not infer equivalence.

Exact-head CI:
- Push run 49326245677/job 151782739827: 576 tests SUCCESS.
- NCGS PR run 49326266284/job 151782816805: 604 tests SUCCESS; merge checkout `637b5da2c5ecdba5e9dfddacb46eeba93ff0ec95`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49326266240/job 151782816523: 604 tests SUCCESS; analyze skipped.

All six tests are characterization checks. Their PASS status means the gaps/ambiguities were reproduced, not that the source contract conforms. No normative Documents artifact changed and no NCGS acceptance criterion is closed.


## 10. Synchronized-head verification — E-097

After CHG-046 findings, MTR, change ledger, document sync and handoff updates, the full EAX suite passed again on synchronized HEAD `a4099176edd15bd2811b1bd9eb9e725a5777261d`:

- Push run 49326629400/job 151784143494: 576 tests SUCCESS.
- NCGS PR run 49326637934/job 151784169787: 604 tests SUCCESS; merge checkout `aa69dcde9a0b0b2e36cf44d9cdd00302b37b22ea`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49326637907/job 151784169632: 604 tests SUCCESS; analyze skipped.

This confirms the synchronized research artifacts and all current tests coexist on one exact verified head. It does not convert counterexample reproduction into conformance, resolve the actor/writer ambiguity, alter normative Documents, or close NCGS acceptance criteria.


## 11. Final synchronized-head verification — E-098

After the final research report/evidence synchronization at `1f6c3924ec946476539389e69fcecc7b04f79a80`, the complete EAX suite passed again:

- Push run 49327121837/job 151785896539: 576 tests SUCCESS.
- NCGS PR run 49327138476/job 151785954366: 604 tests SUCCESS; merge checkout `8bed39ce6b173d1edfbce9486b01a1d2c189d62f`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49327138410/job 151785954850: 604 tests SUCCESS; analyze skipped.

This confirms the final synchronized register/report state and all current tests on one exact branch head. The evidence remains research-only: counterexample tests do not establish conformance; the actor/writer issue remains UNDERSPECIFIED; no normative Documents artifact changed; no NCGS acceptance criterion closed.


## 12. Final synchronized-head verification — E-099

After the final register/report synchronization at `bd10c4536b81ea18a2363da043e740f04c74d951`, the full EAX suite passed again:

- Push run 49327501269/job 151787254582: 576 tests SUCCESS; checkout exact HEAD bd10c453...
- NCGS PR run 49327518051/job 151787318613: 604 tests SUCCESS; merge checkout `6b65f00ff5bad662d0dba25c32e09bc640e75d62`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49327518042/job 151787318527: 604 tests SUCCESS; analyze skipped.

This confirms the complete current suite on the exact research head after all previous report/evidence commits. Results remain research-only: counterexamples do not establish conformance; actor/writer remains UNDERSPECIFIED; no normative Documents artifact changed; no NCGS acceptance criterion closed.


## 13. Final research-head verification — E-100

The complete EAX suite passed on final research HEAD `f67432892897ef61d76a2454080d338bc3cc6275`:

- Push run 49328028330/job 151789137607: 576 tests SUCCESS; checkout exact HEAD f674328...
- NCGS PR run 49328046450/job 151789202627: 604 tests SUCCESS; merge checkout `2227c27e05bc843fc78fb4f50087c16ec1f536ab`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49328046424/job 151789201601: 604 tests SUCCESS; analyze skipped.

This confirms the final synchronized research/evidence package and current test suite on one exact head. Counterexample tests do not establish conformance; actor/writer remains UNDERSPECIFIED; no normative Documents artifact changed; no NCGS acceptance criterion closed.


## 14. Exact final-branch verification — E-101

The complete EAX suite passed on exact branch HEAD `3a35a6fd5d8ac8af532bc8b35e5529e951b46f96`:

- Push run 49328388420/job 151790437216: 576 tests SUCCESS; checkout exact HEAD 3a35a6...
- NCGS PR run 49328409058/job 151790511420: 604 tests SUCCESS; merge checkout `0e52fa2d6415b51cce25897cd7c8b9e2cfec0bbc`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49328408644/job 151790510133: 604 tests SUCCESS; analyze skipped.

This confirms the complete current suite on the exact branch head containing the synchronized research package. Counterexample tests do not establish conformance; actor/writer remains UNDERSPECIFIED; no normative Documents artifact changed; no NCGS acceptance criterion closed.


## 15. Final exact synchronized-head CI — E-102

The complete EAX suite passed on exact branch HEAD `dbf660753608fdfbbef05136150932c2515370c4`:

- Push run 49328872319/job 151792199015: 576 tests SUCCESS; checkout exact HEAD dbf660...
- NCGS PR run 49328893236/job 151792273696: 604 tests SUCCESS; merge checkout `dd26d2bc6c3765128559e9e0fcc8d4e8ca6468bc`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49328893232/job 151792274215: 604 tests SUCCESS; analyze skipped.

This confirms the complete current suite on the exact branch head containing the synchronized research package. Counterexample tests do not establish conformance; actor/writer remains UNDERSPECIFIED; no normative Documents artifact changed; no NCGS acceptance criterion closed.


## 16. Final branch-head verification — E-103

The complete EAX suite passed on exact branch HEAD `ab910d438c12f0cf5138401bb52b0098cbd7d7d1`:

- Push run 49329278940/job 151793624259: 576 tests SUCCESS; checkout exact HEAD ab910...
- NCGS PR run 49329300199/job 151793699536: 604 tests SUCCESS; merge checkout `919db4a48b43dd27051f44d460b45645efc9cca7`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49329300109/job 151793700545: 604 tests SUCCESS; analyze skipped.

This confirms the complete current suite on the exact branch head containing the synchronized research package. Counterexample tests do not establish conformance; actor/writer remains UNDERSPECIFIED; no normative Documents artifact changed; no NCGS acceptance criterion closed.


## 17. Owner-decision JSON duplicate-property parser defect — NCGS-F-025

### Source and contract check

Rev0.3.2 §24.4 requires duplicate-key rejection for JCS metadata/event hash inputs. The EAX owner-decision and approval-binding research verifiers parse immutable decision JSON bytes, compare the parsed value with a separately supplied decision object, and bind the event to the SHA-256 of the exact stored bytes. The source verifier code used Python's ordinary `json.loads`, which silently resolves duplicate properties by keeping the last value.

### Reproduction

The new fixtures prepend a duplicate `decision_id` property to the decision JSON bytes while preserving the original later `decision_id` value. The separately supplied decision object therefore equals the last-value-wins parsed result. The event's `owner_decision_sha256` is recomputed over the exact ambiguous bytes, so the prior implementation had no remaining mismatch to detect. This isolates parser ambiguity rather than a stale digest or object mismatch.

### Correction and tests

Both `ncgs_owner_decision_oracle.py` and `ncgs_approval_binding_oracle.py` now use strict object-pairs parsing and reject repeated property names. Duplicate/invalid decision JSON returns `DECISION_BYTES_INVALID_JSON`. Added NCGS-T-310 and T-311 to test both code paths. The correction is confined to EAX research code and tests.

### Exact CI evidence — E-104

- Code HEAD: `456a0727a1a89e118f95bdfd862d26d7c534d85e`.
- Push run 49357914211/job 151896712063: 578 tests SUCCESS; exact checkout at code HEAD.
- PR run 49357928236/job 151896752707: 606 tests SUCCESS; merge checkout `1ea909f67c1effb4ee97b76de5c4c358819f3c0c`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` and branch HEAD.
- GigaChat run 49357928218/job 151896750143: 606 tests SUCCESS; analyze skipped.
- Both new test methods appear as `ok` in all three logs.

### Limits

This establishes and corrects an EAX research-verifier defect. It does not prove that the normative decision schema itself violates a direct duplicate-key requirement, that a production lifecycle service accepted an ambiguous artifact, or that signature cryptography, authority resolution, trusted identity, durable event storage or end-to-end NCGS-AC-016 is verified. Documents source HEAD remains `3250d017b83ae67d3f2e97bdfa0fb4641f070054`; no normative Documents artifact changed. No NCGS acceptance criterion is closed.


## 18. Final synchronized-head verification — E-105

After the NCGS-F-025 correction and synchronization of all research registers, handoff and this report, exact EAX HEAD `7a3d4f9ebac8fa6de1c98a5bb268c6d4d79bbf4e` passed the complete configured suite:

- Push run 49358514915/job 151898837237: 578 tests SUCCESS; exact checkout at synchronized HEAD.
- NCGS PR run 49358527082/job 151898885224: 606 tests SUCCESS; merge checkout `eade6624d14121a3edd21ed7f29166337bf51cfa`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49358527093/job 151898885715: 606 tests SUCCESS; analyze skipped.
- Both T-310 and T-311 duplicate-key regressions are visible as passing in all three logs.

This confirms the synchronized EAX research package and unchanged test/code state on the exact branch head. It does not establish production verification, owner approval or NCGS acceptance-criterion closure. Documents source remains `3250d017b83ae67d3f2e97bdfa0fb4641f070054`; no normative Documents file/schema changed.

## Historical finding-ID clarification for the initial scan

The earlier §4 statements that no F-025/F-026 IDs were assigned describe only the initial scan snapshot. NCGS-F-025 was formally assigned later in §17. The provisional F-026 wording in the initial draft was explicitly non-official; the official F-026 in this continuation is the §24.6 baseline-provenance source-schema gap. The historical notes are retained and time-bounded; no finding or evidence is silently renamed.

## 19. Deterministic baseline and bootstrap approval binding — HRA-025

The source §24.6 requires repository/branch/tag/commit identity, source artifact identities, approved exceptions/conflicts and test-evidence baseline. The source baseline schema does not encode the provenance object. EAX candidate adds deterministic registry projection, RFC 8785/JCS digest, strict duplicate-key/non-finite parsing and provenance shape. T-312 (34 tests) passes on synthetic fixtures. F-026 remains open because the candidate does not resolve every path/ref against actual GitHub bytes.

The initial-bootstrap candidate was found to accept Rev0.3.2 and to omit cross-record equality between approval spec_hash and the corresponding registry row. Source §24.10 limits the one-time bootstrap exception to NAGAPLAS-CGF-001 Rev0.2.0. EAX candidate now constrains contract ID/revision, requires exactly one matching APPROVED registry row, compares spec_hash and requires a non-null SHA-256 transition head. The older approval-binding fixture was corrected to Rev0.2.0. T-312 passes; F-027 is corrected in EAX only. Actual approval/event artifact resolution and real baseline generation remain NOT EXECUTED.

## 20. Typed lifecycle evidence and conditional guards — HRA-025

The typed-evidence candidate resolves exact immutable bytes, checks record_type, contract_id, contract_revision, spec_hash, duplicate reference IDs, duplicate JSON properties, non-finite JSON and event-field-to-reference binding.

The first version only evaluated unconditional required_kinds_by_event. The candidate now evaluates explicit conditional policy for AI/MIXED approval and selected withdrawal states. Missing conditional policy, missing author_type context and invalid author_type fail closed. The caller-supplied guard_context is not authenticated by this oracle and author_type is never inferred from event actor_type. T-313 (17 core tests) and T-319 (9 conditional tests) pass. F-032 is partially corrected in EAX only.

## 21. Reviewer authority — HRA-025

The candidate reviewer registry checks reviewer membership, authenticated identity reference, scope, validity interval, revocation, authorized signing key and reviewer/author independence. Whitespace-only reviewer IDs, identity refs, scopes and key IDs are rejected. T-314 (19 tests) passes.

The candidate does not verify signature cryptography, trusted-key custody/rotation or a complete general review-record lifecycle. A reviewer registry entry is not a review record. T-322/T-323 remain NOT EXECUTED. F-028 is corrected in EAX candidate; F-033 remains open.

## 22. Revision lineage — HRA-025

The candidate lineage oracle validates SemVer syntax, predecessor existence, one-root lineage, acyclicity and declared change classification. It now fails closed on malformed predecessor/classification types and oversized numeric components. T-315 (18 tests) passes.

The oracle does not derive PATCH/MINOR/MAJOR from semantic diff and does not prove migration compatibility. T-326 NOT EXECUTED. F-029 corrected in EAX candidate.

## 23. Event-store addressing — HRA-025

The event-address candidate binds store identity, contract ID, revision, spec_hash, stream, sequence, event ID/hash and exact raw-byte digest. T-316 (10 tests) passes.

It does not define a canonical URI/path or implement physical storage, append-only durability, crash recovery or concurrency. T-324 NOT EXECUTED. F-030 remains open.

## 24. Transition-head representation conflict — HRA-025

T-318 reproduces a direct candidate inconsistency: the baseline generator requires a SHA-256 transition_head, while the approval-binding oracle compares transition_head to event_id. Source §24.6 and its schema do not define the representation. F-031 remains OPEN / OWNER DECISION REQUIRED. No unilateral interpretation was selected.

## 25. Cross-section residuals — HRA-025

Eight new T-317 tests reproduce remaining source/candidate gaps, including missing general review-record schema, event-address resolution contract, provenance fields and initiator/writer/signer separation. F-033 and F-034 remain open. No source schema or normative contract text was changed.

## 26. Exact-head CI and preserved failures — E-112 / E-113

All failed iterative runs remain in GitHub Actions history and are enumerated in E-112. The final exact EAX code head 20151806bdd0f4f6c3c2eb93ed26cf33f6b35d82 passed push 696 tests, NCGS PR 724 tests and GigaChat validation 724 tests. GigaChat analyze was skipped. PR merge checkout 4ed93a48e8c80c3efe47a89509b76c168e214cf6 has parents main 65627f204275f984e2b133f7a7e912062b7a4a4c plus exact branch head. The 28-test difference between push and PR/GigaChat is due to base-main tests in the merge checkout; results are bound to their own SHAs.

Verdict: HRA-025 is PARTIALLY COMPLETE. Candidate models and tests are verified on the EAX research branch. Source gaps, owner decisions, actual artifact resolution, production persistence, signature verification, review lifecycle, identity-role separation and actual Rev0.2.0/pilot baseline remain open. No NCGS AC is closed. MTR remains DRAFT / NOT FROZEN.

## 27. Documents synchronization completed — E-116

The HRA-025 non-normative audit memo is persisted at Documents path contracts/NCGS/research/NCGS_AUDIT_SYNC_2026-12-14_HRA-025.md, commit 1e97bdd17fc838277fa1d0786ca3ef7811460de3, blob 3b2095e7801859534e553dcbdb446cad3f62194b. Push run 49378877754/job 151971737189 and PR run 49378894880/job 151971803162 each passed 13 tests. Read-back confirmed the exact memo blob. Normative Rev0.3.2 and historical Rev0.2.0 source blobs remain unchanged. Documents PR #4 remains OPEN / DRAFT / UNMERGED; the memo is NON-NORMATIVE and closes no NCGS AC.
