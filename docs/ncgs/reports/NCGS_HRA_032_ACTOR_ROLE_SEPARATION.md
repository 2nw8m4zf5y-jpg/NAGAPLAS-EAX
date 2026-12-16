# HRA-032 — Explicit actor-role separation and cross-record binding candidate

Date: 2026-12-16
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-034 (Issue #160)
Test: NCGS-T-325
Status: EAX RESEARCH CANDIDATE / TEST EXECUTION PENDING / NOT NORMATIVE

## 1. Canonical source and scope

Canonical source: `2nw8m4zf5y-jpg/Documents/contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`
Documents main: `32c829fca9c33a6fcc44867ee819f3586f3a6679`
Contract blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`

Relevant clauses:
- §12.3: review record distinguishes findings, recommendations, owner decisions and verified corrections; reviewer roles include independent review where warranted.
- §18: role responsibilities and authority boundaries; actual delegated authority must be recorded and a role title alone does not establish permission.
- §24.3: lifecycle events bind an actor and require valid actor authority.
- §24.8: AI/automation assistance, provenance, human attestation and prohibitions on AI creating/modifying/signing protected governance records.

The source event schema exposes `actor_id` and `actor_type` (HUMAN/AI/AUTOMATION), but does not define whether that actor is the request initiator, action performer, event creator, record author, persistence writer or signer. HRA-030's `record_author_id` / `author_type` does not resolve that ambiguity.

## 2. Research correction

Added an EAX-only candidate schema and cross-record oracle requiring explicit slots for request initiator, action performer, authenticated identity, authorized identity, responsible authority, reviewer, approver, decision-maker, record author, event creator, persistence writer and cryptographic signer.

Each role is explicitly marked applicable or not applicable with a reason. No role is inferred from another role, `actor_type`, or `author_type`. The source event's `actor_id` / `actor_type` mapping is supplied as explicit policy and checked against the exact event record. Authority capability names and distinct-role constraints are policy inputs, not invented defaults.

## 3. Cross-record checks

The candidate resolves typed identity, authentication, authority, decision, reviewed-artifact, authorship-provenance, human-attestation, event, write-receipt, signing-key and signature references. It binds them to the same operation and exact contract ID/revision/spec_hash. It checks actor identity/type, authenticated principal, authority principal/issuer/capability/action scope, decision-maker and decision references, event actor and creator, writer and persisted artifact digest, signer/key/signature digest and scheme.

AI/MIXED authorship requires exact provenance and, for contract/patch/evidence/review artifacts, a separate human attestation bound to the exact artifact. AI/MIXED authorship of owner-decision, human-attestation, delegation or transition-event records is rejected under §24.8. AUTOMATION is not silently equated with AI; its protected-record policy remains an explicit input.

## 4. Explicit non-decisions and limits

This is a non-normative candidate, not an owner-approved identity/authority model. It does not decide which actor role the normative event `actor_id` denotes, which capabilities belong to each role, which role pairs must be distinct, which roles are mandatory for each event type, canonical identity/authentication/authority record formats or trusted roots, production cryptographic key custody, or event-store/write-receipt integration.

The resolver and signature verifier are injected interfaces. Unit tests with controlled resolvers do not prove live identity authentication, authority registry trust, cryptographic key custody, durable persistence or production integration. Owner-controlled policy choices remain OPEN.

No Documents source/schema, EAX main, product repository, lifecycle status or owner decision is changed. F-034 remains OPEN; T-325 can be no more than PARTIAL after tests. No NCGS acceptance criterion is closed.
