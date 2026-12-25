# NCGS HRA-040 — Protected governance actor-role enforcement gap

Date: 2026-12-25
Mission: NAGAPLAS-NCGS-AUDIT-001
Mode: bounded, non-normative deep research
Status: OBSERVED CANDIDATE COVERAGE GAP / STATIC REVIEW ONLY

## 1. Executive conclusion

The EAX actor-separation candidate does not consistently enforce NCGS §24.8's prohibition on AI/automation creating, modifying or signing human approval, attestation, delegation and transition records.

The gap is in the EAX research candidate, not established as a defect in the canonical NCGS text. The canonical source explicitly states the prohibition. The candidate blocks some AI authorship cases but permits an AUTOMATION author when an optional policy object is present, and does not apply an equivalent actor-type restriction to the event-creator and cryptographic-signer roles.

**Primary verdict: CONDITIONAL.** T-325 / NCGS-F-034 must remain PARTIAL / OPEN. The candidate must not be used as evidence that §24.8 actor separation is enforced until the bounded negative-test matrix below is implemented and executed. No canonical change, Owner policy, approval, or finding closure is recommended.

## 2. Research question and scope

RQ-01: Does the EAX actor-separation candidate reject AI and automation when they author, create or sign protected governance records, as required by the exact canonical NCGS Rev0.3.2 source?

In scope:
- NCGS §24.8 and §28.1–§28.5.
- EAX candidate actor-separation oracle, candidate schema and its regression tests.
- Existing NCGS-F-034 / GitHub Issue #160 and T-325.

Out of scope:
- Changing canonical NCGS or Documents.
- Selecting Owner/delegate identity equivalence, authority capabilities or role-distinctness policy.
- Implementing code or executing tests.
- Approving a signature algorithm, key registry or trust-root architecture.
- Closing NCGS-F-034 or any NCGS acceptance criterion.

## 3. Exact source identity

Canonical source:
- Repository: 2nw8m4zf5y-jpg/Documents
- Commit: ecbdbd8784aa63882b3ae900c39596fce8a330b3
- Path: contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md
- Git blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d

EAX research snapshot:
- Repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
- Branch: research/ncgs-governance-audit-20261213
- Inspected HEAD: c7626503cd19a839e7358fdc0564c2e6530a44c1
- Oracle: .github/scripts/ncgs_actor_separation_oracle.py
- Oracle blob: 1702e1bdd5cffe337e8e3c293d3a7683e40343b3
- Candidate schema: docs/ncgs/candidate/actor-separation-context-candidate.schema.json
- Schema blob: 25835df2c2280b7749e8f55e065d2e54a5b071cd
- Tests: .github/scripts/test_ncgs_actor_separation.py
- Test blob: 1bbe9c01953efb62769264ff0bf436e1ba041f7e

## 4. Normative source observations

NCGS §24.8, lines 768–778:
- Line 770: AI MUST NOT create, modify or sign human approval, attestation, delegation or transition records.
- Line 772: AI-generated/materially assisted artifacts require provenance.
- Lines 774–776: human review attestation is distinct from Owner approval; AI/automation reviewers and prohibited self-review are rejected.
- Line 778: delegation cannot grant AI/automation authority to perform reserved Owner actions.

NCGS §28.1, lines 1023–1030, further requires lifecycle event semantics, transition guards and append-only behavior. §28.5, lines 1046–1048, expressly states that candidate schemas/oracles do not by themselves establish AC-016 conformance.

Interpretation boundary: §24.8's prohibition is unconditional for the protected record actions. An optional EAX policy object cannot create an exception to the canonical source.

## 5. Candidate implementation observations

### Finding HRA-040-A — AUTOMATION author exception conflicts with §24.8

Oracle lines 102–122:
- AI/MIXED author types are rejected for protected artifact kinds at lines 105–111.
- AUTOMATION is handled separately at lines 121–122. For a protected artifact, the candidate emits an error only when policy.automation_governance_policy is absent.
- Therefore, when that policy object is present, the code contains no unconditional rejection for an AUTOMATION record author on OWNER_DECISION, HUMAN_ATTESTATION, DELEGATION or TRANSITION_EVENT.

This is inconsistent with the unconditional source prohibition on AI/automation creating or modifying those records. The policy object is not an Owner-approved exception and cannot override NCGS.

### Finding HRA-040-B — event_creator actor type is not restricted

Oracle lines 123–125 resolves the event record and compares creator_identity_id with the selected event_creator identity. It does not reject an AI or AUTOMATION event creator for a protected governance artifact.

The schema permits actor_type values HUMAN, AI and AUTOMATION. The event_actor mapping at lines 164–172 checks equality with the event's actor_id and actor_type, but does not prohibit AI/AUTOMATION.

### Finding HRA-040-C — cryptographic_signer actor type is not restricted

Oracle lines 132–147 binds key owner, signature signer, key reference, payload digest and signature verifier result. It does not reject an AI/AUTOMATION signer for a protected governance artifact. Cryptographic validity and actor authorization are separate obligations; a valid signature does not establish that the signer was permitted to sign.

