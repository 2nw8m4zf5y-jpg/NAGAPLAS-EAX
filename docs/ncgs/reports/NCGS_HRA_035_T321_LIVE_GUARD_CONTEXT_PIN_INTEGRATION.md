# HRA-035 — Live exact-pin schema/policy integration with typed lifecycle guard context

Date: 2026-12-16
Finding: NCGS-F-032 (Issue #126, HIGH / OPEN)
Test: NCGS-T-321
Change: NCGS-CHG-069
Evidence: NCGS-E-129
Status: PARTIAL / EAX RESEARCH ONLY / NO NORMATIVE CHANGE

## 1. Scope

Connect the T-321 authenticated guard-context oracle to the new read-only GitHub exact-pin resolver. The objective is to prove that exact-commit schema and policy bytes can be acquired from GitHub and supplied to the typed guard-context and evidence checks without resolving a branch or tag.

## 2. Live pinned inputs

At immutable EAX commit `cbcfe9a1ea94942fda8f8e05c5c9301403479b14`, the live integration resolved and verified:
- Historical metadata schema `docs/ncgs/source/schemas/contract-record.schema.json`, blob `f8fdae16428374bb006444b9537bc4e94320e443`.
- Candidate transition-event guard-evidence schema `docs/ncgs/candidate/contract-transition-event-guard-evidence-candidate.schema.json`, blob `4233578cc3257098b3790db749eb00b00066db08`.
- Candidate lifecycle guard evidence policy `docs/ncgs/candidate/lifecycle-guard-evidence-policy-candidate.json`, blob `064837bf2892fd5d425fa73816c90948675938cd`.

Each retrieved byte sequence was independently checked against the pinned Git blob SHA-1 before JSON parsing.

## 3. Oracle integration

The test creates synthetic in-memory metadata, transition event and typed evidence records using the existing deterministic fixture builder. It computes the fixture meta_hash/event_hash and supplies them as test pins, then calls `_resolve_authenticated_guard_context` with the live-fetched schemas. It verifies the derived `author_type=AI` and `from_state=IN_REVIEW` context and passes the resolved event, fetched policy and synthetic evidence resolver to `_verify_typed_guard_evidence_with_context`.

The test therefore verifies live exact-pin acquisition of schemas/policy and their integration with T-321. It does NOT resolve real metadata/event records from Documents, establish an independent production trust root, or authenticate a real lifecycle transition.

## 4. Tests and CI

One new live integration test was added to the existing T-321 suite. Fourteen T-321 candidate tests now pass when the live integration is enabled.

Final exact code HEAD: `0821e8ea5e471198f588b82a7fab2c1b588c032b`.
- Push run 49730639594/job 153195665726: 811 tests, SUCCESS; checked-out SHA equals exact code HEAD; both live exact-pin tests PASS.
- NCGS PR run 49730645717/job 153195685548: 839 tests, SUCCESS; PR_HEAD_SHA equals exact code HEAD; merge checkout `47f817f2203205f46aab48aca399e4a552e9140e`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + code HEAD; both live tests PASS.
- GigaChat validation 49730645761/job 153195685611: 839 tests, SUCCESS; both live tests SKIPPED because that runner has no read token; analyze job 153195687917 SKIPPED.

The initial live integration failure at commit `6c949ec7694a3d81765d32059c224f862f9545ce` is preserved in push run 49730555397/job 153195390116. The test fixture used a double-escaped NUL byte in Git blob framing, producing an incorrect fixture digest. The framing was corrected in the next commit and all checks rerun; no assertion was weakened.

## 5. Remaining limitations

- The metadata/event records used in this test are synthetic in-memory fixtures, not real Documents records.
- The metadata schema is a historical EAX snapshot and the transition-event schema/policy are candidate EAX artifacts, not canonical Documents-main schemas.
- Documents main lacks the §27 metadata sidecar and append-only lifecycle event chain; see HRA-033 / E-127.
- Trusted pin acquisition from an independent root, real event/metadata resolution, revocation/staleness semantics and production integration remain NOT VERIFIED.

T-321 remains PARTIAL; F-032 remains HIGH / OPEN. No normative Documents source/schema changed and no NCGS acceptance criterion is closed.
