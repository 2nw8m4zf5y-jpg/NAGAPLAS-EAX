# NCVES Level 8 — Cross-Chat Handoff v0.2

Mission: NCVES-L8-AUTONOMOUS-CONTRACT-RESEARCH-001  
Status: L8_DEVELOPMENT_IN_PROGRESS_DEPENDENCIES_BLOCKED  
Level 8 branch: `engineering/ncves-l8-autonomous-contract-research-20261220`  
Upstream branch: engineering/ncves-audit015-f022-f023-level4-20261220  
Current upstream SHA: e3bcb669516a0c0baffee960bd1f73497ffce58f
Current L8 branch HEAD after reconciliation: 246136baf0110a0082eb61173b583b4deee5adcd
Reconciliation receipt: L8_RECONCILIATION_RECEIPT_v0.1.md

## Recovery

1. Read the current L8 branch ref and exact HEAD.
2. Read the latest version of all twelve mandatory Level 8 records.
3. Preserve baseline v0.1 as a historical snapshot; read reconciliation v0.1 for current Level 1–3 state.
4. Verify Run #325 on exact SHA e3bcb669516a0c0baffee960bd1f73497ffce58f.
5. Keep Level 4 PARTIALLY_IMPLEMENTED: independent verdicts 0/250, locator verdicts 0/17, trust root unavailable.
6. Read L8_LEVEL4_85_84_RECONCILIATION_v0.1.json. The 84 general SUT cases are listed there; DEP-01 is separately tracked as the 85th case.
7. Do not exclude DEP-01 from independent review: the frozen register sets independent_oracle_required=true for all 85 SUT cases.
8. Preserve target 84 and register flags 85; final acceptance denominator requires owner clarification.
9. Continue with L8-WP-003, security threat model, using synthetic NCVES-owned fixtures only.
10. No real contract ingestion until an explicit owner-selected source identity and scope are recorded.

Current blockers: production Auditor trust root and separate evidence registry unavailable; independent semantic verdicts 0/250 and locator verdicts 0/17; Levels 5–7 incomplete; main ruleset #30025420 lacks required status checks; 84/85 denominator requires owner clarification.

Repository records in ncves/level8 are authoritative for Level 8 state. EAX raw archive records are authoritative for visible conversation history. Do not restart, overwrite, infer, or claim completion.

## Security baseline (2026-12-20)
- Threat model: L8_SECURITY_THREAT_MODEL_v0.1.md (18 threats).
- Control matrix: L8_SECURITY_CONTROL_MATRIX_v0.1.json (20 controls, 22 tests).
- Status: DESIGN_DEFINED / IMPLEMENTATION_INCOMPLETE / NOT_PRODUCTION_APPROVED.
- Next package: L8-WP-004, architecture and versioned data contracts.
- No parser sandbox, lease/fencing runtime, external Auditor trust root or WORM registry is claimed implemented.

Security publication commit: bebd07bf14ed07befc9b3953b8e0848603413f9b; read-back verified 8/8 files and all 6 JSON records parsed. Next package: L8-WP-004.

## Architecture package (2026-12-20)
- Architecture specification, data-contract design, API specification, event model, failure/recovery, compatibility, migration and capacity benchmark specs are published as v0.1 drafts.
- Operational runbook, Auditor handoff and Owner acceptance specs are published as v0.1 drafts.
- All are SPECIFIED_NOT_IMPLEMENTED until schema validation and implementation.
- Current phase: 5, architecture and data contracts.
- Next: implement versioned JSON schemas and a validator without modifying registry.schema v0.1.0.

Architecture package commit: b43c561658eafd0e69aa3e50b5bc0334bedec711; read-back verified 16/16 files. API YAML syntax has not yet been machine-validated. Phase 5 remains IN_PROGRESS pending versioned JSON schemas and schema validator.
