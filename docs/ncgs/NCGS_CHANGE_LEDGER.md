# NCGS Change Ledger

Mission: NAGAPLAS-NCGS-AUDIT-001
Rule: append-only. A later correction never deletes an earlier finding or failed attempt.

| Change ID | Finding / question | Current state | EAX evidence | Documents source change | Sync status | Owner decision |
|---|---|---|---|---|---|---|
| NCGS-CHG-001 | Separate mutable lifecycle/approval state from normative spec_hash bytes | SYNC_VERIFIED | F-001; source snapshot; hash identity counterexample | Rev0.3.1 §27/§28 applied in PR #4; source blob 3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c | SYNC_VERIFIED — PR branch read-back | OWNER REVIEW REQUIRED; NOT APPROVED |
| NCGS-CHG-002 | Enforce complete lifecycle transition matrix | SYNC_VERIFIED | F-002; candidate schema; EAX oracle; 15 local tests | Schema/test applied in PR #4; schema blob e512cb71acb13de45d93275512c12441358e8c4d; test blob b589e8473ec5f8ab8d36e18f4ff1934b7d3920c8 | SYNC_VERIFIED — PR branch read-back and 12/12 CI | OWNER REVIEW REQUIRED; NOT APPROVED |
| NCGS-CHG-003 | Define INITIALIZE and TRANSITION_REJECTED semantics | SYNC_VERIFIED | F-003; candidate policy; EAX local tests | Rev0.3.1 §28.1 and transition schema in PR #4 | SYNC_VERIFIED — PR branch read-back and 12/12 CI | OWNER REVIEW REQUIRED; NOT APPROVED |
| NCGS-CHG-004 | Clarify AC-018/AC-022 bootstrap and Rev0.3 adoption path | INVESTIGATING | F-004; source §§19, 24.10, 26.7, 27 | NO PATCH YET | NOT READY | OWNER REVIEW IF POLICY CHOICE REQUIRED |
| NCGS-CHG-005 | Define nested-schema extension/strictness policy | INVESTIGATING | F-005; schema structural scan | NO PATCH YET | NOT READY | OWNER REVIEW IF COMPATIBILITY POLICY REQUIRED |

Allowed states: DISCOVERED, INVESTIGATING, PROPOSED, TESTING, VERIFIED, READY_FOR_DOCUMENTS, APPLIED_TO_DOCUMENTS, SYNC_VERIFIED, OWNER_REVIEW, APPROVED, REJECTED, SUPERSEDED, BLOCKED.
