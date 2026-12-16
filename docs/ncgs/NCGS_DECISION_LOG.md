# NCGS Decision Log

## D-001 — Preserve the existing NCGS source artifact
Decision: use contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md in Documents PR #4 as the current normative proposal source.
Basis: live source and PR were inspected; user mandate forbids creating an alternative main NCGS.
Status: OBSERVED BASELINE / CONTINUITY DECISION. Does not approve the document.

## D-002 — Separate research and normative repositories
Decision: EAX stores source snapshots, findings, candidate schemas, validators, tests, evidence, registers and handoff. Documents retains the normative NCGS source.
Basis: current owner mandate.
Status: OWNER-DIRECTED.

## D-003 — Keep ADR-006 and NCGS workstreams separate
Decision: this auditor stream researches NCGS; ADR-006 engineering continues separately. Do not treat proposed NCGS clauses as binding on ADR-006 until an exact NCGS revision is owner-approved and cross-contract alignment is performed.
Basis: archived owner decision in NCGS conversation stream, sequence 35; assistant response sequence 36.
Status: OWNER-DIRECTED.

## D-004 — Candidate semantics for INITIALIZE and TRANSITION_REJECTED
Candidate: INITIALIZE is sequence 1, null→DRAFT, with null previous hash. TRANSITION_REJECTED records an attempted transition without changing the current state and requires a reason.
Basis: schema event enum plus §26.8 requirement for an initial lifecycle event and §24.3 prohibition on state mutation after failed transitions.
Status: PROPOSED / NOT OWNER-APPROVED. Incorporated into the Rev0.3.1 proposal in Documents PR #4 and verified by schema CI; remains subject to explicit owner approval.


## D-005 — Reconcile §9 document control with immutable normative identity
Decision: clarify §9 item 1 so normative Markdown contains immutable document identity, while mutable lifecycle/approval/reviewer workflow state remains in validated metadata and append-only records.
Basis: direct conflict between §9 item 1 and §§24.4/28.2.
Implementation: proposed Rev0.3.2 §29.1 in Documents PR #4; exact source blob ada08305479286482475d92a43a09bcbe681f9d6.
Status: APPLIED TO PROPOSAL / CI VERIFIED / OWNER APPROVAL PENDING.

## D-006 — Assert JSON Schema formats in CI
Decision: use FormatChecker and install the format extras; test every date/date-time field declared by the seven schemas.
Basis: python-jsonschema does not assert format by default.
Implementation: Documents workflow/test changes; exact CI run 49146757782.
Status: APPLIED TO PROPOSAL / CI VERIFIED / OWNER APPROVAL PENDING.

## D-007 — Parse acceptance IDs from criterion rows only
Decision: uniqueness/contiguity tests must inspect acceptance-criterion table rows, not every textual reference to an AC ID.
Basis: naive whole-document regex caused false failures; the previous set-based assertion could conceal duplicates.
Implementation: anchored table-row regex plus raw-count uniqueness assertion.
Status: APPLIED TO PROPOSAL / CI VERIFIED / OWNER APPROVAL PENDING.

## D-008 — Do not close nested schemas until extension policy is explicit
Decision: preserve the 11 observed permissive nested-object behaviors while investigating a closed-by-default policy with a versioned/namespaced extension mechanism. Do not silently break forward compatibility.
Basis: NCGS does not currently specify the nested extension policy.
Status: INVESTIGATING / NOT OWNER-APPROVED.

## D-009 — Require complete graph-edge metadata
Decision: propose a relation schema update for exact requirement-level source/target traceability and exit conditions.
Basis: §24.2 currently exceeds what the relation item schema can encode.
Status: PROPOSED FOR RESEARCH / NOT APPLIED TO DOCUMENTS.

## D-010 — Specify approval-decision record
Decision: design a separate immutable approval-decision schema and canonical record path before claiming machine-verifiable approval.
Basis: §28.3 requires a distinct artifact but the seven-schema package does not define it.
Status: PROPOSED FOR RESEARCH / NOT APPLIED TO DOCUMENTS.


