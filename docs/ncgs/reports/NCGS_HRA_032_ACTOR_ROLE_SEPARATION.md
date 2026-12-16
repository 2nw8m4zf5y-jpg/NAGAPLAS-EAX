# HRA-032 — Explicit actor-role separation and cross-record binding candidate

Date: 2026-12-16
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-034 (Issue #160, HIGH / OPEN)
Test: NCGS-T-325
Status: PARTIAL / EAX RESEARCH CANDIDATE / NOT NORMATIVE

## 1. Canonical source and scope

Canonical source: `2nw8m4zf5y-jpg/Documents/contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`
Documents main: `32c829fca9c33a6fcc44867ee819f3586f3a6679`
Contract blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`

Relevant clauses:
- §12.3: review record distinguishes findings, recommendations, owner decisions and verified corrections; reviewer roles include independent review where warranted.
- §18: role responsibilities and authority boundaries; actual delegated authority must be recorded and a role title alone does not establish permission.
- §24.3: lifecycle events bind an actor and require valid actor authority.
- §24.8: AI/automation assistance, provenance, human attestation and prohibitions on AI creating/modifying/signing protected governance records.

The non-merged Documents PR #4 candidate event schema (blob `e512cb71acb13de45d93275512c12441358e8c4d`) and the historical Rev0.3.0 EAX source schema (blob `7c27e786d3094bb8f4a69471e55990bc30102734`) expose `actor_id` and `actor_type` (HUMAN/AI/AUTOMATION), but neither schema is present in Documents main as a current canonical schema. They do not define whether that actor is the request initiator, action performer, event creator, record author, persistence writer or signer. HRA-030's `record_author_id` / `author_type` does not resolve that ambiguity. Accordingly, the actor-field mapping in this candidate is exploratory, not a verified normative interpretation.

## 2. Research correction

Added an EAX-only candidate schema and cross-record oracle requiring explicit slots for request initiator, action performer, authenticated identity, authorized identity, responsible authority, reviewer, approver, decision-maker, record author, event creator, persistence writer and cryptographic signer.

Each role is explicitly marked applicable or not applicable with a reason. No role is inferred from another role, `actor_type`, or `author_type`. The source event's `actor_id` / `actor_type` mapping is supplied as explicit policy and checked against the exact event record. Authority capability names, identity equivalence and distinct-role constraints are policy inputs, not invented defaults. The action performer must carry an explicit authority reference and capability policy.

## 3. Cross-record checks

The candidate resolves typed identity, authentication, authority, decision, reviewed-artifact, authorship-provenance, human-attestation, event, write-receipt, signing-key and signature references. It binds them to the same operation and exact contract ID/revision/spec_hash. It checks actor identity/type, authenticated principal, authority principal/issuer/capability/action scope, decision-maker and decision references, event actor and creator, writer and persisted artifact digest, signer/key/signature digest and scheme.

AI/MIXED authorship requires exact provenance and, for contract/patch/evidence/review artifacts, a separate human attestation bound to the exact artifact. AI/MIXED authorship of owner-decision, human-attestation, delegation or transition-event records is rejected under §24.8. AUTOMATION is not silently equated with AI.

## 4. Tests and CI evidence

Thirty-two new T-325 regression tests pass on exact EAX HEAD `7655937e85906ce8879fa47b86c5f0778fcee52c`:
- Push run 49727041880/job 153183948913: 800 total tests, SUCCESS; `CHECKED_OUT_SHA` equals exact branch HEAD.
- NCGS PR run 49727049270/job 153183972755: 828 total tests, SUCCESS; merge checkout `f060fb625c4d7ee255467c8f5147314b479b4fdf`; parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD; `PR_HEAD_SHA` equals exact branch HEAD.
- GigaChat validation run 49727049289/job 153183972283: 828 total tests, SUCCESS; analyze job 153183974907 SKIPPED.

The initial candidate at HEAD `038b67d288aa3ed945fdf0fd8842b8bd80476995` produced six failing tests (826 total). Failures are preserved in push 49726685185/job 153182795008, PR 49726691372/job 153182814357 and GigaChat validate 49726691399/job 153182814715. The corrections fixed explicit identity aliases, authority resolution order and action-performer authority checks; the final suite was rerun on a later exact HEAD.

## 5. Explicit non-decisions and limits

This is a non-normative candidate, not an owner-approved identity/authority model. It does not decide:
- which actor role the normative event `actor_id` denotes;
- which exact capabilities belong to each role;
- which role pairs must be distinct for each operation;
- which roles are mandatory for each event type;
- the canonical identity/authentication/authority record formats or trusted roots;
- the authority issuer trust chain;
- cryptographic algorithm profiles and production signer/key custody;
- the event-store and write-receipt production implementation.

The resolver and signature verifier are injected interfaces. The signature tests use a controlled test oracle, not a production cryptographic trust service. Unit tests do not prove live identity authentication, authority registry trust, key custody, durable persistence or production integration.

No Documents source/schema, EAX main, product repository, lifecycle status or owner decision is changed. F-034 remains OPEN; T-325 is PARTIAL. No NCGS acceptance criterion is closed.


## 6. Source-schema authority limitation discovered during whole-contract inspection

The current Documents main tree contains the canonical Markdown only; it does not contain the NCGS metadata sidecar, append-only lifecycle event records or current schema package referenced by the contract. The event schema field names used here are observed in a non-merged PR #4 candidate snapshot and a historical Rev0.3.0 source snapshot. They are not verified as the current normative schema for the Documents-main Rev0.3.2 source. The candidate must remain PARTIAL and exploratory until the Owner establishes the current schema source and the external lifecycle/approval records required by §27.

See HRA-033 / E-127 / D-025. No NCGS approval, activation or implementation authorization is inferred.
