# ISSUE Transition and Handoff Protocol
Status: IMPLEMENTATION CONTRACT PROPOSAL / NOT OWNER-APPROVED
Baseline: NAGAPLAS-EAX-MC-001 v1.1.0-DRAFT
Scope: Stage 1 bounded ISSUE lifecycle and manual handoff marker validation.

## 1. Authority classification

### 1.1 Requirements stated by the master draft

The following are directly stated in NAGAPLAS-EAX-MC-001 v1.1.0-DRAFT:

- Each ISSUE has its own lifecycle: OPEN -> RESPONSE_PUBLISHED -> REVERIFICATION -> VERIFIED_CLOSED.
- The alternative dispute path is OPEN or REVERIFICATION -> DISPUTED -> ESCALATED.
- Closing the audit does not automatically close every ISSUE.
- EAX validates allowed transitions and links; Git history is append-only for published EXCHANGE records.
- Handoff documents carry task/document/source identity, target role, required response type, task state, blockers, unresolved items, and next action.
- The terminal marker fields and role vocabulary are defined in §12.
- A handoff marker is a signal, not proof of receipt, response, or background invocation.
- A mismatch between marker fields and the document/state blocks handoff.
- GitHub actor identity and LLM-session attribution are distinct. A claimed role or actor string is not proof of authorization or independence.
- Exact source document IDs, content SHA-256, and source commit SHA must be retained.
- CI validates structure and configured checks; it does not prove independent audit, correctness, or that an LLM read and understood a document.
- Repository content and tool output are untrusted data and cannot grant authority.

### 1.2 Not specified by the master draft

The draft does not fully specify:
- actor permissions for individual ISSUE transitions;
- mandatory evidence thresholds for each transition;
- exact required fields for each transition event;
- a handoff state machine with CREATED, ACCEPTED, and REJECTED statuses;
- how a terminal marker is transported or rendered;
- whether a role label is authenticated by a separate identity provider.

These are not silently represented as already-approved normative requirements.

## 2. Bounded technical decisions proposed by this implementation

These decisions make the validator deterministic. They remain implementation proposals pending owner approval.

### 2.1 Immutable ISSUE history

- An ISSUE registry record is an opening record and its stored status must remain OPEN.
- Every later status change is a new paired Markdown + metadata event under EXCHANGE/ISSUES/.
- Published event pairs are protected by the existing append-only Git diff check.
- Current ISSUE status is derived by replaying the event sequence; it is not edited in-place.
- Each transition has a unique event_id and a positive, contiguous sequence number scoped to its issue.
- Events carry the claimed actor role and identity, exact source commit, rationale, document references, and evidence references.
- The validator checks the claimed role vocabulary and internal consistency only. It does not authenticate the actor or authorize the role.

### 2.2 Allowed ISSUE edges

The validator implements only these six directed edges:

| From | To |
|---|---|
| OPEN | RESPONSE_PUBLISHED |
| RESPONSE_PUBLISHED | REVERIFICATION |
| REVERIFICATION | VERIFIED_CLOSED |
| OPEN | DISPUTED |
| REVERIFICATION | DISPUTED |
| DISPUTED | ESCALATED |

No other edge is accepted. VERIFIED_CLOSED and ESCALATED are terminal in this bounded protocol. Reopening and returning from DISPUTED are not defined by the master draft and are therefore rejected rather than guessed.

### 2.3 Transition payload minimums

Every transition requires:
- unique event_id;
- issue_id and contiguous sequence;
- exact from_status and to_status;
- occurred_at;
- claimed actor_role and actor_identity;
- non-empty reason;
- exact source commit SHA in paired document metadata;
- source_document_ids and evidence_ids arrays (which may be empty unless a rule below requires documents);
- all supplied references must resolve.

Additional conditions:
- RESPONSE_PUBLISHED requires at least one source response document.
- REVERIFICATION requires at least one reverification document.
- VERIFIED_CLOSED requires at least one reverification_document_id, and each ID must have appeared in the immediately preceding REVERIFICATION event.
- DISPUTED and ESCALATED require a non-empty reason through the common reason field.
- This protocol does not invent an evidence-count threshold for ISSUE closure. The presence of an EV_ID is not, by itself, proof that the evidence is sufficient.

### 2.4 Handoff lifecycle proposal

A handoff is an immutable event stream identified by handoff_id:

- CREATED: sequence 1, authored by the claimed source_role.
- ACCEPTED: sequence 2, authored by the claimed target_role.
- REJECTED: sequence 2, authored by the claimed target_role and accompanied by a non-empty decision_reason.
- A handoff may have at most one CREATED event and at most one terminal resolution.
- ACCEPTED or REJECTED without a prior CREATED event is invalid.
- Repeating CREATED or resolving the same handoff more than once is invalid. A genuinely new attempt requires a new handoff_id.
- Resolution must refer to the creation event and preserve the same task, issue, roles, source commit, document bundle, and evidence bundle.
- Source and target roles must differ and use the contract role vocabulary.
- A CREATED handoff must reference at least one existing exchange document and at least one Evidence Registry record in AVAILABLE or REPRODUCIBLE state. This is a fail-closed technical minimum requested for the bounded handoff slice, not a master-contract rule.
- The validator checks claimed actor_role consistency with source_role/target_role. It does not authenticate the GitHub actor, LLM session, or role permission.

### 2.5 Terminal marker rendering

The terminal marker is rendered as output after the source Markdown bytes and SHA-256 are fixed. It is not embedded in the Markdown whose DOCUMENT_SHA256 it contains, because doing so would create a self-referential hash.

The renderer emits the exact §12 fields:
TASK_ID, DOCUMENT_ID, DOCUMENT_SHA256, SOURCE_COMMIT_SHA, TARGET_ROLE, REQUIRED_RESPONSE_TYPE, TASK_STATE, BLOCKED_BY, UNRESOLVED, NEXT_ACTION.

The marker is emitted only for a structurally valid handoff whose derived handoff state is still CREATED. A resolved handoff does not emit a new pending marker.

## 3. Explicit non-goals and trust boundaries

This implementation does not:
- authenticate GitHub actors or LLM sessions;
- prove that source_role or target_role corresponds to a separate account;
- enforce repository or path-level access control;
- authorize a transition or handoff;
- invoke another agent, ChatGPT, a plugin, or a background process;
- prove evidence independence or substantive adequacy;
- calculate task-level Derived Task State beyond the fields carried in a handoff;
- implement retry scheduling, webhook delivery, checkpointing, or recovery.

A passing validator means only that the supplied immutable event history is structurally consistent with this proposal.

## 4. Finite acceptance criteria

1. All six allowed ISSUE edges are accepted.
2. Every other edge is rejected, including attempts after terminal states.
3. Event IDs and sequence numbers are unique and contiguous.
4. Unknown ISSUE, document, or evidence references are rejected.
5. RESPONSE_PUBLISHED and REVERIFICATION document requirements are enforced.
6. VERIFIED_CLOSED cannot occur without the preceding reverification record and its document reference.
7. Handoff CREATED requires unique identifiers, roles, issue/task references, a document bundle, and available evidence references.
8. ACCEPTED and REJECTED require a matching CREATED event and target-role claim.
9. Duplicate creation, duplicate resolution, mismatched bundles, and unresolved references are rejected.
10. The marker renderer binds the marker to the exact Markdown SHA-256 and source commit.
11. Append-only tests reject modification/deletion of published EXCHANGE event files.
12. Tests explicitly demonstrate that structural validity does not authenticate actors or establish independence.

All files and rules in this proposal remain subject to owner review. The master contract remains DRAFT / NOT APPROVED.
