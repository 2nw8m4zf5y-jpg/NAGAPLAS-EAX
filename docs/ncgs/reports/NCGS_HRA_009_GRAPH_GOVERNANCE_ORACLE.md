# HRA-009 — NCGS §24.2 graph governance and lifecycle impact oracle

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-015
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Status: RESEARCH ORACLE EXTENSION / PARTIAL COVERAGE / NOT PRODUCTION-VERIFIED

## 1. Coverage gap

The existing relation oracle covers dangling source/target requirement references, exact target revisions, duplicate relation IDs, relation vocabulary and HARD_PREREQUISITE SCC/self-loop detection. It does not cover the remaining explicit §24.2 obligations:
- supersession cycles;
- reciprocal parent/child links where a relation type requires reciprocity;
- hard-prerequisite target readiness and approved-bootstrap exception;
- lifecycle impact for WITHDRAWN, SUPERSEDED and DEPRECATED targets;
- linked conflict outputs and activation/release blocking;
- proof that impact analysis does not silently rewrite dependent lifecycle state.

These are recorded as NCGS-F-015, an audit-evidence/validator-completeness gap. The source contract itself remains normative; no text was changed.

## 2. Candidate oracle

Added `.github/scripts/ncgs_graph_governance_oracle.py`:
- `validate_graph_governance` extends the existing relation oracle with supersession-cycle detection, configurable reciprocal relation types and hard-prerequisite readiness. A non-ACTIVE hard prerequisite target is unresolved unless the exact edge appears in an externally supplied owner-approved bootstrap set.
- Reciprocity is parameterized by `reciprocal_relation_types`. The current NCGS does not enumerate which relation types require reciprocity, so the oracle deliberately does not assume that INTERFACES_WITH or CONFLICTS_WITH is reciprocal by default.
- `analyze_lifecycle_impact` emits deterministic conflict records for active dependents when a target becomes WITHDRAWN, SUPERSEDED or DEPRECATED. INFORMS edges are excluded as non-normative.
- WITHDRAWN always blocks active dependents still referencing the target.
- SUPERSEDED blocks active dependents unless an explicit approved migration to a compatible ACTIVE successor is supplied.
- DEPRECATED produces MIGRATION_REQUIRED before sunset only when an approved migration path exists; missing path, missing date inputs or reached sunset fail closed as BLOCKING.
- `activation_or_release_blocked` returns true while an OPEN BLOCKING conflict exists.
- Impact analysis returns records only and never mutates lifecycle states.

## 3. Tests

Added `.github/scripts/test_ncgs_graph_governance_oracle.py` (20 test methods):
- supersession cycle and self-loop detection, including exact cycle membership without downstream tail false positives;
- no false supersession-cycle classification for other relation types;
- explicit reciprocity policy, missing reciprocal edge and valid reversed endpoint pair;
- HARD_PREREQUISITE target ACTIVE requirement and exact approved-bootstrap exception;
- WITHDRAWN active-dependent conflict and INFORMS exception;
- SUPERSEDED migration and ACTIVE successor checks;
- DEPRECATED migration-required / immediate block / sunset block / missing-date fail-closed;
- no lifecycle mutation;
- activation/release block semantics.

## 4. Explicit limits and owner-controlled policy

- Which relation types require reciprocity is not specified in the current source; caller must supply the policy set. No relation type is silently declared reciprocal.
- Compatibility of a successor and validity of an approved migration record are externally asserted inputs; this oracle does not prove semantic compatibility.
- The exact meaning of unresolved non-HARD_PREREQUISITE normative dependencies remains underspecified. Current extension verifies exact target references and applies the explicit ACTIVE gate only to HARD_PREREQUISITE.
- Approved bootstrap edges and owner decisions are trusted inputs, not cryptographically verified.
- Conflict records are returned as deterministic data; append-only persistence, conflict-event chaining and requirement-risk projection are not implemented.
- The oracle does not perform registry concurrency control, transactionality or activation authorization.

## 5. Verdict

PROVEN: current research oracle did not yet cover the full §24.2 validator obligation set.
CANDIDATE IMPLEMENTED: supersession cycle, configurable reciprocity, hard-prerequisite readiness, lifecycle impact and fail-closed activation/release blocking.
NOT PROVEN: production graph registry integration, trusted migration/authority evidence, persistent append-only conflict events and a complete policy for reciprocal relation types / non-hard dependency resolution.

No Documents files changed.

## 6. Exact-head CI result

On EAX head `f7f45bacafd7fbe7733afa06343fb7c938eceea2`:
- Push run `49177256815`, job `151281525860`: SUCCESS; 332 tests in 0.726s.
- PR run `49177263838`, job `151281549326`: SUCCESS; 342 tests in 0.889s.
- All 20 graph-governance tests passed in both.
- PR merge checkout `df1d352f9e621ee8d19e920c4f262943bae1c057`, parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `f7f45bacafd7fbe7733afa06343fb7c938eceea2`; Git Data API confirms.

## 7. Corrected-fixture exact-head CI

On EAX head `08ee40cc12e8eb64de1e7af4c814e339c3bb6b23`:
- Push run `49177495876`, job `151282293072`: SUCCESS; 332 tests in 0.568s.
- PR run `49177499960`, job `151282306410`: SUCCESS; 342 tests in 0.890s.
- All 20 graph-governance tests passed.
- Supersession fixtures use valid requirement endpoints; no unrelated dangling-reference errors.
- PR merge checkout `cdd1097eae92d7d7da32150e0a07f90dcdba766c`, parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `08ee40cc12e8eb64de1e7af4c814e339c3bb6b23`; Git Data API confirms.

