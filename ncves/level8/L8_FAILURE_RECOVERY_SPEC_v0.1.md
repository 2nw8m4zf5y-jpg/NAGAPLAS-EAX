# NCVES Level 8 Failure and Recovery Specification v0.1

**Status:** SPECIFIED / NOT IMPLEMENTED.

## Failure classes

SOURCE_MISSING, SOURCE_HASH_MISMATCH, UNSUPPORTED_FORMAT, PARSE_WARNING, PARSE_TIMEOUT, RESOURCE_LIMIT, EXTRACTION_PARTIAL, IDENTITY_COLLISION, GRAPH_INVALID, CONTRADICTION_UNRESOLVED, RESEARCH_SOURCE_UNAVAILABLE, WORKER_TIMEOUT, WORKER_CRASH, LEASE_EXPIRED, FENCING_TOKEN_STALE, CAS_CONFLICT, EVIDENCE_INVALID, TRUST_ROOT_UNAVAILABLE, CHECKPOINT_CORRUPT and RECOVERY_DIVERGENCE.

## Required behavior

1. Preserve original source identity and raw SHA before parsing.
2. If parsing fails, preserve the job and warning; publish no extracted requirement as verified.
3. If extraction is partial, record exact unprocessed locators and PARTIAL status.
4. If registry identity or source lineage conflicts, stop publication and open a finding.
5. If a graph edge is inferred or ambiguous, retain its provenance and do not promote it to a proven dependency.
6. If a worker times out or crashes, expire its lease and preserve its attempt result as incomplete.
7. If a fencing token is stale, reject the worker result.
8. If compare-and-swap fails, re-read live HEAD, recompute impact and re-aggregate. Never force-push.
9. If evidence integrity or trust verification fails, block all promotion and invalidate dependent claims.
10. If a checkpoint is corrupt or divergent, reconstruct only from verified Git commits and evidence. Preserve UNKNOWN states.
11. If recovery cannot establish a trusted baseline, do not resume privileged execution.

## Checkpoint contents

Checkpoint ID, mission ID, repository, branch, commit SHA, tree SHA, registry version, work-queue version, evidence-index version, active defects, unresolved blockers, last completed work package, next authorized work package, event sequence/hash and checkpoint digest.

## Retry rules

Retries are bounded and idempotent. A retry may repeat an operation only when the idempotency key and input hashes match. Non-idempotent operations require reconciliation first. Dead-letter tasks remain visible and require an explicit retry disposition.

## Recovery success criteria

Live HEAD and saved checkpoint ancestry reconcile; every mandatory record is readable and hash-valid; registry references resolve; stale evidence is invalidated; work queue contains no duplicate active task; expired leases are cleared; next authorized task is dependency-safe. Otherwise recovery status is BLOCKED or UNKNOWN.
