# NCVES Level 8 Event Model v0.1

**Status:** SPECIFIED / NOT IMPLEMENTED.

## Event envelope

Every event has: event_id (EVT-*), aggregate_type, aggregate_id, sequence, event_type, previous_state, new_state, actor, actor_authority, timestamp, source_sha, transition_rule_id, evidence_refs, idempotency_key, previous_event_hash and event_payload_sha256.

Events are append-only. A new state is derived by replaying the validated event sequence. The event chain is per aggregate; the checkpoint records the last sequence and hash. A missing predecessor, duplicate sequence, mismatched hash or unauthorized actor blocks replay.

## Event types

DOCUMENT_DISCOVERED, SOURCE_BYTES_CAPTURED, DOCUMENT_INGESTED, PARSE_STARTED, PARSE_COMPLETED, PARSE_PARTIAL, PARSE_FAILED, REQUIREMENT_CANDIDATE_CREATED, REQUIREMENT_CLASSIFIED, REQUIREMENT_VERSIONED, REQUIREMENT_SPLIT, REQUIREMENT_MERGED, DEPENDENCY_INFERRED, DEPENDENCY_VERIFIED, CONTRADICTION_DETECTED, RESEARCH_STARTED, RESEARCH_COMPLETED, WORK_PACKAGE_CREATED, WORK_PACKAGE_CLAIMED, WORK_PACKAGE_LEASE_EXPIRED, WORK_PACKAGE_RESULT_SUBMITTED, WORK_PACKAGE_ACCEPTED, TEST_STARTED, TEST_COMPLETED, EVIDENCE_CAPTURED, EVIDENCE_VERIFIED, EVIDENCE_INVALIDATED, DEFECT_OPENED, DEFECT_REMEDIATED, AUDITOR_VERDICT_RECORDED, OWNER_DECISION_REQUESTED, OWNER_DECISION_RECORDED, CHECKPOINT_PUBLISHED and RECOVERY_RECONCILED.

## Transition authority

- SYSTEM: deterministic parser/queue events only.
- ENGINEERING: research, implementation and test observations.
- VERIFICATION: deterministic verification outcomes.
- AUDITOR: independent verdicts only.
- OWNER: normative decisions, source selection, protected governance and final acceptance.

An LLM result cannot impersonate any actor. Events with an invalid actor/state combination are rejected and preserved as failed transition attempts.

## Idempotency and ordering

The idempotency key is unique per logical action. Retries preserve the key and increment attempt identity. Sequence numbers are monotonically increasing per aggregate. The event hash binds canonical serialized payload, previous event hash and source commit identity.
