# HRA-027 — Authenticated conditional lifecycle guard context provenance

Date: 2026-12-14  
Status: PARTIALLY COMPLETE / EAX RESEARCH CANDIDATE ONLY  
Finding: NCGS-F-032 (HIGH)  
Test: NCGS-T-321  
GitHub Issue: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/126

## 1. Normative source and authority

- Documents PR #4, branch `contracts/120-functions-and-ai-copilot-20261213`, OPEN / DRAFT / UNMERGED.
- Source: `contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md`, declared Rev0.3.2.
- Source blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- Metadata schema blob: `f8fdae16428374bb006444b9537bc4e94320e443`.
- Transition-event schema blob: `7c27e786d3094bb8f4a69471e55990bc30102734`.
- Relevant clauses: §§24.3, 24.4 and 24.8. The source remains a proposal; no Owner approval is inferred.

## 2. Original defect and response

T-319 accepted caller-supplied `guard_context`. A caller could provide `author_type=HUMAN` independently of exact contract metadata, bypassing the candidate HUMAN_ATTESTATION guard for an AI/MIXED-authored contract. `from_state` likewise must come from the exact transition-event record.

NCGS-F-032 was ACKNOWLEDGED in GitHub Issue #126. It remains OPEN.

## 3. Candidate correction

EAX research HEAD: `d389ad1215478980465ed27fe0a757f17d9fb09b`.

Changed:
- `.github/scripts/ncgs_typed_guard_evidence_oracle.py`
- `.github/scripts/test_ncgs_typed_guard_evidence.py`
- `docs/ncgs/candidate/contract-transition-event-guard-evidence-candidate.schema.json`

The public `verify_typed_guard_evidence()` entry point no longer accepts caller-provided context. It:
1. Parses exact metadata/event bytes as strict UTF-8 JSON, rejecting duplicate properties and non-finite values.
2. Validates metadata against the Documents source contract-record schema and the event against an EAX candidate extension of the source event schema.
3. Recomputes `meta_hash` using RFC 8785 JCS, omitting only `meta_hash`.
4. Recomputes `event_hash` using RFC 8785 JCS, omitting only `event_hash` and retaining `previous_event_hash`.
5. Compares both results to separately supplied trusted pins; missing/malformed pins fail closed.
6. Binds metadata and event to the same externally expected contract ID, revision and spec_hash.
7. Requires metadata `current_transition_event_id` to equal event ID, event ID to occur exactly once in `lifecycle_event_refs`, and metadata lifecycle_state to equal event to_state.
8. Derives `author_type` from metadata and `from_state` from the exact event bytes.

The source metadata schema permits `author_type=AUTOMATION`; the evaluator now accepts that value without treating it as AI/MIXED. The candidate event schema adds `guard_evidence_refs` because the current source event schema lacks that property. This is EAX-only and not a normative Documents change.

## 4. Trust boundary and remaining limitation

The verifier checks trusted pins; it does not establish their origin. `trusted_meta_hash` must come from an independently verified baseline/registry, and `trusted_event_hash` from an independently trusted event-chain checkpoint/witness. If a caller can replace both a record and its purported pin, this helper alone cannot detect that substitution.

No real metadata sidecars/event records exist in the current Documents tree. The live GitHub resolver and complete artifact resolution remain NOT EXECUTED. T-320 remains PARTIAL. The F-031 `transition_head` representation conflict is unresolved, so this work does not infer that the field is an event ID or event hash. No production trust-anchor custody, event-store durability, signature verification or authorization is claimed.

T-321 is **PARTIAL**, not PASS. Synthetic tests establish candidate fail-closed behavior under externally trusted pins; they do not prove that deployment supplies those pins securely.

## 5. Regression tests

Thirteen new `AuthenticatedGuardContextTests` cover exact context derivation, missing pins, forged author_type/from_state, current-event mismatch, missing event membership, metadata/event state mismatch, identity mismatch, AI approval attestation, AUTOMATION author type, and duplicate JSON properties in both records. All thirteen passed in the final exact-head CI runs.

## 6. Exact CI evidence

All final runs tested EAX branch HEAD `d389ad1215478980465ed27fe0a757f17d9fb09b`.

- Push [49391111660](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49391111660), job 152015276359: SUCCESS, 716 tests, 8.899 s, exit code 0; checked-out SHA equals branch HEAD.
- NCGS PR [49391126481](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49391126481), job 152015329896: SUCCESS, 744 tests, 8.985 s, exit code 0. Merge checkout `bf9db7c2cf9f8c1e1f3d466ba40a27568a69e443`; parents `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c` is separate.
- GigaChat validate [49391126467](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49391126467), job 152015329238: SUCCESS, 744 tests, 6.546 s, exit code 0. Analyze job 152015331708: SKIPPED, not PASS.

Combined Actions logs contain test-runner output; separate stdout/stderr artifacts were not uploaded.

## 7. Failed attempts preserved

- Commit `0a0e14313c89cd96939dc29db26faa4ec0323d6e`: push 49390757440 and PR 49390769658 / 49390769446 failed. Logs show two test-harness errors: an automation fixture referenced missing `self.records`; an old test called the new public API using the obsolete signature.
- Commit `e700380c297bbf2d14ca8012a58dd6f96a520fcc`: push 49390946226, PR 49390963427 and GigaChat validation 49390963625 failed because the missing-policy test used a helper that substitutes an empty policy mapping, so the expected fail-closed error was absent.
- Fixtures/assertion were corrected in the next commit. Final exact-head runs passed. No failure was erased or relabelled.

## 8. Status

- NCGS-F-032: ACKNOWLEDGED; PARTIALLY CORRECTED IN EAX CANDIDATE; OPEN.
- NCGS-T-321: PARTIAL; 13 candidate regression tests PASS; live trusted-pin resolution NOT EXECUTED.
- NCGS-AC-021: NOT EXECUTED end-to-end.
- NCGS-AC-016/017: not closed.
- Independent auditor verification: NOT SUBMITTED because trusted-pin acquisition remains incomplete.
- Owner acceptance: PENDING / NOT REQUESTED.

Next bounded work: T-322 (reviewer signature verification and trusted-key custody), while T-320/T-321 live provenance integration remains open. No normative Documents source/schema or product repository changed; no NCGS acceptance criterion closed.
