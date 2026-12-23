# NCVES Level 8 Operational Runbook v0.1

**Status:** SPECIFIED / NOT IMPLEMENTED.

## Start of session
1. Read the current Level 8 branch ref and exact HEAD.
2. Read the latest version of all mandatory persistent records.
3. Verify Git blob SHAs and checkpoint ancestry.
4. Read the current upstream NCVES branch, open PRs and exact-SHA workflow runs.
5. Reconcile all saved statuses against current source. Never trust a prior chat summary as authoritative.

## Ingestion
1. Verify owner-approved source identity and scope.
2. Capture original bytes and SHA-256 before parsing.
3. Validate format, size and resource limits.
4. Run only inside the parser sandbox.
5. Preserve parser warnings and unprocessed visual/table/appendix content.
6. Mark COMPLETE only when all required content categories are processed or explicitly adjudicated.

## Requirement extraction
1. Emit candidates with exact source locators and source SHA.
2. Keep normalized text separate from original source.
3. Record classification and atomicity confidence.
4. Do not silently split, merge or supersede IDs.
5. Route ambiguous or compound clauses for review.

## Research and work packages
1. Create finite tasks with explicit inputs, baseline SHA and acceptance criteria.
2. Bound concurrency and retries.
3. Isolate worker outputs; only the coordinator publishes.
4. Reject stale fencing tokens and idempotency conflicts.
5. Keep research findings non-authoritative until the required verification state is met.

## Evidence and invalidation
1. Bind every artifact to source SHA, commit SHA, execution ID and test ID.
2. Recompute dependency impact after any source, parser, implementation, test or trust change.
3. Mark dependent research/tests/evidence INVALIDATED.
4. Never reuse stale evidence.

## Failure and recovery
1. Preserve exact failure and affected IDs.
2. Block false completion.
3. Retry only after idempotency is established.
4. Recover from the last verified repository checkpoint.
5. If trust, source identity or state cannot be verified, stop privileged operations and report BLOCKED/UNKNOWN.

## Current operational limits
No Level 8 parser sandbox, general research queue, worker lease service, automatic invalidation engine or production Auditor trust root is currently claimed implemented. Do not use this runbook as evidence of operational readiness.
