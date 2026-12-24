# NCVES Rev0.3 — Function and Scenario Gap Report

**Classification:** NON-NORMATIVE ENGINEERING RESEARCH / AUDITOR REVIEW REQUIRED  
**Artifact:** NCVES-REV03-TEST-TO-FUNCTION-SCENARIO-CROSSWALK v0.1  
**Status:** CANDIDATE / NOT APPROVED / NOT ACTIVE  
**Related PR:** https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/pull/241

## Finding

The frozen Master Test Register v0.3.2 defines **250 test cases, not 250 distinct product functions**. The register contains no `function_id`, `scenario_id` or `scenario_cases` field. The execution manifest maps test cases to shared adapter entrypoints; this is not a one-to-one product-function mapping.

All 250 register entries have complete high-level test specifications, including procedure, fixture template, expected output, pass/fail oracle text, blocked condition, source bindings and independence boundary. However, the frozen register still records:
- `execution_status = NOT EXECUTED`: 250/250
- `result_status = NOT OBSERVED`: 250/250
- `independent_verification_status = NOT VERIFIED`: 250/250
- `independent_oracle_required = true`: 250/250
- `function_id` present: 0/250
- `scenario_id` present: 0/250

The frozen register must remain unchanged. The new crosswalk is a separate, source-derived candidate and does not amend it.

## Scenario coverage recovered from the implementation and run-581 evidence

| Case family | Case count | Current execution shape |
|---|---:|---|
| NCGS obligations | 138 | Structural atomization analysis only; not semantic functional scenarios |
| CG principles | 10 | Structural principle-coverage analysis only |
| ADV locators | 17 | One registered source-trigger/control observation per case |
| PHASE | 14 | 13 × 5 = 65 explicit sub-scenarios, plus one PH-00 recovery probe |
| GATE | 12 | 12 × 3 = 36 explicit sub-scenarios |
| AC | 22 | 20 existing regression-method replays; 2 owner-decision boundary guards |
| FINDING | 10 | 10 × 3 = 30 synthetic lifecycle variants |
| COMP | 20 | One versioned component source comparison per case |
| GOV | 4 | One governance-control observation per case |
| DEP | 3 | DEP-01 one engineering-reference graph/persistence scenario; DEP-02 19 and DEP-03 16 sub-scenarios |

The explicitly enumerated multi-scenario bundles total **166**: PHASE 65 + GATE 36 + FINDING 30 + DEP-02 19 + DEP-03 16. Other cases are single-case probes or structural analyses, not complete per-function acceptance suites.

## Runtime and Oracle status

Run #581 (ID 51332788738; source commit aab6406972044428e6981d88fd54c68876e7bdb9) recorded 233 SUT_EXECUTED and 17 CONTROL_OBSERVED. Its Oracle boundary recorded 249 NOT_REGISTERED and one ENGINEERING_REFERENCE_EXECUTED. Independent Auditor verdicts: 0. Semantic verdicts: 0. Owner acceptance: 0.

The Engineering reference Oracle for DEP-01 is not an Independent Auditor verdict. A successful adapter assertion or a textual pass/fail oracle in the register does not establish an independent oracle implementation.

## Required next work

1. Independent Auditor must validate all 250 source-derived function references and the 166 explicit sub-scenarios against exact pinned code, fixtures and runtime evidence.
2. The Auditor must identify missing positive, negative, boundary, mutation, persistence and recovery scenarios per actual function/requirement, without assuming the existing test method is sufficient.
3. Build independently derived Oracle implementations and expected-result sets for all cases where authority permits. Keep cases blocked where source semantics, owner decisions or production trust authority remain unresolved.
4. Re-run all cases on an exact commit and bind each result to function reference, scenario ID, fixture hash, source blob, SUT output, Oracle output and Auditor verdict.
5. Keep DEP-01 production-storage and external-authority limitations explicit.

## Protected boundaries

No changes to NCGS Rev0.3.2, Frozen Master Test Register v0.3.2, main, normative mode or General Phase B. This report and its crosswalk do not authorize merge or Level 4 acceptance.

**Candidate crosswalk blob:** e9b5627bcb7ece5b124f63cc5cefb658f449fe2c
