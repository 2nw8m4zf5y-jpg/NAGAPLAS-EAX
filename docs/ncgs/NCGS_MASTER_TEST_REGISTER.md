# NCGS Master Test Register

Register ID: NCGS-MTR-001
Revision: 0.1.2
Scope: finite tranche 1 — normative hash identity and lifecycle transition semantics
Status: DRAFT / NOT FROZEN

| Test ID | Class | Finding | Fixture / action | Expected result | Oracle | Result / execution scope |
|---|---|---|---|---|---|---|
| NCGS-T-001 | MANDATORY | F-002 | Exhaust state × defined event × target combinations | Only the 19 §24.3 rows pass | Independent literal transition matrix | PASS — EAX local exact-content run; schema row matrix also PASS in Documents CI |
| NCGS-T-002 | MANDATORY | F-002 | DRAFT / approve / ACTIVE | Rejected by schema and semantic oracle | JSON Schema + semantic oracle | PASS — EAX local and Documents CI |
| NCGS-T-003 | MANDATORY | F-003 | INITIALIZE null→DRAFT, sequence 1, no parent hash | Accepted only under candidate policy | Schema + oracle | PASS — EAX local and Documents CI |
| NCGS-T-004 | MANDATORY | F-003 | INITIALIZE null→ACTIVE | Rejected | Schema + oracle | PASS — EAX local and Documents CI |
| NCGS-T-005 | MANDATORY | F-003 | TRANSITION_REJECTED ACTIVE→DRAFT | Rejected; state remains ACTIVE | Schema + oracle | PASS — EAX local and Documents CI |
| NCGS-T-006 | MANDATORY | F-002 | Approval with open BLOCKING conflict | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-007 | MANDATORY | F-002 | AI/MIXED approval without valid human attestation | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-008 | MANDATORY | F-002 | Activation without valid baseline or hard prerequisites | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-009 | MANDATORY | F-002 | Timeout escalation without exceeded SLA or required refs | Rejected; no state change | Guard oracle | PASS — EAX local only |
| NCGS-T-010 | MANDATORY | F-002 | Deprecation without owner/sunset/migration path | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-011 | MANDATORY | F-002 | Supersession without active successor and migration records | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-012 | MANDATORY | F-002 | Withdraw APPROVED without impact record | Rejected | Guard oracle | PASS — EAX local only |
| NCGS-T-013 | MANDATORY | F-001 | Change approval status only | Normative spec_hash remains unchanged because status is external | Exact-byte hash comparison | NOT EXECUTED |
| NCGS-T-014 | MANDATORY | F-001 | Change normative text | New revision and spec_hash required | Exact-byte hash comparison | NOT EXECUTED |
| NCGS-T-015 | MANDATORY | F-004 | AC-022 pilot baseline before AC-018 approved baseline | Provisional manifest distinguishable and non-active | Adoption-path inspection / pilot fixture | NOT EXECUTED |

## Exact test runs

- EAX local run NCGS-LIFECYCLE-LOCAL-001: 15 test methods PASS; 972 state/event/target combinations; local-only; Python 3.13.5 / jsonschema 4.26.0. Full stdout/stderr caveat is retained in docs/ncgs/evidence/NCGS_LIFECYCLE_LOCAL_001.txt.
- Documents PR run 49139424769 on exact commit aa230554a5ca307fe2f27337c8ec973f37d53bbc: SUCCESS; 12 tests in 0.213 seconds.
- Documents push run 49139419114 on the same exact commit: SUCCESS; 12 tests in 0.157 seconds.
- Documents CI tests schema and contract structure only. It does not execute the EAX semantic guard oracle or append-only event-chain/hash verifier.

This register is not frozen. NCGS-AC-016 remains NOT EXECUTED because event-chain integrity and full semantic/authority checks are incomplete.
