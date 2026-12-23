# Change Request: NCVES Manifest v2.7 and Fail-Closed Execution Gate

- CR ID: CR-NCVES-REV03-MANIFEST-V2.7-FAIL-CLOSED-001
- Status: PENDING_OWNER_APPROVAL
- Requesting role: Engineering Assistant
- Baseline: NAGAPLAS-EAX commit 647216f4c652196dc451f8352464773192314a69
- Frozen Register: NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json, blob d741c5604ab8c32c03fa821eda8a22b6624bafe9
- Current Manifest: NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.6.json, blob 99fed84ff081f12b9b76d1109e96160dff60a6dd

## 1. Reason for request

Manifest v2.6 pins the exact Git blob SHA of `functional_runner.py`, `run_preflight.py`, and their regression tests. A direct change to any pinned file correctly fails source-pin verification. The current manifest and workflow therefore cannot consume the required fail-closed corrections without a formally approved successor manifest and matching workflow source-pin update.

The current implementation has a confirmed fail-open defect: review-packet generation raises `KeyError: 'engineering_semantic_rationale'` because 16 of 17 locator crosswalk records omit that field. The exception is printed but not added to the failure set; the preflight report can still state PASS with an empty generated-artifact map.

The current execution count also conflates 233 SUT-classified rows with 232 completed SUT dispositions and one BLOCKED SUT disposition.

## 2. Requested scope

Create a successor Manifest v2.7, without modifying v2.6, and update the workflow to consume v2.7 after approval.

The successor must:
1. Preserve all v2.6 bindings and frozen-register identity unless a separately approved CR authorizes a change.
2. Update exact source pins for the revised `functional_runner.py`, `run_preflight.py`, and their revised regression tests.
3. Update the execution-configuration pin for the workflow revision that selects v2.7.
4. Record the predecessor v2.6 blob SHA and a clear revision reason.
5. Keep all Oracle references explicitly unregistered until a real, independently implemented and authorized Oracle is available. Do not populate placeholder Oracle references.
6. Keep the completion claim NOT COMPLETE until all 250 cases have valid Oracle evaluation, independent verification, persisted evidence, and no blocked or pending dispositions.

## 3. Required code corrections after approval

A. Review-packet fail-closed:
- Preserve missing `engineering_semantic_rationale` as explicit `UNKNOWN_MISSING`; do not invent rationale.
- Generate all 250 packet rows and 17 locator rows where the remaining source data permits.
- Treat exceptions, missing packet/workpaper, incomplete row counts, or missing artifact read-back as workflow failure.
- Include generation status and error details in the report.

B. Execution count semantics:
- Report SUT execution-class population separately from completed SUT cases and blocked SUT cases.
- Current observed values are 233 SUT-classified, 232 completed SUT dispositions, and 1 blocked SUT disposition.
- Preserve the 17 CONTROL_OBSERVED cases as a separate class.

C. Global functional execution gate:
- Structural preflight PASS must not make the overall workflow successful while Oracle or independent verification is incomplete.
- Require 250/250 adapter observations and persisted evidence, 250/250 Oracle evaluations, 250/250 independent verifications, zero blocked/unexecuted/unclassified cases, and reconciled counters.
- Negative cases 0/250, 1/250 and 249/250 Oracle evaluations must return INCOMPLETE/FAIL.

## 4. Explicit non-scope

This CR does not authorize:
- Any modification to NCGS Rev0.3.2, contracts, ADRs, or Frozen Register v0.3.2.
- Any change to Manifest v2.6 in place.
- Any Oracle self-approval or independent-verification claims by Engineering.
- Any trust-root key creation, private-key custody, or auditor identity enrollment.
- Any change to Documents/main, branch protection, merge, release, or publication.
- Any change to the A–Z canonical item register.

## 5. Acceptance criteria

1. Owner explicitly approves this CR.
2. Manifest v2.7 exists as a new immutable blob with v2.6 predecessor identity.
3. All source and workflow pins match exact Git blob SHAs.
4. The v2.7 source-pin verification passes on the exact commit.
5. Review-packet generation cannot be silently ignored.
6. The 250-case CSV/JSON export round-trips every complete register object and manifest binding.
7. Functional execution gate returns non-zero for 0/250, 1/250, 249/250 Oracle evaluation and any missing independent verification.
8. No claim of Level 4 acceptance is emitted by Engineering.

## 6. Decision required

Owner decision: APPROVE or REJECT creation of Manifest v2.7 and the matching workflow source-pin update under this exact scope.

Until approval, v2.6 and all files it pins remain unchanged. The new lossless export utility is additive and does not alter the frozen inputs.
