# HRA-040-CORR-001 — Correction to automation interpretation

Date: 2026-12-25
Related report: NCGS_HRA_040_PROTECTED_GOVERNANCE_ACTOR_ROLE_ENFORCEMENT.md
Correction class: append-only epistemic correction
Status: CORRECTED INTERPRETATION / STATIC REVIEW

## 1. Exact prior error

The original HRA-040 report and its first register synchronization described NCGS §24.8 as prohibiting both AI and automation from creating, modifying or signing human approval, attestation, delegation and transition records.

That wording overstates the canonical source.

## 2. Canonical source reinspection

Exact source:
- Documents commit: ecbdbd8784aa63882b3ae900c39596fce8a330b3
- File blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d
- §24.8, line 770.

Line 770 states that AI MUST NOT create, modify or sign human approval, attestation, delegation or transition records. It does not use the combined term AI/automation for that specific prohibition.

Line 778 separately says that no delegation may grant AI/automation authority to approve contracts, authorize implementation, accept delivery, issue waivers or resolve owner-controlled conflicts. That separate list must not be silently expanded to include every action named in line 770.

## 3. Corrected conclusion

A. AI:
- AI is explicitly prohibited from creating, modifying or signing the protected records listed in §24.8 line 770.
- The EAX actor-separation candidate binds actor identity/type for event_creator and cryptographic_signer but does not reject AI in those roles for protected artifact kinds.
- The current tests cover AI as record_author for TRANSITION_EVENT, but do not cover AI event_creator or AI cryptographic_signer.
- These remain OBSERVED candidate coverage gaps requiring negative tests.

B. AUTOMATION:
- The source does not explicitly apply line 770's record-creation/modification/signature prohibition to AUTOMATION.
- Line 778 restricts delegation of the listed Owner actions to AI/automation; §28.1 also requires recorded authority for INITIALIZE.
- Whether an automation identity may create a non-approval lifecycle event, author a protected record, or perform a persistence-only write is not fully specified by the inspected clauses.
- Therefore the AUTOMATION branch in the EAX candidate is not established as a direct §24.8 contradiction by this evidence. Its authority and permitted scope remain UNKNOWN / UNDERSPECIFIED pending exact policy interpretation. An optional candidate policy object is not itself proof of Owner authorization.

C. Persistence writer:
- A service that durably stores an already authorized, immutable human-created and human-signed record is not automatically equivalent to the record author, event creator or signer.
- Preserve the distinct roles. Do not prohibit persistence automation by inference; require the applicable authority and immutable write evidence.

## 4. Corrected test scope

T-330's original broad AI/AUTOMATION matrix is superseded as a proposed test plan by this correction. T-331 is the narrowed candidate test:
1. protected artifact + AI event_creator → reject;
2. protected artifact + AI cryptographic_signer → reject even when the cryptographic callback returns true;
3. positive human creator/signer controls with valid identity and signature bindings → pass the actor-type gate;
4. verify that existing AI record_author rejection remains effective;
5. do not assert an AUTOMATION prohibition until the Owner-controlled interpretation is established; retain separate tests for authority scope and persistence-writer semantics when those rules are defined.

The tests are NOT IMPLEMENTED / NOT EXECUTED. No runtime counterexample or CI result is claimed.

## 5. Required correction to previous records

The statements in HRA-040, E-134, CHG-074 and the initial register synchronization that describe an unconditional AI/automation prohibition must be read subject to this correction. The original records remain preserved as historical evidence; this correction is the controlling interpretation going forward.

Affected statuses:
- NCGS-F-034: OPEN / UNDERSPECIFIED.
- T-325: PARTIAL.
- T-330: NOT EXECUTED; original test scope superseded.
- T-331: NOT EXECUTED; narrowed AI-only candidate test.
- Automation authority semantics: UNKNOWN / UNDERSPECIFIED.
- No NCGS acceptance criterion closed.

No canonical Documents source, schema, metadata, event chain, approval record or lifecycle state was changed. No Owner policy was selected. No implementation or test execution was performed.
