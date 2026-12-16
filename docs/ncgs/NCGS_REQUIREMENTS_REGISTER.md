# NCGS Requirements Register — Audit Tranche 1

This register maps source requirements relevant to the current finite audit tranche. It does not create new normative requirements.

| Source ID / clause | Requirement summary | Source status | Audit status | Evidence / finding |
|---|---|---|---|---|
| Rev0.2 §24.3 | Lifecycle changes follow the explicit transition table; failed transitions do not mutate current state | Normative text in proposal | Transition matrix tested locally; schema gap verified | F-002, F-003; NCGS-E-002..005 |
| Rev0.2 §24.4 | Normative Markdown is immutable with respect to mutable lifecycle/approval state; spec_hash stable across lifecycle transitions | Normative text in proposal | Contradicted by Rev0.3 header and §27 | F-001 |
| Rev0.2 §24.5 | Evidence bundles bind to exact contract revision/spec_hash; revocation preserves history | Normative text in proposal | NOT EXECUTED in this tranche | Future tranche |
| Rev0.2 §24.6 | Baseline manifest deterministic and distinguishes lifecycle states | Normative text in proposal | AC/bootstrap path ambiguous; no generator found | F-004 |
| Rev0.2 §24.8 | AI-authored artifacts require valid provenance and human attestation before approval | Normative text in proposal | Guard negative test on candidate oracle PASS; cryptographic attestation not verified | F-002 boundary |
| NCGS-AC-016 | Lifecycle transitions checked against transition table and append-only event chain | NOT EXECUTED in source | EAX research includes JCS/schema verifier, abstract append model and SQLite transactional prototype; independent checkpoint custody, crash/power-loss recovery, cross-process concurrency, authority and product integration NOT VERIFIED | T-001..T-012; T-136..T-198; F-002/F-003/F-016/F-017/F-018; E-058/E-060/E-061 |
| NCGS-AC-017 | spec_hash, meta_hash and event hashes deterministic across environments | NOT EXECUTED in source | RFC 8785 vectors and Node/Python parity pass in Ubuntu CI; separate OS/runtime conformance NOT EXECUTED | T-013/T-014; T-136..T-143; T-161; E-058 |
| NCGS-AC-018 | Deterministic baseline manifest generated and validated for initial approved contract set | NOT EXECUTED in source | NOT EXECUTED; one-time exception scoped to Rev0.2.0 | F-004 |
| NCGS-AC-019 | Revoked evidence no longer satisfies current requirements; historical records intact | NOT EXECUTED in source | NOT EXECUTED | Future tranche |
| NCGS-AC-020 | Delegations scope/time checked, cryptographically verified and revocable | NOT EXECUTED in source | NOT EXECUTED | Future tranche |
| NCGS-AC-021 | AI artifacts require valid provenance and exact human review attestation before approval | NOT EXECUTED in source | Partial candidate guard only; signature verification NOT EXECUTED | Future tranche |
| NCGS-AC-022 | Two representative pilot contracts pass metadata, graph, lifecycle, evidence and baseline validation | NOT EXECUTED in source | Pre-approval baseline semantics UNDERSPECIFIED | F-004 |


## Holistic traceability extension — HRA-001

| Source clause | Requirement / control | Current observed state | Evidence / finding |
|---|---|---|---|
| §9 item 1; §§24.4, 28.2 | Document-control identity must not require mutable lifecycle/approval fields in normative Markdown | Corrective clarification added in proposed Rev0.3.2 §29.1 | NCGS-F-006; Documents source blob ada083… |
| §24.2 | Every typed relation must identify exact source/target requirement and exit condition | Current relation item schema lacks source_requirement_id, target_requirement_id and exit_condition | NCGS-F-010; EAX holistic schema test |
| §24.4, §27 | Contract revision state is represented by metadata projection and append-only event records | Required metadata sidecar and events path absent from current Documents PR tree | NCGS-F-012; live tree/read checks |
| §28.3 | Owner approval is a separate immutable decision artifact bound to exact revision/spec_hash | No approval-decision schema in the seven-schema package; record model incomplete | NCGS-F-011 |
| All schema date/date-time fields | Declared formats must be asserted by CI | FormatChecker enabled; all 12 declared fields have negative format tests | NCGS-F-008; Documents CI |
| §§19, 24.9 | Acceptance criterion IDs must be unique and contiguous | Table-row parser now checks raw count and unique count separately | NCGS-F-009; Documents CI |
| §24.4, §24.8 | Nested metadata/evidence/attestation objects need an explicit extension policy | 11 nested object schemas currently permit undeclared properties | NCGS-F-007; EAX counterexample tests |

