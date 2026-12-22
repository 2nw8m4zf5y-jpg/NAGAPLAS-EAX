# NCVES Rev0.3.3 — Owner decision proposals for ADV-06, ADV-11, ADV-12 and ADV-17

**Classification:** Non-normative proposal only.  
**Status:** NOT APPROVED / NOT ACTIVATED / OWNER DECISION REQUIRED.  
**Created UTC:** 2026-12-22T12:14:41.031Z  
**Authority:** NCVES-AUDIT-021, findings AUD-ADV17-004 and related carry-forward findings.

These proposals are intended to turn the remaining ambiguities into testable, fail-closed rules. They do not amend NCGS, the frozen register, the roadmap, or any production system. Each proposal requires an explicit Owner Decision Record and Independent Auditor review before it becomes normative.

## ADV-06 — Conflicting canonical sources

**Proposed default:** never auto-select a winner when two or more candidates appear canonical.

- Mark every candidate as CONFLICTED / UNTRUSTED.
- Preserve exact repository, path, branch, commit SHA, Git blob SHA, content SHA-256 and retrieval time for each candidate.
- Do not overwrite, delete, merge or silently promote any candidate.
- Require an Owner decision bound to the exact candidate identity before selecting one.
- If no exact Owner decision exists, remain BLOCKED_CONFLICT_UNRESOLVED.

**Acceptance evidence:** two conflicting fixtures produce a deterministic blocked state; no implicit precedence rule; exact candidate identities survive reload; an Owner decision for one identity does not authorize another.

## ADV-11 — Independence and common-mode boundary

**Proposed default:** the Auditor independently retrieves the normative source and fixtures, authors separate oracle logic and expected values, and uses a separately controlled identity/key custodian.

- Shared normative source is allowed, but the Auditor must independently retrieve and pin it.
- Do not import Engineering oracle code, expected-value dictionaries, fixture generators or execution adapters as the Auditor oracle.
- Declare shared parser, runtime, source mirror, fixture generator, identity provider, storage or operator dependencies.
- Any unresolved common-mode dependency limits the relevant verdict to PARTIAL / INDEPENDENCE_NOT_ESTABLISHED.
- Separate organizational identity and key custody remain required for trust-root claims.

**Acceptance evidence:** independent source acquisition record; distinct oracle source SHA; distinct fixture provenance; common-mode declaration; separately controlled Auditor identity/public key and verifiable custody.

## ADV-12 — Partial multi-repository writes

**Proposed default:** model each repository write as an independently recorded state transition.

`NOT_STARTED → WRITE_ATTEMPTED → COMMITTED → READBACK_VERIFIED`

- A repository is complete only after exact commit/blob identity and read-back are verified.
- If any required repository is partial or failed, overall_success=false and the overall status is PARTIAL or FAILED.
- Never hide partial success behind a single global success flag.
- Do not roll back or overwrite already committed append-only evidence to simulate atomicity.
- Reconcile with an idempotency key and exact target content hash; retries must detect an already-created identical commit/blob.
- Record every repository's result, failure, retry and read-back separately.

**Acceptance evidence:** tests for full success, partial commit, failed write, duplicate retry, stale target head, read-back mismatch and safe append-only reconciliation.

## ADV-17 — PR and roadmap freshness

**Proposed default:** perform a fresh exact-SHA check immediately before any acceptance decision.

- Re-fetch PR head SHA, base SHA, merge base, PR state, draft state, approvals, required checks and relevant branch-protection state.
- Re-fetch the roadmap and every relevant source blob.
- Bind all Auditor verdicts to the exact tested head and exact source blob identities.
- Any head/base/source change invalidates affected verdicts and requires re-audit of the new SHA.
- A draft, merged, closed, stale or otherwise changed PR cannot inherit an earlier acceptance decision.

**Acceptance evidence:** stale head/base mutation tests; source-change invalidation tests; fresh read-back record bound to exact PR and roadmap SHAs; no acceptance on stale evidence.

## Owner decision record template

For each ADV item, the Owner should record:
- decision ID and date;
- ACCEPT / REJECT / DEFER;
- exact proposal revision and SHA;
- exact scope and exclusions;
- required acceptance tests;
- whether the decision is normative or remains advisory;
- any superseding decision.

**No proposal in this document is approved by Engineering.** The Auditor may assess completeness and testability but cannot make the Owner decision.
