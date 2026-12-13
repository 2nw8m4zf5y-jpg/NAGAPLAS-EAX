# HRA-008 — NCGS owner-decision provenance for lifecycle transitions

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-014
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Status: CANDIDATE RESEARCH / NOT NORMATIVE / NO DOCUMENTS PATCH

## 1. Confirmed source gap

§24.3 requires an authorized owner decision for:
- IN_REVIEW → REJECTED (reject);
- REJECTED → DRAFT (reopen_for_revision);
- WITHDRAWN from DRAFT, PROPOSED, IN_REVIEW, REJECTED, APPROVED, ACTIVE and DEPRECATED (withdraw);
- DEPRECATED → ACTIVE (reinstate).

Every lifecycle event must bind decision/evidence references. The current transition-event schema requires owner_decision_ref only for approve; all four event types above validate without it. F-014 therefore covers all four, not only rejection.

## 2. Candidate correction

Added:
- owner-decision.schema.json: common immutable owner decision artifact for REJECT, REOPEN, WITHDRAW and REINSTATE, bound to exact contract_id, revision and spec_hash; includes decision maker, timestamp, scope, rationale, authority/authenticated identity references, evidence refs and signature envelope.
- rejection-decision.schema.json: a REJECT-specific profile of the same decision shape.
- contract-transition-event-owner-decision-candidate.schema.json: requires owner_decision_ref and owner_decision_sha256 for approve, reject, reopen_for_revision, withdraw and reinstate.
- ncgs_owner_decision_oracle.py: checks event/decision type mapping, allowed state pair, exact contract/revision/spec_hash, reference, exact stored-byte digest, owner authorization and time order.

Candidate event-writer policy: a HUMAN event actor must match decision_maker_id. AI/AUTOMATION may only persist a separately authenticated owner decision. This separates decision authority from event persistence and is a candidate choice, not a normative interpretation.

## 3. Tests

The candidate suite checks generic owner-decision schema and REJECT profile; reference/digest requirements for all four transitions; positive binding vectors; all seven allowed WITHDRAW source states; negative reference, digest, revision, authority, timestamp and actor cases; and current-schema counterexamples for all four transitions.

## 4. Limits

No cryptographic signature verification, trusted authority-registry resolution, append-only artifact storage or complete event-chain verification is performed. No Documents file is modified. Candidate semantics require owner review.

## 5. Exact-head CI result

On EAX head `fe8be2d629bbe3fd6d112ddfb18db179dd5e5a8e`:
- Push run `49176267898`, job `151278397373`: SUCCESS; 312 tests in 0.519s.
- PR run `49176273031`, job `151278412879`: SUCCESS; 322 tests in 0.394s.
- All 14 owner-decision tests passed.
- PR merge checkout `ac6f7cd36a40dcc6e6fa97fcbc63553d53b0a4cf`, parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `fe8be2d629bbe3fd6d112ddfb18db179dd5e5a8e`; Git Data API confirms.

## 6. Documentation exact-head CI confirmation

On EAX head `a143eeb9448550b0e71b6cfa2250e3d03465b0cf`:
- Push run `49176452134`, job `151278976331`: SUCCESS; 312 tests in 0.878s.
- PR run `49176460287`, job `151278998978`: SUCCESS; 322 tests in 0.810s.
- All 14 owner-decision tests passed in both.