The full requirement-to-acceptance-to-component-to-test-to-oracle-to-evidence chain remains incomplete for most NCGS clauses. This register is expanded research traceability, not a declaration that all requirements are mapped.


| Clause / AC | Required behavior | Current issue | Status |
|---|---|---|---|
| §24.9 AC-018; §24.10 | Deterministic initial baseline manifest with exact revision/approval/event binding | One-time exception is hardcoded to Rev0.2.0; current proposal is Rev0.3.2 | NCGS-F-013 / UNDERSPECIFIED |
| §24.9 AC-022; §24.10 | Two pilot contracts pass metadata, graph, lifecycle, evidence and baseline validation before approval | If baseline validation means final AC-018 manifest, the approval guard is circular; provisional baseline semantics absent | NCGS-F-013 / UNDERSPECIFIED |
| §27 | Static external lifecycle pointer identifies the same revision as the section heading and identity table | Stale Rev0.3.1 heading corrected to Rev0.3.2 and CI marker added | VERIFIED IN PROPOSAL |

| Rev0.3.2 §24.2 | Each typed relation edge identifies stable relation ID, source/target contract and requirement, target revision, owner, rationale and exit condition; only HARD_PREREQUISITE edges form a DAG within a release baseline | Normative text in proposal | Existing metadata schema omits source_requirement_id, target_requirement_id and exit_condition; EAX candidate adds them and graph oracle checks references, exact target revisions, global relation IDs and hard-prerequisite SCCs | NCGS-F-010; HRA-004; candidate schema blob 60a833aa1ea4adaed9272839c542eccde3c0489c; CI pending |

| Rev0.3.2 §24.3 / §28.3 | Approval decision is an external immutable artifact bound to contract_id, exact revision and spec_hash; approval event references it; owner decision and applicable review evidence are required | Normative text | EAX candidate approval-decision schema + event digest binding + semantic oracle; reject-event reference gap separately recorded | NCGS-F-011 / F-014; HRA-005; candidate-only |

| Rev0.3.2 §24.10 | Initial bootstrap manifest includes exact NCGS revision spec_hash, approval record and APPROVED event; only verified ACTIVE contracts enter active_normative_set | Normative text | Candidate bootstrap manifest schema binds decision ref/hash and approved event ref/hash; oracle checks exact contract entry, transition_head and no premature active membership | NCGS-F-011; HRA-005; candidate-only |

| Rev0.3.2 §24.3 / §24.4 / §24.11 | Every contract has a sibling .meta.json record; lifecycle history is append-only event records; adoption includes metadata sidecars, deterministic index, graph/state/evidence validation and pilot baseline | Normative text | Complete Documents tree snapshot has zero .meta.json files, zero lifecycle event records/catalogue, seven schemas only, no generated baseline manifest and no pilot validation artifacts | NCGS-F-012; HRA-006; adoption gate NOT EXECUTED |

| Rev0.3.2 §24.4 / §24.11 | JSON Schema definitions and metadata records are governed by a deterministic, testable validation policy; extension/version policy must not permit silent schema drift | Normative intent; extension rule itself underspecified | Seven schemas contain 11 nested data-object schemas with implicit additionalProperties=true and two already closed; strict and namespaced-extension candidate policies tested | NCGS-F-005 / F-007; HRA-007; owner decision required |

| Rev0.3.2 §24.3 | Owner-authorized transitions approve, reject, reopen_for_revision, withdraw and reinstate bind an immutable owner decision to exact contract/revision/spec_hash | Normative transition table and event provenance | Current event schema requires owner_decision_ref only for approve; candidate owner-decision artifact and event digest binding cover all five transitions | NCGS-F-014 / HRA-008; candidate-only |

| Rev0.3.2 §24.2 / §24.3 | Graph validator detects supersession cycles, required reciprocal links, unresolved normative dependencies and lifecycle impact; blocks activation/release on open blocking conflicts | Normative graph/lifecycle requirements | Candidate graph-governance oracle adds supersession SCC, caller-configured reciprocity, hard-prerequisite readiness/bootstrap, lifecycle impact and fail-closed blocking | NCGS-F-015 / HRA-009; partial candidate coverage |

| Rev0.3.2 §24.2 | Relation edges carry source/target requirement IDs, exact target revision, owner, rationale and exit condition; graph schemas use governed unknown-field/extension policy | Normative text | Integrated strict and namespaced relation schemas combine F-010 fields with F-007 nested-object closure and AI provenance harmonization | NCGS-F-010/F-007; HRA-010; candidate only |

