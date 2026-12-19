# NCVES AC-001 — Independent oracle candidate v0.1

Classification: NON-NORMATIVE ENGINEERING EVIDENCE
Status: IMPLEMENTED / CI PASS / GIGACHAT INDEPENDENT REVIEW PENDING
NCVES acceptance: NOT ISSUED

## Scope

- Case: NCVES-RM-AC-001
- Requirement: NCGS-AC-001
- SUT: `ncves.engine.ncgs_conformance.validate_contract_index`
- Original SUT regression method: `NCGSTraceabilityAndIdentityTests.test_contract_index_rejects_duplicate_revision_and_multiple_current`
- Independent oracle: `ncves.independent_oracles.ac001_contract_index.independent_contract_index_errors`
- Differential tests: `ncves/tests/test_ac001_independent_oracle.py` (6 tests)

## Independence design

The oracle is implemented in a separate module and imports no production SUT code. It uses sorted grouping for duplicate identity pairs and Counter aggregation for current-record counts. The production implementation uses a seen-pair set and a per-contract increment loop. The differential tests execute the SUT and compare its output with the independently calculated oracle output.

## Exact registered test vector

```python
records = [
    {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
    {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
    {"contract_id": "C-1", "revision": "2.0", "is_current_revision": True},
]
```

Expected error set:
- `DUPLICATE_CONTRACT_REVISION:C-1:1.0`
- `MULTIPLE_CURRENT_REVISIONS:C-1`

The oracle also checks non-current duplicates, distinct current revisions, literal-boolean semantics, missing identity fields and input-order invariance.

## CI evidence

- NCVES preflight Run #214: `50462909102`, SUCCESS on code SHA `b424aec80a7252de3115739cfa2b88c14ea44f1f`.
- Preflight regression tests: 81/81 PASS.
- Registry integration tests: 89/89 PASS, including all six AC-001 differential-oracle tests.
- Frozen structural preflight: 250/250 PASS. This is not 250 SUT executions.

## Source-mapping issue requiring independent review

The exact NCGS source snapshot blob is `2eab2b84e087d60aba96e736aa000d7ae119d95d`.

- §11.2, lines 383-386: contract index includes current revision and lifecycle state.
- §8.1, line 266: each contract has exactly one current lifecycle state.
- Acceptance criteria, lines 588-589: NCGS-AC-001 says each contract has a unique stable ID and revision; NCGS-AC-002 separately says each contract has one current lifecycle state.

The existing AC-001 test method additionally asserts that multiple current revisions are invalid. The cited AC-001 sentence does not explicitly state that invariant. The independent review must determine whether this is a justified derived invariant, whether it belongs under AC-002, or whether the current AC-001 test overreaches its source mapping. No verdict is preselected.

## Current boundary

This oracle candidate does not change the frozen register, normative source, production SUT, or runner. It is not counted as an independent oracle result until CI evidence and a read-only independent review are complete. No NCVES acceptance or owner approval is inferred.


## GigaChat implementation review attempt 1

- Issue #185, fallback Run #156 (`50463329459`), exact commit `83e7cd16161313d42f123f4b74f8b264c7730c38`.
- Bridge regression suite passed before the read-only GigaChat call.
- The independent review was NOT ACCEPTED because one citation range covered 45 lines in `AC001_TESTS_PART1_v0.1.py`, exceeding the 40-line quality limit. No oracle verdict was issued.
- Retry packet compacts that test excerpt to 40 lines; no test logic is changed.


## GigaChat review outcome (append-only checkpoint)

- Issue #185, Run #161 (`50463734753`), exact commit `60806b1cec002ff764fd7c6e0d4e368270887dec`.
- Read-only implementation review generated; output quality gate passed.
- GigaChat confirmed that the oracle and SUT both implement the multiple-current-revision check and that the differential tests cover the supplied vectors.
- GigaChat left algorithmic independence as HYPOTHESIS and source mapping as UNDERSPECIFIED. It did not issue a per-case oracle verdict.
- Result: computational MATCH; source-semantic mapping INSUFFICIENT; formal NCVES acceptance NOT ISSUED.
- Exact report preserved at `ncves/roadmap-rev03/evidence/NCVES_AC001_GIGACHAT_IMPLEMENTATION_REVIEW_v0.1.md`.
