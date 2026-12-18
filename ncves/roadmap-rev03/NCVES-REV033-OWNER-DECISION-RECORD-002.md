# NCVES Rev0.3.3 — Owner Decision Addendum 002
**Record ID:** NCVES-REV033-OWNER-DECISION-RECORD-002
**Classification:** NON-NORMATIVE OWNER DECISION EVIDENCE
**Decision date:** 2026-12-18
**Scope:** NCVES Rev0.3.3 dependency test scenarios DEP-02 and DEP-03 only; synthetic A/B graph fixtures in `2nw8m4zf5y-jpg/NAGAPLAS-EAX`.
**Normative effect:** NONE. These decisions do not amend or approve NCGS, NCVES roadmap text, or production NAGAPLAS architecture.

## 1. Authority and source basis
The owner explicitly instructed the Engineering Assistant to choose and apply the best disposition for DEP-02 and DEP-03. The owner selected the two dispositions in the visible 2026-12-18 conversation. This addendum records those exact choices; it does not extend authority beyond the two named synthetic test scenarios.

Pinned source basis:
- NCGS Rev0.3.2: `2nw8m4zf5y-jpg/Documents/contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`, commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`, §6.
- NCVES Roadmap Rev0.3: `2nw8m4zf5y-jpg/Documents/дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.3.md`, commit `ce7a1bc96f96a364f51e7656f49a04db9e8757ff`, blob `26466bc925c9cf2a4781671024bd00344413a4fe`, §5.
- Existing owner authority boundaries: ODR-NCVES-001, ODR-NCVES-004 and ODR-NCVES-005 in `ncves/roadmap-rev02/NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md`, blob `42ef98df0eb228afe94e894b15cede3f156f41af`.

NCGS §6 defines `INFORMS` as a non-normative source that provides context and must not be treated as authority. It separately requires dependency classification, explicit rationale/owner/version/exit condition, and resolution of cycles by a valid staged/bootstrap strategy or justified non-strict relationship. NCVES Roadmap §5 requires a staged/bootstrap cycle to have an explicit owner-approved staging plan and test evidence.

## 2. DEP-02 — ACCEPT
**Decision ID:** `NCVES-DEP02-OWNER-DECISION-001`
**Decision:** `ACCEPT`
**Disposition:** staged/bootstrap plan with stage-qualified strict edges. No edge is silently deleted or weakened.

### Stage model
- `A₀ — BOOTSTRAP`: establish the minimum exact source identity, pinned baseline and interface/contract surface required for B to proceed. A₀ is not the completed A.
- `B — BRIDGE`: perform the bounded, non-normative research/bridge activity using the verified A₀ baseline.
- `A₁ — FINALIZATION`: complete/reconcile A using B's outputs, then verify the final source and traceability state.

### Stage-qualified graph
1. `A₀ → B`: `CONSTRAINS / HARD_PREREQUISITE / strict_prerequisite=true`.
2. `B → A₁`: `CONSTRAINS / HARD_PREREQUISITE / strict_prerequisite=true`.

The two original conceptual source directions, `A → B` and `B → A`, remain preserved as provenance and are explicitly mapped to the stage-qualified edges above. The single unsplit A node MUST NOT be used as the executable graph representation for this accepted staged plan. The stage-expanded graph is `A₀ → B → A₁`; its strict-prerequisite SCC set is empty. This is a staged/bootstrap resolution, not an arbitrary topological sort.

### Required exit conditions
- A₀ source identity and exact source blob are read back and verified.
- A₀ exposes only the minimum stable interface required by B.
- B consumes the exact A₀ revision and records all inputs/outputs.
- A₁ consumes B's recorded outputs and reconciles them against A's final requirements.
- Both stage-qualified edges retain explicit owner, version, rationale, source locator and exit condition.
- The stage-expanded graph and SCC result are independently reproduced.
- Any future Normative Mode activation remains BLOCKED by ODR-NCVES-005 and requires all its gates plus fresh explicit owner approval.

This decision is limited to the synthetic DEP-02 fixture. It does not assert a real NAGAPLAS component dependency.

## 3. DEP-03 — ACCEPT
**Decision ID:** `NCVES-DEP03-OWNER-DECISION-001`
**Decision:** `ACCEPT`
**Disposition:** retain A→B as a strict prerequisite and classify B→A as non-strict `INFORMS / OPTIONAL_RELATIONSHIP`.

| Edge | Relation | Dependency class | Strict |
|---|---|---|---|
| A → B | `CONSTRAINS` | `HARD_PREREQUISITE` | true |
| B → A | `INFORMS` | `OPTIONAL_RELATIONSHIP` | false |

Rationale: A is required for B in this synthetic scenario. B may provide contextual information to A, but B is not required for A to exist or proceed. NCGS §6 explicitly defines `INFORMS` as non-normative context, not authority. The optional edge must not be used as a strict execution prerequisite. The strict graph therefore contains only A→B and has no cycle.

This decision is limited to the synthetic DEP-03 fixture. It does not assert a real NAGAPLAS component dependency.

## 4. Preserved boundaries and independent review
- The original frozen Master Test Register Rev0.3.1 and its successor Rev0.3.2 remain unchanged.
- The canonical NCGS source and Documents repository remain read-only.
- ODR-NCVES-004 remains limited to the NCGS Rev0.3.2 non-normative research pilot.
- General Phase B remains CLOSED.
- Normative Mode remains OFF. ODR-NCVES-005 is not waived or satisfied by this decision.
- No production enforcement, merge, release or deployment is authorized.
- These owner decisions do not constitute functional PASS, independent verification, phase/gate closure, or NCVES completion.
- The Independent Auditor must independently verify exact source pins, edge directions/classes, stage expansion, SCC outputs, owner scope and generated fixtures against the exact implementation SHA. Engineering self-review is not independent verification.

**Recorded outcome:** DEP-02 ACCEPT / STAGED_BOOTSTRAP A₀→B→A₁; DEP-03 ACCEPT / B→A INFORMS / OPTIONAL_RELATIONSHIP; independent graph review pending.
