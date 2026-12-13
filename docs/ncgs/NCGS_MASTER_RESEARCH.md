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
Severity: HIGH. Category: state-machine integrity/schema false positive. Status: VERIFIED by executable counterexample in the audit branch.

Rev0.3 §24.3 defines an explicit transition table. The event schema constrains the approve actor and escalation state pair but not the complete allowed from/event/to relation. It therefore accepts from_state=DRAFT, event_type=approve, to_state=ACTIVE, although only IN_REVIEW→approve→APPROVED is allowed.

Correction: encode the full transition matrix in schema and independently in a semantic validator. Cross-record authorization, conflict, hash, graph and migration checks remain semantic checks; JSON Schema alone cannot prove them.

### NCGS-F-003 — INITIALIZE and TRANSITION_REJECTED are schema-visible but normatively undefined
Severity: MEDIUM. Category: lifecycle completeness. Status: VERIFIED as a specification gap.

The schema enum includes INITIALIZE and TRANSITION_REJECTED. §26.8 requires an initial lifecycle event, but §24.3 does not define INITIALIZE. The document says failed transitions MUST NOT mutate current state, but it does not define TRANSITION_REJECTED event/projection semantics.

Candidate semantics (PROPOSED, not owner-approved):
- INITIALIZE: first event; from_state=null; to_state=DRAFT; sequence=1; previous_event_hash=null; authorized creator.
- TRANSITION_REJECTED: append-only audit event; from_state and to_state equal unchanged current state; non-empty reason; no state projection mutation.

Correction: define both event types and enforce them in schema and semantic validator.

### NCGS-F-004 — Bootstrap/acceptance criteria need an executable pre-approval path
Severity: MEDIUM. Category: adoption/acceptance. Status: UNDERSPECIFIED.

AC-018 concerns a baseline manifest for the initial approved contract set and is deferred by the one-time exception in §24.10. AC-022 requires two pilot contracts to pass metadata, graph, lifecycle, evidence and baseline validation before ratification. The source does not define whether AC-022 uses a provisional test manifest or the approved baseline governed by AC-018. The exception names initial ratification of Rev0.2.0, while the current proposal is Rev0.3.0.

Correction: define a provisional, non-normative pilot-validation manifest distinct from the first approved baseline; state exactly which revision may use the one-time exception and how Rev0.3.0 is adopted after Rev0.2.0. Do not waive AC-018 or infer approval.

### NCGS-F-005 — Nested schema extension policy is inconsistent
Severity: MEDIUM. Category: schema strictness. Status: INVESTIGATING.

Several nested object schemas omit additionalProperties, whose JSON Schema default is true. Top-level records reject unknown fields, but nested metadata, relations, baseline contract items, evidence source/execution/artifact references, delegation, revocation and human-attestation objects may accept unrecognized nested properties. Whether this is a defect depends on the intended extension/version policy; the normative source does not yet settle that policy.

## Candidate correction boundary
The candidate schema and lifecycle oracle are research artifacts. They do not verify signatures, event hashes, graph closure, authority identity, evidence revocation, delegation validity, deterministic JCS hashes or baseline generation. They are not a full NCGS conformance validator.

## Next bounded action
Run exact-commit EAX CI for the lifecycle oracle; correct failures without weakening assertions. Then prepare the smallest evidence-backed patch in the existing NCGS source file on Documents PR #4, update the corresponding schema/tests, run Documents CI on the exact new PR head, read back the changed files, and update the change ledger and sync register.