## D-011 — Do not reinterpret the AC-018/AC-022 bootstrap exception

Decision: preserve the exact Rev0.2.0 scope of §24.10 as written while investigating the possible cycle between pre-approval AC-022 baseline validation and post-approval AC-018 final manifest. Do not silently widen the exception to Rev0.3.2 or assume that a provisional baseline exists.

Options A/B/C are documented in HRA-002. The selected path changes owner approval semantics and must remain OWNER_REVIEW until decided.
Status: UNDERSPECIFIED / OWNER DECISION REQUIRED.

## D-012 — Align §27 heading with the revision identity table

Decision: correct the §27 heading to Rev0.3.2 and add a CI assertion that the heading and identity table agree.
Implementation: Documents commit 3250d017b83ae67d3f2e97bdfa0fb4641f070054; source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d; test blob 3dd3941637a438c673be787050634e6823e8b638.
Status: APPLIED TO PROPOSAL / PUSH CI VERIFIED; PR CI PENDING AT REGISTER UPDATE.

## D-013 — Keep A/B/C as owner-controlled policy choices; test combined B+C

HRA-003 demonstrates that A, B and C are not equivalent complete paths. B+C is a feasible combined model, not an adopted policy. No option is selected. Any change to exception scope or AC-022 baseline semantics requires explicit owner decision and normative amendment.

Status: RESEARCH MODEL ADDED / OWNER DECISION REQUIRED / NOT NORMATIVE.

## D-014 — Preserve unresolved relation-edge semantics while closing explicit field gaps in a candidate

Research disposition: add `source_requirement_id`, `target_requirement_id`, and `exit_condition` as required non-empty fields in an EAX-only candidate schema. Source contract/revision context is inherited from the containing metadata record; target identity is pinned by target_id/target_revision. Do not silently decide whether dependency_type is mandatory on every edge, which relation types require reciprocal links, or whether exit_condition must be structured/machine-evaluable. Preserve the existing open nested-object extension policy pending F-007 resolution.

Basis: exact Rev0.3.2 §24.2 and source schema blob f8fdae16428374bb006444b9537bc4e94320e443.

Status: RESEARCH CANDIDATE / NOT NORMATIVE / NO DOCUMENTS PATCH.

## D-015 — Research candidate for immutable approval decision binding

Candidate only: separate approval-decision artifact binds contract_id, exact revision and spec_hash; event references decision_id plus raw-byte SHA-256; event hash commits to that digest; initial bootstrap manifest binds the same decision and APPROVED event refs/hashes. Candidate includes approver identity/authority references, evidence refs, scope and Ed25519 signature envelope. Cryptographic signature verification and trusted authority resolution are not implemented. Signature requirement and raw-byte digest policy exceed the literal minimum in §28.3 and require owner decision before normative adoption.

Status: RESEARCH CANDIDATE / NOT NORMATIVE.

## D-016 — Keep rejection-decision reference gap open

The current transition-event schema permits a reject event without owner_decision_ref, while §24.3 requires an authorized owner decision and event decision/evidence references. Record as NCGS-F-014. Do not silently broaden the approval-only artifact schema to rejection until the owner-decision artifact scope and rejection semantics are defined.

Status: FINDING OPEN / NO NORMATIVE PATCH.

## D-017 — Classify F-012 as an adoption gap, not a normative contradiction

The complete Documents branch tree at commit `3250d017b83ae67d3f2e97bdfa0fb4641f070054` contains 35 paths and is not truncated. It contains zero `.meta.json` sidecars, zero lifecycle event record/catalogue paths, one transition-event schema, seven NCGS schemas, no generated baseline manifest and no pilot validation artifacts. This means implementation/adoption evidence is absent; it does not contradict the proposal while NCGS remains PROPOSED / NOT OWNER-APPROVED. AC-016, AC-018 and AC-022 remain NOT EXECUTED.

Status: VERIFIED TREE INVENTORY / ADOPTION GATE NOT SATISFIED / NO DOCUMENTS PATCH.

## D-018 — Do not select nested schema extension policy without owner decision

