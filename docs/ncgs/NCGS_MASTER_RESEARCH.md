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
