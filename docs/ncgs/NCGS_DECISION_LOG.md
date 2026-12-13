# NCGS Decision Log

## D-001 — Preserve the existing NCGS source artifact
Decision: use contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md in Documents PR #4 as the current normative proposal source.
Basis: live source and PR were inspected; user mandate forbids creating an alternative main NCGS.
Status: OBSERVED BASELINE / CONTINUITY DECISION. Does not approve the document.

## D-002 — Separate research and normative repositories
Decision: EAX stores source snapshots, findings, candidate schemas, validators, tests, evidence, registers and handoff. Documents retains the normative NCGS source.
Basis: current owner mandate.
Status: OWNER-DIRECTED.

## D-003 — Keep ADR-006 and NCGS workstreams separate
Decision: this auditor stream researches NCGS; ADR-006 engineering continues separately. Do not treat proposed NCGS clauses as binding on ADR-006 until an exact NCGS revision is owner-approved and cross-contract alignment is performed.
Basis: archived owner decision in NCGS conversation stream, sequence 35; assistant response sequence 36.
Status: OWNER-DIRECTED.

## D-004 — Candidate semantics for INITIALIZE and TRANSITION_REJECTED
Candidate: INITIALIZE is sequence 1, null→DRAFT, with null previous hash. TRANSITION_REJECTED records an attempted transition without changing the current state and requires a reason.
Basis: schema event enum plus §26.8 requirement for an initial lifecycle event and §24.3 prohibition on state mutation after failed transitions.
Status: PROPOSED / NOT OWNER-APPROVED. Incorporated into the Rev0.3.1 proposal in Documents PR #4 and verified by schema CI; remains subject to explicit owner approval.