HRA-007 identifies 11 nested data-object schemas that accept undeclared properties and two comparable nested objects already closed. Two complete candidate policy sets are prepared:
- strict closure: all 13 nested data objects reject unknown properties; no extension mechanism;
- namespaced extensions: all 13 reject unknown direct properties and expose an optional `extensions` map restricted to `x-*` keys.

Conditional/union schema fragments are excluded from closure. The `x-` namespace grammar and extension registry are candidate choices, not current normative requirements. Owner must select the policy and define namespace ownership, extension value schemas, compatibility, versioning and migration before Documents schemas change.

Status: RESEARCH CANDIDATES / NOT NORMATIVE / NO DOCUMENTS PATCH.

## D-019 — Candidate immutable owner-decision artifact for lifecycle transitions

Candidate only: separate owner-decision artifact supports REJECT, REOPEN, WITHDRAW and REINSTATE; approval remains represented by the §28.3 approval-decision artifact. Each event binds owner_decision_ref plus raw-byte SHA-256. A HUMAN event writer must match decision_maker_id; AI/AUTOMATION may only persist a separately authenticated owner decision. This separates decision authority from event persistence. This actor rule and signature envelope are candidate choices; no normative change is adopted.

Status: RESEARCH CANDIDATE / OWNER REVIEW REQUIRED / NOT NORMATIVE.

## D-020 — Keep reciprocity policy externally configured until relation semantics are explicit

The current NCGS says reciprocal parent/child links are required "where reciprocity is required" but does not enumerate relation types. The candidate graph oracle accepts an explicit `reciprocal_relation_types` set and defaults to no assumed reciprocity. It must not silently designate INTERFACES_WITH or CONFLICTS_WITH as reciprocal. The owner must define the relation-type reciprocity matrix and non-HARD dependency resolution policy before production adoption.

Status: POLICY UNDERSPECIFIED / RESEARCH ORACLE PARAMETERIZED / NOT NORMATIVE.

## D-021 — Preserve dependency_type optionality as an explicit unresolved policy point

§24.2 defines dependency ordering as a separate attribute and gives six values, but wording "where dependencies affect implementation order" leaves unclear whether every relation edge must carry dependency_type or whether non-ordering relations may omit it. Integrated F-010/F-007 candidate schemas preserve dependency_type optional and test that behavior; no mandatory classification rule is invented. Owner must resolve before normative schema adoption.

Status: UNDERSPECIFIED / CANDIDATE PRESERVES CURRENT AMBIGUITY.

## D-022 — Use pinned JCS library plus independent ECMAScript reference for research verification

Research CI pins rfc8785 0.1.4 (Apache-2.0) and compares it with a separate Node 22 ECMAScript canonicalizer on RFC vectors and representative Unicode/property-order cases. This is a candidate verification method, not a normative implementation selection. Cross-platform CI, package maintenance acceptance and production dependency approval remain open.

Status: RESEARCH DEPENDENCY PINNED / OWNER REVIEW REQUIRED / NOT NORMATIVE.



## D-023 — Keep the general review-record candidate separate from owner-decision authority

HRA-030 adds a non-normative review-record schema and transition oracle. The review record references owner-decision artifacts; it does not embed or manufacture owner decisions. Reviewer-authority, human-attestation and owner-decision references remain opaque until their own trusted artifact resolution and signature/authority paths are verified. The candidate does not resolve initiator / decision-maker / record-author / writer / signer roles (F-034 / T-325).

Status: EAX RESEARCH CANDIDATE / PARTIAL / OWNER REVIEW REQUIRED / NOT NORMATIVE.

## D-024 — Preserve T-324 as PARTIAL, not complete or unimplemented

HRA-031 reconciles the stale MTR row with existing T-316 and HRA-012…HRA-016 event-address, append-only store, SQLite, witness and quorum candidates. Their 94 store/witness test methods pass on the current exact EAX HEAD. These candidates do not prove independent witness custody, authenticated checkpoint/receipt, cross-host consensus, production integration or AC-016 end-to-end. Do not select a witness topology or trust-root policy without Owner review.

