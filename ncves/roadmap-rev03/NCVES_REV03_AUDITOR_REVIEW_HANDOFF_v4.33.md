# NCVES Rev0.3 — Independent Auditor Review Handoff

**Classification:** ENGINEERING CANDIDATE / READ-ONLY AUDIT REQUEST  
**Mission:** NAGAPLAS-NCVES-GOOGLE-ORACLE250-001  
**Defect candidate:** NCVES-L4-CASE-SCOPE-DECLARATION-001  
**Pull request:** https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/pull/241  
**Base:** engineering/ncves-l4-master-mandate-20261223 @ aab6406972044428e6981d88fd54c68876e7bdb9  
**Implementation code commit (before this handoff record):** db78e0938482a734f11fa4e9daab3450dca6e40c
**Current PR head:** use the live head SHA shown on PR #241; this handoff record is committed on top, so it deliberately avoids a self-referential head SHA.

## Auditor role

The installed NAGAPLAS Independent Auditor plugin is the sole independent verifier for this work. Engineering has not issued, and must not issue, independent semantic verdicts. This handoff is for that plugin's separate read-only inspection and execution.

## Candidate change

Manifest v4.33 makes a non-empty, case-specific `execution_scope` mandatory for all 250 frozen cases. The scope is checked in:
- `functional_runner.py` case registry and manifest schema;
- `fixture_authority.py` fixture authority generation and validation;
- the active v4.33 manifest;
- adapter observations from `adapters.remaining` and `adapters.ncgs_review`.

The exact v4.33 manifest blob at this handoff head is `a5e56870a992b1d5d165195968b3cc009c4d93d0`. The active workflow blob is `062787fc5fbfeb37ea593603f947816f37852072`.

The v4.33 scope inventory has 250 bindings and 250 scope assignments:

| Scope | Cases |
|---|---:|
| GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS | 1 |
| STRUCTURAL_NCGS_TRACEABILITY_ONLY | 148 |
| SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION | 17 |
| PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE | 1 |
| PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE | 25 |
| ONE_EXISTING_ENGINE_REGRESSION_METHOD_REPLAY_NOT_FULL_AC_ACCEPTANCE | 20 |
| OWNER_DECISION_BOUNDARY_SUT_GUARD_NOT_ACCEPTANCE | 2 |
| APPEND_ONLY_FINDING_LIFECYCLE_HARNESS_NOT_AUDITOR_DISPOSITION | 10 |
| VERSIONED_COMPONENT_SOURCE_COMPARISON_WITH_RECORDED_ODR001_BOUNDARY | 20 |
| GOVERNANCE_CONTROL_SCENARIO_NOT_NORMATIVE_APPROVAL | 4 |
| OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR | 2 |
| **Total** | **250** |

The previous forensic matrix marked 101 cases as UNDECLARED because their manifest bindings had no structured scope, even though their per-case adapter observations described bounded scopes. This change converts those descriptions into explicit, family-specific, manifest-pinned constraints. It does not expand the claimed behavior.

## Function and scenario gap package

The following non-normative candidate files were added for case-level audit:
- `ncves/roadmap-rev03/research/NCVES_REV03_TEST_TO_FUNCTION_SCENARIO_CROSSWALK_v0.1.json` — blob `e9b5627bcb7ece5b124f63cc5cefb658f449fe2c`; 250 case records, source-derived callable references, scenario models and explicit mapping limitations.
- `ncves/roadmap-rev03/research/NCVES_REV03_FUNCTION_SCENARIO_GAP_REPORT_v0.1.md` — blob `01564f9046aa0f46721d60da772b2d5e8a338b7c`.

The frozen register has 250 complete high-level test specifications, but no `function_id` or `scenario_id` in any record; all 250 remain `execution_status=NOT EXECUTED`, `result_status=NOT OBSERVED`, `independent_verification_status=NOT VERIFIED`, and require an independent Oracle. The recovered explicit multi-scenario bundles total 166: PHASE 65, GATE 36, FINDING 30, DEP-02 19, DEP-03 16. The 138 NCGS and 10 CG cases are structural analyses, not semantic functional scenarios.

## Required independent audit

1. Re-fetch the exact PR head and verify every changed blob against the v4.33 source-pin inventory.
2. Independently validate the 250 Test ID set against Frozen Master Test Register v0.3.2; confirm the register and NCGS Rev0.3.2 blobs are unchanged.
3. Independently derive the required scope for each case from the pinned test record, fixture, adapter behavior and evidence. Do not trust the Engineering mapping merely because the CI schema accepts it.
4. Execute the full relevant regression suite at the exact PR head. Specifically challenge:
   - missing scope rejection for a non-DEP case;
   - cross-family scope substitution rejection;
   - adapter/manifest scope mismatch rejection;
   - all 250 fixture-authority scope assignments;
   - all source-pin and workflow path-filter bindings.
5. Check the actual run-581 case evidence to determine whether every assigned scope faithfully limits the observed behavior.
6. Review whether the 101 formerly undeclared cases are correctly bounded. Challenge the 20 AC regression replays as not equivalent to full AC acceptance; challenge PHASE/GATE as policy-engine probes, not phase acceptance; challenge all synthetic DEP cases as non-production evidence.
7. Independently report the status of all 250 cases. Separate structural execution, functional SUT execution, control observations, Oracle evaluation, semantic verdict and acceptance. Do not collapse these into one PASS field.
8. For the 249 cases with no registered independent Oracle, specify and implement independent oracles where authorized, or record the precise reason and authority needed to block them. The Engineering reference Oracle for DEP-01 is not an Auditor verdict.
9. Verify DEP-01 persistence/reload boundaries independently. Runner-local SQLite read-back is not production replicated-storage proof and owner authority is not externally authenticated.
10. Publish an append-only Auditor report with exact head SHA, source/blob identities, independent test evidence, per-case verdicts, findings and explicit non-claims.

## Current evidence and limitations

- Baseline CI run #581: run ID 51332788738, source commit aab6406972044428e6981d88fd54c68876e7bdb9.
- Run #581 primary functional report: 233 SUT_EXECUTED, 17 CONTROL_OBSERVED, 0 SOURCE_CAPTURE_ONLY; 232 pending independent Oracle, 17 pending Oracle, DEP-01 BLOCKED.
- Oracle status in run #581: 249 NOT_REGISTERED, 1 ENGINEERING_REFERENCE_EXECUTED.
- Independent semantic verdicts: 0.
- Independent Auditor verdicts: 0.
- Owner acceptance: 0.
- Level 4: NOT ACCEPTED.

A pull-request CI run #1953 (run ID 51517738688) executed the unrelated “NAGAPLAS EAX GigaChat Issue Runner” workflow only: 331 tests passed. It is not evidence that the NCVES Rev0.3 preflight or v4.33 regression suite ran.

No `ncves-rev03-preflight` run has yet been observed for the v4.33 candidate head. Do not infer success from the unrelated workflow. If an exact-head run is unavailable to the Auditor, report that as a blocker.

## Protected boundaries

- Do not modify NCGS Rev0.3.2.
- Do not modify Frozen Master Test Register v0.3.2.
- Do not change main, merge this PR, or activate Normative Mode.
- General Phase B remains CLOSED.
- No Level 4 acceptance without independent case-level evidence and owner acceptance.
- Auditor remains read-only with respect to implementation and normative sources.

**Requested outcome:** independent verdict on this exact candidate, a 250-case scope audit, independent Oracle plan/coverage, and a precise remediation list.