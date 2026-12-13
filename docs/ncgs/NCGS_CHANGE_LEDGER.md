# NCGS Change Ledger

Mission: NAGAPLAS-NCGS-AUDIT-001
Rule: append-only. A later correction never deletes an earlier finding or failed attempt.

| Change ID | Finding / question | Current state | EAX evidence | Documents source change | Sync status | Owner decision |
|---|---|---|---|---|---|---|
| NCGS-CHG-001 | Separate mutable lifecycle/approval state from normative spec_hash bytes | VERIFIED | F-001; source snapshot; hash identity counterexample | PATCH PREPARATION PENDING | SYNC_PENDING | OWNER REVIEW REQUIRED |
| NCGS-CHG-002 | Enforce complete lifecycle transition matrix | TESTING | F-002; candidate schema; independent oracle and tests | PATCH PREPARATION PENDING | SYNC_PENDING | OWNER REVIEW REQUIRED |
| NCGS-CHG-003 | Define INITIALIZE and TRANSITION_REJECTED semantics | PROPOSED | F-003; candidate policy and oracle | PATCH PREPARATION PENDING | SYNC_PENDING | OWNER REVIEW REQUIRED |
| NCGS-CHG-004 | Clarify AC-018/AC-022 bootstrap and Rev0.3 adoption path | INVESTIGATING | F-004; source §§19, 24.10, 26.7, 27 | NO PATCH YET | NOT READY | OWNER REVIEW IF POLICY CHOICE REQUIRED |
| NCGS-CHG-005 | Define nested-schema extension/strictness policy | INVESTIGATING | F-005; schema structural scan | NO PATCH YET | NOT READY | OWNER REVIEW IF COMPATIBILITY POLICY REQUIRED |

Allowed states: DISCOVERED, INVESTIGATING, PROPOSED, TESTING, VERIFIED, READY_FOR_DOCUMENTS, APPLIED_TO_DOCUMENTS, SYNC_VERIFIED, OWNER_REVIEW, APPROVED, REJECTED, SUPERSEDED, BLOCKED.