| Rev0.3.2 §24.3 / §24.4 | Every lifecycle event is part of an immutable append-only hash chain; event_hash is SHA-256 of RFC 8785 JCS UTF-8 bytes omitting only event_hash and retaining previous_event_hash | Normative hash and chain rules | Candidate raw-byte event-chain verifier and cross-implementation JCS vector suite added | NCGS-F-016 / AC-016 / AC-017; CI pending; storage integration not verified |


## HRA-018 — execution status clarification

The Master Test Register has been reconciled against exact historical CI evidence. PASS in the MTR means the identified candidate test procedure executed successfully on its recorded research SHA; it does not mean the related NCGS acceptance criterion is satisfied. AC-016 and AC-017 remain NOT EXECUTED end-to-end; AC-018/022 remain NOT EXECUTED pending an owner-selected bootstrap policy and actual pilot/final-manifest execution; AC-019/020/021 remain NOT EXECUTED pending complete evidence-revocation and delegation-lifecycle coverage. See HRA-018 and the per-test limitations in NCGS-MTR-001.


## NCGS-F-019 — §24.8 / AC-021 evidence authorship and attestation

The current source evidence-bundle schema does not fully enforce the normative rule: AI FAIL evidence may omit human attestation, and materially AI-assisted evidence may be represented as HUMAN without author_type or AI provenance. Exact counterexamples are recorded in HRA-019. EAX candidate introduces author_type HUMAN/AI/MIXED and requires provenance plus attestation for AI/MIXED regardless of result; candidate tests pass in E-077. This is a research candidate only. AC-021 remains NOT EXECUTED end-to-end pending authenticated reviewer, signature verification, exact artifact/diff binding and integration.


## NCGS-F-020 — §24.7 / AC-019 revocation impact scope

The current closed revocation schema can represent affected contracts but has no typed fields for affected requirements, decisions or baselines, although §24.7 requires those impacts to be recorded. CE-020-A is recorded in HRA-020. EAX candidate adds all four impact arrays and rejects blank/duplicate identifiers; E-079 preserves the first failed whitespace probe and E-080 verifies the correction. Candidate remains non-normative. AC-019 remains NOT EXECUTED end-to-end because issuer authentication, revocation application, downstream evidence recomputation and persistence are not implemented/verified.


## NCGS-F-021 — §24.8 / AC-020 delegation interval semantics

The current delegation schema accepts individually valid date-time fields even when valid_from is equal to or later than expires_at. HRA-021 records the exact source-schema counterexample. An EAX-only semantic oracle rejects missing, malformed, timezone-naive, equal or reversed intervals and tests an injected evaluation instant; E-083 passes. The [valid_from, expires_at) boundary convention remains a hypothesis because §24.8 does not define endpoint inclusivity. AC-020 remains NOT EXECUTED end-to-end pending signature/authority, scope, revocation and production authorization verification.


## NCGS-F-022 — §24.5 immutable evidence correction link

The source evidence-bundle schema cannot represent the required link from a correction to the replaced evidence record. HRA-022 records the source schema gap. EAX-only candidate adds record_kind ORIGINAL/CORRECTION and replaces_evidence_id, with an independent acyclic reference-graph oracle; 12 tests pass in E-086. Candidate remains non-normative pending owner review. Durable immutability and atomic persistence remain unverified.


## NCGS-F-023 — §24.5 evidence revocation recomputation

An independent reference model now covers derived evidence validity, preservation of historical evidence, requirement recomputation using an injected sufficiency predicate, UNVERIFIED fallback and dependent gate blocking. Fourteen tests pass in E-088. The model is not a production revocation service and assumes issuer/authenticity checks are already complete. AC-019 remains NOT EXECUTED end-to-end pending trusted authority, durable persistence, complete impact discovery and production gate integration.


## NCGS-F-024 — §24.8 / AC-021 human attestation cross-record binding

The HRA-019 candidate validator checked only a non-empty attestation reference. A separate cross-record verifier is required to resolve the referenced human attestation and compare exact contract ID, revision, spec_hash, evidence artifact hashes and reviewed diff hash. EAX research verifier and 16 tests pass in E-091. Cryptographic signature verification, trusted-key/reviewer authority, authenticated identity, trusted diff digest derivation, durable storage and production integration remain NOT VERIFIED. AC-021 remains NOT SATISFIED end-to-end.

## 2026-12-14 — HRA-025 research coverage mapping (non-normative)

