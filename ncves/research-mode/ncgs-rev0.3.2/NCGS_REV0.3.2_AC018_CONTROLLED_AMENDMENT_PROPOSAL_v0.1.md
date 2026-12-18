# Proposed NCGS Amendment — AC-018 Bootstrap Sequence Clarification v0.1

**Classification:** NON-NORMATIVE PROPOSAL / NOT APPROVED / NOT APPLIED  
**Target:** NCGS Rev0.3.2 and future revisions, subject to owner selection  
**Source baseline:** Documents commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`  
**Related decision:** ODR-NCVES-002, Option C  
**Purpose:** Resolve the conflict between the general conformance rule, the lifecycle transition guards, manifest snapshot semantics and the Rev0.2.0-only exception.

## 1. Problem statement

NCGS §19 requires evidence for all mandatory acceptance criteria before NCGS may be considered conformant. §24.3 defines an APPROVED transition guard that does not explicitly list AC-018, while requiring a valid baseline manifest for APPROVED → ACTIVE. §24.6 says the manifest records lifecycle states and event-chain heads, including APPROVED-but-not-ACTIVE. §24.10 grants a post-approval AC-018 sequence only to Rev0.2.0 and expressly prohibits reuse for later revisions.

Rev0.3.2 does not explicitly define whether AC-018 is a precondition to APPROVED or a post-approval/pre-activation gate. This proposal makes that order explicit without claiming that the current text already does so.

## 2. Proposed normative replacement concept

Replace the Rev0.2.0-only sequencing paragraph in §24.10 with a general, explicitly versioned bootstrap sequence. The exact clause numbering and final wording must be settled in a controlled NCGS revision.

### 2.1 Approval boundary

The ordinary IN_REVIEW → APPROVED transition remains governed by §24.3. The owner decision MUST identify the exact revision and spec_hash. The approval record MUST state whether AC-018 is pending and MUST NOT describe the revision as conformant while any mandatory acceptance criterion remains unverified.

### 2.2 AC-018 baseline snapshot

After the exact revision reaches APPROVED and before it reaches ACTIVE, generate the AC-018 baseline manifest from the post-approval registry and event-chain snapshot.

The manifest MUST:
- include the exact NCGS contract ID, revision, spec_hash, metadata hash and APPROVED transition head;
- represent NCGS as APPROVED-but-not-ACTIVE;
- inventory every known registered contract and its verified actual lifecycle state;
- include only verified ACTIVE contracts in active_normative_set;
- preserve PROPOSED, IN_REVIEW, APPROVED-but-not-ACTIVE, DEPRECATED, SUPERSEDED and WITHDRAWN states without promotion;
- include unresolved conflicts, dependency graph status, all required hashes and event-chain heads;
- pass the deterministic sorting, JCS and digest rules in §24.6.

### 2.3 Activation boundary

AC-018 is PASS only when the exact manifest and validator output are retained and independently reproducible. The evidence MUST bind to the exact NCGS revision/spec_hash, registry snapshot and event-chain heads.

Activation MUST remain blocked until:
- AC-018 is PASS;
- no BLOCKING conflicts remain;
- hard prerequisites are ACTIVE or covered by an explicitly owner-approved bootstrap strategy;
- the activation actor and transition event are valid under §24.3.

If AC-018 fails, the contract remains APPROVED but NOT ACTIVE. No automatic activation, rollback or approval by silence is permitted.

### 2.4 Manifest freshness and history

The pre-activation manifest is immutable evidence for the activation decision. The activation event changes the lifecycle state and event-chain head; it MUST NOT retroactively invalidate or rewrite the manifest used to authorize that transition. After activation, a new baseline snapshot MUST be generated for subsequent consumers and linked to the activation event.

A manifest MUST be rejected as stale if any registry, metadata, conflict, dependency or event-chain input changes between its validated snapshot and the activation decision, except for the activation event itself, which is the transition the manifest authorizes.

### 2.5 Relationship to conformance

The contract MUST distinguish:
- owner approval of the exact normative revision;
- completion of mandatory acceptance criteria;
- AC-018 manifest validation;
- activation into the normative baseline.

A revision with AC-018 pending may be APPROVED but MUST NOT be described as conformant or ACTIVE. If the owner intends all acceptance criteria to be preconditions to approval instead, the contract MUST explicitly define a non-circular manifest snapshot rule and a reproducible refresh algorithm. This proposal recommends the staged sequence above because it aligns with the explicit APPROVED-but-not-ACTIVE state and the APPROVED → ACTIVE manifest guard.

## 3. Required regression tests for the amendment

1. AC-018 manifest includes NCGS as APPROVED-but-not-ACTIVE and does not include it in active_normative_set.
2. All other contracts are represented with their actual verified lifecycle states.
3. Any unverified or missing metadata/event record blocks a PASS claim for the affected contract and is not silently synthesized.
4. JCS sorting, registry_snapshot_sha256 and manifest_sha256 are deterministic across environments.
5. Any change to a manifest input before activation invalidates the candidate manifest.
6. The authorized activation transition is permitted only with exact AC-018 evidence and zero BLOCKING conflicts.
7. Failed AC-018 leaves NCGS APPROVED but NOT ACTIVE and preserves the failed attempt.
8. The activation event does not rewrite the pre-activation manifest; a post-activation manifest is generated as a new immutable snapshot.
9. No Rev0.2.0-only 24-hour exception is implicitly carried forward; the new rule derives solely from the approved amendment.
10. No PR, commit, test run or AI statement substitutes for owner approval or lifecycle authority.

## 4. Required owner decisions

Before this proposal can become normative, the owner must decide:
- whether to adopt the staged post-approval/pre-activation sequence;
- whether an APPROVED-but-not-yet-conformant state is permitted and how it is labeled;
- manifest freshness semantics and treatment of the activation event;
- whether the rule applies to Rev0.3.2 only or all future NCGS revisions;
- exact amendment revision, scope and effective date.

## 5. Current status

This is a research proposal only. It does not amend NCGS Rev0.3.2, satisfy AC-018, authorize NCGS approval, authorize activation, close ODR-NCVES-002, or activate Normative Mode.
