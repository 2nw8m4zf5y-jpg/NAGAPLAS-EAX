# NCVES Roadmap Rev0.2 Audit Findings Remediation Register v0.1
**Status:** DRAFT / NOT APPROVED. Dispositions are not independent closure.

| Finding | Severity | Required correction | Current disposition | Status |
|---|---|---|---|---|
| NCVES-RM-AUD-001 | HIGH | Specific phase/Gate contracts with entry/exit, tests, objective oracles, recovery and stop conditions | v0.2 Phase/Gate specification now has distinct purpose, activities, inputs/outputs, Gate oracles and fail-closed closure rules | IMPLEMENTED_NOT_VERIFIED; tests NOT EXECUTED |
| NCVES-RM-AUD-002 | HIGH | Clause-/obligation-level NCGS coverage including CG-09/10 | 138 source-line candidates, 85 headings, 27 amendment headings, 10 CG and 22 AC targets; semantic atomization and final component assignment remain | PARTIALLY REMEDIATED; NOT VERIFIED |
| NCVES-RM-AUD-003 | HIGH | v1.0/v2.2 ID and scope collision | Versioned namespaces, 20-component and 12-Gate comparison; active mandate selection remains owner decision | OWNER DECISION REQUIRED |
| NCVES-RM-AUD-004 | MEDIUM | NCGS §6 non-strict dependency-cycle alternative | Strict, staged/bootstrap and owner-justified non-strict scenarios specified | IMPLEMENTED_NOT_VERIFIED; tests NOT EXECUTED |
| NCVES-RM-AUD-005 | MEDIUM | Exact source commit/blob and source-drift pins | Source baseline v0.2 captures live PR/ref state and exact source pins; retrieval time recorded only where exposed | IMPLEMENTED_NOT_VERIFIED |
| NCVES-RM-AUD-006 | MEDIUM | EAX findings and Gate 9 linked to roadmap | Both persistence audits, bootstrap audit, roadmap audit, traceability and test catalog in EAX evidence intake | IMPLEMENTED_NOT_VERIFIED |
| NCVES-RM-AUD-007 | MEDIUM | Complete 20-component mappings | Dedicated component specification includes purpose, inputs, outputs, interfaces, phase/Gate/test/evidence and completion rules; active mapping still mandate-dependent | PARTIALLY REMEDIATED; NOT VERIFIED |
| NCVES-RM-AUD-008 | MEDIUM | Finite criterion-specific tests and independent oracles | 246 stable IDs retained; v0.2 test register adds category-specific fixtures/procedures/oracles | IMPLEMENTED_NOT_VERIFIED; all tests NOT EXECUTED |
| NCVES-RM-AUD-009 | MEDIUM | Correct canonical folder authority | Rev0.2 states proposed location pending owner approval and merge; PR #8 remains open | IMPLEMENTED_NOT_VERIFIED |
| NCVES-RM-AUD-010 | MEDIUM | Revision-specific AC-018 path | §24.10 one-time Rev0.2.0 exception not reused; Rev0.3.2 sequence remains blocked if ambiguous | OWNER DECISION REQUIRED |

## EAX blockers retained
F-NCVES-PERSIST-007 HIGH/OPEN/REPORTED; F-NCVES-PERSIST-008 HIGH/OPEN/REPORTED; AUD-TEST-001 REPORTED/NOT CLOSED; Gate 9@mandate-v2.2 BLOCKED/NOT PASSED. No roadmap text or authoring test closes these implementation findings.