### Finding HRA-040-D — current negative tests do not cover the role matrix

The test file includes:
- lines 164–166: AI record-author rejection for TRANSITION_EVENT;
- lines 167–170: an AUTOMATION author test on the default PATCH artifact, which is not a protected governance record;
- lines 174–182: digest binding and signature-verifier behavior, but no AI/AUTOMATION signer rejection;
- no negative test that makes event_creator AI/AUTOMATION for a protected record.

The existing test test_ai_cannot_author_transition_event does not test the distinct event_creator or cryptographic_signer roles. The passing suite therefore cannot establish full §24.8 role enforcement.

## 6. Evidence classification

| Claim | Evidence | Status |
|---|---|---|
| NCGS prohibits AI/automation from creating, modifying or signing protected governance records | Canonical source §24.8, lines 768–778 | VERIFIED against exact source bytes |
| EAX candidate blocks AI/MIXED record_author for protected kinds | Oracle lines 102–120 | OBSERVED |
| EAX candidate conditionally permits AUTOMATION record_author when policy object exists | Oracle lines 121–122 | OBSERVED by static inspection; runtime counterexample NOT EXECUTED |
| EAX candidate lacks actor-type rejection for event_creator | Oracle lines 123–125 | OBSERVED |
| EAX candidate lacks actor-type rejection for cryptographic_signer | Oracle lines 132–147 | OBSERVED |
| Existing tests cover the full protected-role matrix | Test file lines 164–182 | NOT ESTABLISHED |
| End-to-end §24.8 conformance | No live identity registry, production trust root or integrated lifecycle store | UNKNOWN / NOT VERIFIED |

No test execution is claimed in this report. Prior exact-head CI for HRA-032/T-325 is historical evidence for the then-existing test suite only; it does not test the missing counterexamples described here.

## 7. Bounded discriminating test matrix

Add candidate-only tests, without changing canonical NCGS:

1. TRANSITION_EVENT + record_author.author_type=AUTOMATION + automation_governance_policy present → reject.
2. OWNER_DECISION / HUMAN_ATTESTATION / DELEGATION / TRANSITION_EVENT + record_author AI, MIXED or AUTOMATION → reject.
3. Protected artifact + event_creator.actor_type=AI → reject.
4. Protected artifact + event_creator.actor_type=AUTOMATION → reject.
5. Protected artifact + cryptographic_signer.actor_type=AI → reject, even when the signature verifier returns true.
6. Protected artifact + cryptographic_signer.actor_type=AUTOMATION → reject, even when the signature verifier returns true.
7. Positive control: HUMAN record author, event creator and signer with valid identity/authority/signature bindings → pass the actor-type gate.
8. Non-protected PATCH/EVIDENCE_BUNDLE positive controls: retain only the automation behaviors explicitly allowed by the applicable policy; do not broaden them into governance-record authority.
9. Persistence-writer control: do not automatically equate a machine that durably stores an already authorized human-created event with the actor who created, modified or signed it. Record the distinction and seek Owner policy only if the normative meaning remains ambiguous.

Acceptance for the candidate correction:
- Every negative case must fail for the named actor-type rule, not because an unrelated fixture or resolver is invalid.
- Positive controls must continue to pass.
- Exact source/test blobs, stdout, stderr, exit code and exact-head CI must be retained.
- No test result may be promoted to NCGS-AC-021 or AC-016 acceptance without their complete proof obligations.

## 8. Adversarial review and alternatives

Alternative interpretation: AUTOMATION is a persistence service rather than a governance actor. This can be valid for a persistence_writer role if the service only stores an already authorized, immutable human-created and signed record. It does not justify allowing AUTOMATION as record_author, event_creator or cryptographic_signer. The candidate currently keeps these roles separate, so the policy must preserve that separation.

Common-mode risk: the candidate fixture and oracle share the same assumed role mapping and synthetic references. Unit tests can prove internal consistency while failing to establish real-world identity, authority, custody or Owner intent. A green test suite cannot supply the missing trust root.

## 9. Method lenses

- Ibn al-Haytham: distinguish the normative source observation from candidate claims and use discriminating negative cases.
- Feynman: ask what each test actually exercises; the current AI-author test does not exercise event_creator or signer.
- Turing: formalize the protected artifact × actor-role × actor-type matrix.
- von Neumann: preserve separation across author, event creator, persistence writer and signer interfaces.
- Curie: preserve exact source/test identities and do not claim unexecuted tests.

These are analytical methods applied by one research process, not independent reviewers or agents.

## 10. Verdict and next action

**CONDITIONAL.** HRA-040 identifies a source-to-candidate coverage gap in EAX. Keep NCGS-F-034 OPEN / UNDERSPECIFIED and T-325 PARTIAL. The smallest next action is a candidate-only correction and the nine-case test matrix above, followed by actual exact-head execution and independent Auditor review.

No canonical Documents source, schema, metadata, event chain, approval record, or lifecycle state was changed. No Owner policy was selected. No issue was closed. No NCGS acceptance criterion was closed.
