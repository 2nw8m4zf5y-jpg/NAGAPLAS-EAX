# NCVES-CR-REV03-PHASE-GATE-SPEC-BINDING-003

**Status:** DRAFT / ENGINEERING PROPOSED / OWNER DECISION REQUIRED  
**Affected frozen baseline:** NCVES Rev0.3.2 test register blob d741c5604ab8c32c03fa821eda8a22b6624bafe9  
**Successor candidate:** NCVES Rev0.3.4 candidate (NOT APPROVED / NOT FROZEN)  
**Scope:** 14 PHASE tests, 12 GATE tests, and readiness classification for GOV-001…003.

## Discovery

The Rev0.3 roadmap explicitly delegates detailed phase/Gate acceptance to the EAX file ncves/roadmap-rev02/NCVES_PHASE_GATE_ACCEPTANCE_SPEC_v0.2.md. The frozen Rev0.3.2 register binds PHASE/GATE tests only to the roadmap source and uses generic expected-output/pass-oracle wording. The detailed specification was absent from the source snapshot manifest and was not source-bound by those tests.

The readiness matrix v0.7 also classifies GOV-001…003 as C_SPECIFICATION_BLOCKED while their records already state ENGINEERING_SPECIFIED_PENDING_AUDITOR and contain specific procedures, expected outputs, pass/fail oracles and blocked conditions. That classification contradicts the records' own specification status.

## Proposed correction

1. Add exact source identity for the detailed Phase/Gate specification: repository 2nw8m4zf5y-jpg/NAGAPLAS-EAX; path ncves/roadmap-rev02/NCVES_PHASE_GATE_ACCEPTANCE_SPEC_v0.2.md; commit c8e2655b1bdcfde2eec54f4d8671d011a280a33c; blob 9c203d4d1f5612e6d57e73712152ca579c88affd; status DRAFT / NOT APPROVED.
2. Add exact read-back snapshot under ncves/roadmap-rev03/sources/SRC-NCVES-PHASE-GATE-SPEC-v0.2.md.
3. Create source snapshot manifest v0.2 while preserving v0.3.1 and v0.3.2 register lineage.
4. Add the supplemental source binding to all 26 PH/GATE records in candidate register v0.3.4.
5. Replace generic PH/GATE procedures and oracles with the exact phase/Gate-specific fields extracted from the pinned specification.
6. Reclassify the 21 PH/GATE records previously in C and the 3 already-specified GOV records to F_AUDITOR_VERIFICATION_REQUIRED in candidate readiness/disposition matrices v0.8. The 5 externally blocked Gate records remain in D.

## Identity and immutability

- All 250 test IDs are preserved.
- No execution status is changed; affected records remain NOT EXECUTED.
- No functional PASS is claimed.
- Frozen register v0.3.2 remains unchanged.
- Candidate v0.3.3 remains preserved as predecessor.
- Candidate v0.3.4 remains DRAFT / NOT APPROVED / NOT FROZEN.
- The Phase/Gate specification remains DRAFT / NOT APPROVED and does not create normative authority.
- Independent Auditor review remains mandatory.

## Expected readiness disposition

A_READY_NOW 0; B_AFTER_FIXTURE_CREATION 0; C_SPECIFICATION_BLOCKED 0; D_EXTERNAL_CAPABILITY_BLOCKED 53; E_OWNER_DECISION_REQUIRED 34; F_AUDITOR_VERIFICATION_REQUIRED 163. Functional execution remains 1/250 and independent CI verification remains 0/250.

This change does not authorize phase closure, Gate PASS, owner approval, NCGS activation, Normative Mode, or a register freeze.
