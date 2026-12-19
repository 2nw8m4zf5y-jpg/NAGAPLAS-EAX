# NCVES F-010 Auditor Evidence Trust Model

- Revision: 1.0
- Status: BLOCKED / FAIL-CLOSED
- Applies to: Level-3 independent-oracle lifecycle counters
- Baseline reviewed: 7b6e5c10465e2f4e68b6e20f17afe622764b44da

## Decision

No independently verifiable Auditor trust root or technically separated Auditor-owned evidence registry has been established for this execution environment. The observed GitHub commit metadata reports the relevant archive commit as unsigned. Repository paths, file names, Git blob SHAs, free-text role labels, and Engineering-generated JSON are integrity or locator signals only; they do not authenticate the Independent Auditor.

## Enforced behavior

Until a trust root and the access-control boundary are independently verified:

1. All independent Auditor lifecycle counters remain zero.
2. Engineering-controlled author_role, actor, source_plugin, lifecycle booleans, verdicts, signatures, and owner-acceptance fields are untrusted claims.
3. Claims are rejected by Level 3 and cannot contribute to authored, executed, verified, verdict-issued, independently-accepted, or owner-accepted counts.
4. The registered envelope case ID is authoritative for row binding. A nested payload test_id is forbidden and cannot override it.
5. Unknown IDs, cases not assigned to the Auditor, duplicates, conflicts, missing references/digests, identity mismatches, unsupported supersession, and unverifiable trust proofs fail closed.
6. Owner acceptance remains a separate owner-controlled decision and is never inferred from Engineering or Auditor evidence.

## What is required to unblock

A future successor must provide a technically separated Auditor-owned immutable evidence registry with independently verified repository permissions and ancestry controls, or a signed attestation scheme with a separately provisioned trust root and signature verification. The trust mechanism, key custody/rotation/revocation, evidence schema, per-case binding, and negative tests must be independently reviewed before any lifecycle counter can become non-zero.

## Non-claims

This document does not establish that the current repository channel is cryptographically authenticated. It does not claim that a fabricated verdict occurred in Run #234. It does not close F-010 or accept NCVES.