| Source section | Confirmed source requirement / unresolved gap | Finding | Test / evidence | Current status |
|---|---|---|---|---|
| §24.6 | Baseline provenance fields absent from source baseline schema; candidate shape exists but exact source-artifact resolution is not implemented | F-026 | T-312, T-320 / E-106 | Candidate partial; source schema unchanged; artifact resolution NOT EXECUTED |
| §24.10 | Initial bootstrap exception is NAGAPLAS-CGF-001 Rev0.2.0 with exact approval and APPROVED event binding | F-027 | T-312 / E-106 | EAX candidate corrected; actual Documents approval/event artifacts not resolved |
| §24.3 / §24.5 / §24.8 | Typed lifecycle evidence and conditional guard requirements | F-032 | T-313, T-319, T-321 / E-107 | Candidate resolver PASS; guard_context authenticity NOT VERIFIED |
| §12.3 / §24.8 | Reviewer authority, authenticated identity, scope, validity, revocation and a complete review record | F-028 / F-033 | T-314, T-322, T-323 / E-108 / E-111 | Authority candidate partial; crypto and full review record NOT EXECUTED |
| §14.1 / §24.4 | Revision lineage and change classification | F-029 | T-315, T-326 / E-109 | Malformed-input candidate fix PASS; semantic diff/migration proof NOT EXECUTED |
| §24.4 / §24.6 | Event address, append-only storage, event-chain head and persistence | F-030 / F-031 | T-316, T-318, T-324 / E-110 / E-111 | Address tuple candidate PASS; canonical representation and persistence unresolved |
| §24.3 / §24.8 | Separation of initiator, decision-maker, record author, writer and signer | F-034 | T-325 / E-111 | UNDERSPECIFIED; NOT EXECUTED |

No NCGS acceptance criterion is closed by this research mapping. The Master Test Register remains DRAFT / NOT FROZEN.


## HRA-027 traceability delta — T-321 / F-032

| Source clause | Requirement / control | Current observed state | Evidence / finding |
|---|---|---|---|
| Rev0.3.2 §§24.3, 24.4, 24.8 | Conditional lifecycle guard context must be bound to exact contract metadata and transition-event identity; AI/MIXED authorship cannot be replaced by caller assertion | EAX candidate derives `author_type` from metadata and `from_state` from event bytes; verifies JCS hashes against externally trusted pins and metadata/event projection binding. Thirteen tests PASS. Trusted-pin acquisition and real artifact resolution remain NOT EXECUTED. | NCGS-F-032 / T-321 / E-119 / HRA-027; PARTIAL, no AC closure |


## HRA-029 traceability delta — T-322 / F-028

| Source clause | Requirement / control | Current observed state | Evidence / finding |
|---|---|---|---|
| Rev0.3.2 §§12.3, 24.8; source `human-review-attestation.schema.json` | Authenticated human reviewer and Ed25519 attestation envelope | EAX candidate verifies domain-separated JCS payload against a digest-pinned reviewer key registry, checks identity/scope/validity/revocation/independence and verifies Ed25519. 18 tests PASS. Registry digest trust-root, real key custody, delegation and owner-decision signatures remain NOT EXECUTED. | NCGS-F-028 / T-322 / E-121 / HRA-029; PARTIAL, no AC closure |


## HRA-030 traceability delta — T-323 / F-033

| Source clause | Requirement / control | Current observed state | Evidence / finding |
|---|---|---|---|
| Rev0.3.2 §§12.3, 24.3, 24.8 | General review record distinguishes assignment, scope/SLA, findings, recommendations, owner decisions and verified corrections; AI/MIXED review artifacts carry provenance and human-attestation references | EAX candidate schema/oracle and 34 regression tests pass on exact HEAD. External reviewer/owner-decision/attestation resolution, event persistence and actor-role separation remain open. | NCGS-F-033 / T-323 / E-123 / HRA-030; PARTIAL, no AC closure |

## HRA-031 traceability delta — T-324 / F-030 / F-017 / F-018

| Source clause | Requirement / control | Current observed state | Evidence / finding |
|---|---|---|---|
| Rev0.3.2 §§24.3–24.4; AC-016 | Canonical event identity, append-only persistence, recovery, idempotency and concurrency | Existing T-316 and HRA-012…HRA-016 candidates are re-executed: 94 store/witness tests pass on exact HEAD. Physical independent witness custody, trusted anti-rollback root, cross-host consensus and production lifecycle integration remain unverified. | NCGS-F-030 / F-017 / F-018 / T-324 / E-124 / HRA-031; PARTIAL, no AC closure |
