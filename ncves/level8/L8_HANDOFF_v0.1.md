# NCVES Level 8 — Cross-Chat Handoff

Mission: NCVES-L8-AUTONOMOUS-CONTRACT-RESEARCH-001  
Status: L8_DEVELOPMENT_IN_PROGRESS_DEPENDENCIES_BLOCKED  
Level 8 branch: `engineering/ncves-l8-autonomous-contract-research-20261220`  
Baseline parent branch: engineering/ncves-audit015-f022-f023-level4-20261220  
Baseline source SHA: `8b9fcc966409a896888649954861f8577fd90204`  
Publication commit: e7365e80f0f1df731cc19ff2e9e62ebb0bf1c3f5 (read-back verified: 13/13 files and Git blob SHAs).

## Recovery order

1. Read the current Level 8 branch ref and exact HEAD.
2. Read all twelve mandatory Level 8 records.
3. Verify their Git blob SHAs and compare saved source SHA with the live base branch.
4. Read PR #211 and check whether its base branch has changed.
5. Read exact-SHA NCVES Actions runs after 8b9fcc; do not assume Run #322 passed.
6. Diagnose the Level-3 249/250 failure from the artifact before integration claims.
7. Preserve frozen register v0.3.2 and execution classes 85/17/148.
8. Keep independent semantic verdicts at 0/250 and locator verdicts at 0/17 until the Auditor actually issues them.
9. Continue with L8-WP-003 (security threat model) after baseline publication is verified.
10. Use synthetic NCVES-owned datasets only until an explicit owner-selected real contract source is recorded.

Repository records in `ncves/level8/` are authoritative for Level 8 progress. EAX raw conversation records are authoritative for visible conversation history. Neither replaces the other.

Current blockers: Level-3 Run #322 failed one case; production Auditor trust root and separate evidence registry unavailable; main ruleset #30025420 lacks required status checks; Level 4 semantic acceptance 0/250 and locator verdicts 0/17; Levels 5–7 not complete; bootstrap architecture and mandate remain research/not approved.

Do not restart the mission, overwrite history, promote historical CI to current HEAD, invent evidence or claim completion. Append corrections and new revisions.
