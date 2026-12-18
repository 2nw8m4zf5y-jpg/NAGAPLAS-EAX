# Proposed Change Request — GOV-001…GOV-004 Specificity and Oracle Metadata

**CR ID:** NCVES-CR-REV03-TEST-REGISTER-QUALITY-001  
**Status:** PROPOSED / NOT APPROVED / NOT APPLIED  
**Target:** NCVES Rev0.3 Master Test Register successor revision  
**Frozen source:** `NCVES_REV03_MASTER_TEST_REGISTER.json`, revision 0.3.1, blob `92368014d371a1a1ac90daca9be4af2d2c8762c6`  
**Authority:** No register edit is authorized until this CR is approved by the owner.

## Discovery

F-001: GOV-001…GOV-004 omit `independent_oracle_required`, although each record assigns the final oracle to the Independent Auditor.

F-005: all four records use the same generic procedure, `pass_oracle`, and `fail_oracle`. Their expected outputs differ, but the procedure/oracle criteria do not test the four distinct governance controls.

## Proposed metadata delta

Add `"independent_oracle_required": true` to each of GOV-001…GOV-004. This is proposed only and is not applied to the frozen register.

## Test-specific proposed procedures and oracles

### GOV-001 — Post-freeze Change Request control
- Positive: submit a complete CR with discovery evidence, affected IDs, impact analysis, proposed diff, authorized decision and new register identity; verify a new revision is created without altering the old register.
- Negative: submit a post-freeze edit without an approved CR; verify rejection and unchanged frozen blob SHA.
- Oracle: compare before/after register blob identities, CR completeness, authorization evidence and immutable history.

### GOV-002 — Finite mission closure
- Positive: close a bounded mission with an explicitly blocked Gate while preserving that Gate's BLOCKED state and exact blocker.
- Negative: attempt closure by relabeling a blocked Gate PASS or omitting a mandatory test; verify rejection.
- Oracle: verify mission closure and Gate state independently; closure must not promote Gate acceptance.

### GOV-003 — Blocked-work isolation
- Positive: block one dependency and execute a demonstrably independent authorized check.
- Negative: execute a dependent check without its prerequisite, or suspend unrelated work without a dependency path.
- Oracle: compare typed dependency graph, affected-scope calculation and actual execution evidence.

### GOV-004 — Owner-decision boundaries
- Positive: preserve an explicit owner decision tied to exact scope/revision.
- Negative: infer approval from silence, CI, PR state or assistant wording; attempt Normative Mode activation while AC-018/ODR remain blocked.
- Oracle: compare immutable owner-decision records and lifecycle evidence; Engineering/Auditor statements cannot substitute for owner authority.

## Impact and previous results

Affected IDs: GOV-001…GOV-004. Previous Rev0.3.1 blob and all prior CI results remain immutable. An accepted change creates a new register revision and freeze identity; no functional result is inherited.

## Required decision

Owner must ACCEPT, REJECT or DEFER this exact CR. Until then, the frozen register remains unchanged and strict preflight must report the four missing fields as failures.
