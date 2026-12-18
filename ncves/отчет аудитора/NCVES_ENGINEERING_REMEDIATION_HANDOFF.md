# Engineering Remediation Handoff — NCVES Supreme Audit

Audited SUT SHA: 5ba6648a430c9b7909d5b8752aacbb352e1af378. This handoff does not authorize changes to canonical NCGS, frozen register, Documents main, owner decisions, PR merge state, Normative Mode or General Phase B.

## P0: Current-SHA execution
Diagnose why NCVES workflow 457814898 has no run for 5ba6648a430c9b7909d5b8752aacbb352e1af378. Run existing tests on exact SHA without changing assertions. Preserve logs, step identities, artifacts and SHA-256. Do not treat unrelated GigaChat workflow as NCVES evidence.

## P0: 250 independent oracles
Keep frozen Rev0.3.2 unchanged. Derive a genuinely independent oracle for each case, assess common-mode dependencies, execute against exact SUT, preserve raw evidence and counterexamples. Do not use the same production implementation to compute expected and actual.

## P1: Execution classification
Classify 138 NCGS obligation cases and 10 CG cases SOURCE_CAPTURE_ONLY; 17 ADV cases CONTROL_OBSERVED; retain 85 actual engine/control cases SUT_EXECUTED. Add tests that inspect actual adapter behavior, not self-declared labels. Acceptance: 85/17/148 reconciles across manifest, adapters, runner, reports and tests.

## P1: ADV-01 exact diff verification
Resolve exact source bytes; compute Git blob identities from bytes; obtain exact diff bytes and compute SHA-256; bind owner acceptance to computed identities/digest/trigger/impact. Preserve REVIEW_REQUIRED; never auto-update source. Fabricated hashes must fail.

## P1: ODR003 synchronization
Create successor AC crosswalk and owner matrix. AC-018 interpretation is accepted but external lifecycle/baseline evidence remains pending. AC-022 two pilots are selected but five validation dimensions remain pending. Preserve historical v0.3/v0.4 files.

## P1: ADV-01 locator provenance
Replace stale test blob 577179... with current blob ebcec316...; label CI #66 and implementation blob b8bd... historical; update status to accepted CR but semantic support partial pending roadmap row and byte-level diff guard.

## P1: NCGS semantics
Preserve 138 candidates and 281 active atoms; keep REQ-0039/0040 retired. Review normative strength, actor, action, object, conditions, exceptions, scope, applicability, atomicity and testability with full context. Acceptance: 138 candidate and 281 atom verdicts.

## P1: Dependencies
Execute DEP-01 independent SCC comparison; all 19 DEP-02 stage scenarios; all 14 DEP-03 corruption variants on exact SHA. Keep synthetic fixtures out of production dependencies.

## P2: Governance/lifecycle
Keep phase_gate policy observations separate from NCGS acceptance. Require core external authority/signature/human-identity/owner-authority verifiers for approval-related results. Map 10 lifecycle cases to correction findings; keep synthetic harness separate from production event stream.

## P2: Manifest
Correct malformed source_pin_policy type and validate manifest schema; preserve all 44 pins and path coverage.

No Documents main writes without separate authorization. No PR merge, Normative Mode activation or General Phase B opening.
