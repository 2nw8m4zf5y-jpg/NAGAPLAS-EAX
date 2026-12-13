# NCGS Master Test Register

Register ID: NCGS-MTR-001
Revision: 0.1.1
Scope: finite tranche 1 — normative hash identity and lifecycle transition semantics
Status: DRAFT / NOT FROZEN

| Test ID | Class | Finding | Fixture / action | Expected result | Oracle | Result |
|---|---|---|---|---|---|---|
| NCGS-T-001 | MANDATORY | F-002 | Exhaust all state × defined event × target combinations | Only the 19 §24.3 rows pass | Independent literal transition matrix | PASS — 972 combinations |
| NCGS-T-002 | MANDATORY | F-002 | DRAFT / approve / ACTIVE | Rejected by candidate schema and oracle | JSON Schema + semantic oracle | PASS |
| NCGS-T-003 | MANDATORY | F-003 | INITIALIZE null→DRAFT, sequence 1, no parent hash | Accepted only under candidate policy | Schema + oracle | PASS |
| NCGS-T-004 | MANDATORY | F-003 | INITIALIZE null→ACTIVE | Rejected | Schema + oracle | PASS |
| NCGS-T-005 | MANDATORY | F-003 | TRANSITION_REJECTED ACTIVE→DRAFT | Rejected; state remains ACTIVE | Schema + oracle | PASS |
| NCGS-T-006 | MANDATORY | F-002 | Approval with open BLOCKING conflict | Rejected | Guard oracle | PASS |
| NCGS-T-007 | MANDATORY | F-002 | AI/MIXED approval without valid human attestation | Rejected | Guard oracle | PASS |
| NCGS-T-008 | MANDATORY | F-002 | Activation without valid baseline or hard prerequisites | Rejected | Guard oracle | PASS |
| NCGS-T-009 | MANDATORY | F-002 | Timeout escalation without exceeded SLA or required refs | Rejected; no state change | Guard oracle | PASS |
| NCGS-T-010 | MANDATORY | F-002 | Deprecation without owner/sunset/migration path | Rejected | Guard oracle | PASS |
| NCGS-T-011 | MANDATORY | F-002 | Supersession without active successor and migration records | Rejected | Guard oracle | PASS |
| NCGS-T-012 | MANDATORY | F-002 | Withdraw APPROVED without impact record | Rejected | Guard oracle | PASS |
| NCGS-T-013 | MANDATORY | F-001 | Change approval status only | Normative spec_hash remains unchanged because status is external | Exact-byte hash comparison | NOT EXECUTED |
| NCGS-T-014 | MANDATORY | F-001 | Change normative text | New revision and spec_hash required | Exact-byte hash comparison | NOT EXECUTED |
| NCGS-T-015 | MANDATORY | F-004 | AC-022 pilot baseline before AC-018 approved baseline | Provisional manifest distinguishable and non-active | Adoption-path inspection / pilot fixture | NOT EXECUTED |

Local execution record NCGS-LIFECYCLE-LOCAL-001: 15 test methods PASS; this covers T-001 through T-012 plus three additional schema-gap/guard tests. It does not cover T-013 through T-015. Environment and stderr limitation are recorded in docs/ncgs/evidence/NCGS_LIFECYCLE_LOCAL_001.txt.

No test is PASS unless executed with retained evidence. This register is not frozen and does not imply other NCGS criteria are satisfied.