Status: REGISTER RECONCILIATION VERIFIED / IMPLEMENTATION CANDIDATES PARTIAL / NO NORMATIVE CHANGE.


## D-025 — Do not infer NCGS approval or active lifecycle from canonical Markdown alone

Documents main pins the owner-designated canonical NCGS Rev0.3.2 Markdown at `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`. Its §27 points to `contracts/NCGS/NAGAPLAS-CGF-001.meta.json` and `contracts/NCGS/events/`; neither exists in the complete Documents main tree. The unmerged PR #4 branch has candidate schemas but also lacks the metadata sidecar and lifecycle event records.

Under §0 and §27, approval/activation cannot be inferred. Treat source text identity as VERIFIED and lifecycle/approval authority as BLOCKED / NOT VERIFIED. Do not create or populate a metadata sidecar, event chain, approval record or current lifecycle projection without the Owner's explicit source-location and decision authorization.

Status: SOURCE IDENTITY VERIFIED / APPROVAL AND LIFECYCLE NOT VERIFIED / OWNER DECISION REQUIRED / NO NORMATIVE PATCH.


## D-026 — Cross-repository exact-pin access requires Owner-controlled credential provisioning

The EAX workflow token is scoped to private NAGAPLAS-EAX and cannot read private Documents. The live exact-pin adapter is verified against EAX only. Do not create, expose or modify a PAT or repository secret from the Engineering Assistant. If the Owner requires live cross-repository resolution of Documents source/evidence, the Owner must provision a narrowly scoped read-only credential through the approved repository secret-management process and authorize its use.

Status: OPEN / OWNER ACTION REQUIRED / NO CREDENTIAL OR ACCESS-CONTROL CHANGE.


## D-027 — Distinguish GigaChat issue-event processing from Engineering Assistant notification

The GigaChat Issue Runner listens to GitHub `issues: opened/edited` and `issue_comment: created` events. Its analysis job runs only when the repository owner submits the exact standalone `/gigachat analyze` command (or the configured owner-authorized workflow dispatch). It does not automatically acknowledge every NCGS audit finding and does not forward results to the ChatGPT Engineering Assistant. The NCGS Independent Audit workflow itself is push/PR-triggered only.

Therefore direct real-time Engineering Assistant notification remains NOT CONFIGURED. Startup GitHub polling remains the verified intake mechanism. No new webhook, automation, secret or permission change is authorized by this record.

Status: OPERATING LIMITATION RECORDED / NO AUTOMATION CHANGE.


## D-028 — Synthetic T-321 fixtures are not lifecycle or trust-root evidence

The HRA-035 live integration resolves schema and policy artifacts from an immutable EAX commit but generates metadata, event and typed-evidence records in memory. It verifies adapter/oracle integration only. It MUST NOT be represented as proof of real Documents lifecycle records, an independent trusted pin root, reviewer authority, production signature verification or active NCGS state.

Status: ENGINEERING EVIDENCE BOUNDARY / T-321 PARTIAL / F-032 OPEN.


## D-029 — Keep owner approval signatures separate from human-review attestation signatures

The EAX research candidate uses a distinct domain separator and candidate trusted-owner registry for immutable approval-decision signatures. It does not reuse reviewer identities, reviewer key registry, or the human-review signature domain. Ed25519 is a security-strengthening candidate choice because §28.3 requires an immutable external approval decision but does not explicitly prescribe a signature algorithm. The owner registry digest trust anchor, identity proofing, authority policy, key lifecycle and hardware custody remain Owner-controlled and absent. No normative adoption is implied.

Status: EAX RESEARCH CANDIDATE / OWNER POLICY REQUIRED / NOT NORMATIVE.


## D-029 implementation note — malformed registry fail-closed correction

The EAX candidate returns schema errors before semantic iteration, preventing malformed registry structures from triggering uncaught set-operation type errors. One regression test verifies the boundary. This does not resolve Owner-controlled registry trust, identity proofing, key lifecycle or approval policy.

Status: EAX RESEARCH CANDIDATE / TESTED / NOT NORMATIVE.
