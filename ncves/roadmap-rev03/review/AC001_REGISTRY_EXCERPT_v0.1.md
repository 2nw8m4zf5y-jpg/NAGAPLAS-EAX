# Oracle registry excerpt
Registry: NCVES_REV03_INDEPENDENT_ORACLE_REGISTRY_v0.1.json
Case: NCVES-RM-AC-001
Requirement: NCGS-AC-001
Oracle: NCVES-ORACLE-AC-001-REF-001
Status: CI_PASS_PENDING_GIGACHAT_REVIEW
Computational result: MATCH
CI Run #214: 50462909102, SUCCESS
- Preflight regression tests: 81/81 PASS
- Registry integration tests: 89/89 PASS
- New differential oracle tests: 6/6 PASS
- Frozen structural preflight: 250/250 PASS (not 250 SUT executions)

Known semantic issue:
The existing test method asserts MULTIPLE_CURRENT_REVISIONS in addition to duplicate ID+revision. The cited AC-001 criterion says unique stable ID and revision. AC-002 separately concerns one current lifecycle state. The independent reviewer must determine whether MULTIPLE_CURRENT_REVISIONS is supported, belongs under AC-002, or is an unsupported derived invariant.

No formal NCVES acceptance or owner approval is issued.
