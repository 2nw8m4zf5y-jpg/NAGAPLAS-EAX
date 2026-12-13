# NCGS Master Test Register

Register ID: NCGS-MTR-001
Revision: 0.1.0
Scope: finite tranche 1 — normative hash identity and lifecycle transition semantics
Status: DRAFT / NOT FROZEN

| Test ID | Class | Finding | Fixture / action | Expected result | Oracle | Initial status |
|---|---|---|---|---|---|---|
| NCGS-T-001 | MANDATORY | F-002 | Exhaust all state × defined event × target combinations | Only the 19 §24.3 rows pass | Independent literal transition matrix | READY FOR EXECUTION |
| NCGS-T-002 | MANDATORY | F-002 | DRAFT / approve / ACTIVE | Rejected by candidate schema and oracle | JSON Schema + semantic oracle | READY FOR EXECUTION |
| NCGS-T-003 | MANDATORY | F-003 | INITIALIZE null→DRAFT, sequence 1, no parent hash | Accepted only under candidate policy | Schema + oracle | READY FOR EXECUTION |
| NCGS-T-004 | MANDATORY | F-003 | INITIALIZE null→ACTIVE | Rejected | Schema + oracle | READY FOR EXECUTION |
| NCGS-T-005 | MANDATORY | F-003 | TRANSITION_REJECTED ACTIVE→DRAFT | Rejected; state remains ACTIVE | Schema + oracle | READY FOR EXECUTION |
| NCGS-T-006 | MANDATORY | F-002 | Approval with open BLOCKING conflict | Rejected | Guard oracle | READY FOR EXECUTION |
| NCGS-T-007 | MANDATORY | F-002 | AI/MIXED approval without valid human attestation | Rejected | Guard oracle | READY FOR EXECUTION |
| NCGS-T-008 | MANDATORY | F-002 | Activation without valid baseline or hard prerequisites | Rejected | Guard oracle | READY FOR EXECUTION |
| NCGS-T-009 | MANDATORY | F-002 | Timeout escalation without exceeded SLA | Rejected; no state change | Guard oracle | READY FOR EXECUTION |
| NCGS-T-010 | MANDATORY | F-002 | Deprecation without owner/sunset/migration path | Rejected | Guard oracle | READY FOR EXECUTION |
| NCGS-T-011 | MANDATORY | F-002 | Supersession without active successor and migration records | Rejected | Guard oracle | READY FOR EXECUTION |
| NCGS-T-012 | MANDATORY | F-002 | Withdraw APPROVED without impact record | Rejected | Guard oracle | READY FOR EXECUTION |
| NCGS-T-013 | MANDATORY | F-001 | Change approval status only | Normative spec_hash remains unchanged because status is external | Exact-byte hash comparison | READY FOR EXECUTION |
| NCGS-T-014 | MANDATORY | F-001 | Change normative text | New revision and spec_hash required | Exact-byte hash comparison | READY FOR EXECUTION |
| NCGS-T-015 | MANDATORY | F-004 | AC-022 pilot baseline before AC-018 approved baseline | Provisional manifest distinguishable and non-active | Adoption-path inspection / pilot fixture | NOT EXECUTED |

No test is PASS until executed with retained evidence. This register is not frozen and does not imply other NCGS criteria are satisfied.
