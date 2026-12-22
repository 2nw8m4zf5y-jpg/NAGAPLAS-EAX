# PRR Validation Report

**Revision:** 0.1.0  
**Status:** IMPLEMENTED_CANDIDATE / FINAL_HEAD_VERIFIED_ON_D04 / UITS_NAMESPACE_APPROVAL_PENDING / CAMPAIGN_NOT_STARTED  
**Source base:** `engineering/ncves-uits-core-registry-20261222` @ `f9bf6370ff74982efbdeffd99582edec02223033`  
**Scope:** PRR schemas, deterministic UITS identity adapter, duplicate screening, registry consistency and fail-closed authority checks.

## Validation matrix

| Check | Required | Current result |
|---|---|---|
| JSON parse | All PRR JSON files | PASS (PRR validation workflow) |
| Draft 2020-12 meta-schema | PRR schema | PASS |
| Registry schema validation | All registries | PASS |
| UITS identity recomputation | All registry, method and blocker IDs recomputed with UITS primitive | PASS |
| Cross-registry references | Empty production registries plus populated adversarial fixtures | PASS |
| Duplicate detection | Exact, mechanism/result, similarity review and justified retest | PASS (22 tests) |
| Negative tests | Invalid IDs, identity tampering, malformed SHA, unauthorized verdicts and dependency cycles; stale-repository binding checks remain incomplete | PARTIAL |
| Append-only history | Git commit history and append-only decision entries; runtime immutability enforcement not implemented | PARTIAL |
| NCVES/UITS boundary tests | One-object-type namespace model; no allocator, registration or NCVES status mutation | PASS (candidate scope) |
| Exact-SHA CI | Push and pull_request runs on exact code SHA 228a2b2c56f6d9762798c06455aca5578ff7deb7 | PASS |

## Explicit non-claims

No hypotheses or experiments have been registered or executed by this initial implementation. The 1000 target is not a count. No independent Auditor verdict, trust-root validation, Level-4 acceptance or Owner acceptance is claimed.

## 11. Initial exact-SHA CI attempt and correction

- Workflow: NCVES PRR Validation
- Run ID: `51056857385`
- Initial source SHA: `c9b8398958c3a4da51eee0c7a63ddd2d89c349b4`
- Job: `157642809745`
- Schema validation: PASS.
- Python compile: PASS.
- Parent UITS regression suite: 28/28 PASS.
- PRR tests: 18/19 PASS, 1 FAIL.

The failing test incorrectly expected two identical hypothesis inputs to receive different identities. The observed equality is correct UITS deterministic identity behavior, not an implementation defect. The test has been corrected to assert idempotent identity for identical inputs and to create distinct hypothesis inputs when testing dependency-cycle rejection. The cycle test now exercises the full registry validator. A new test covers experiment/evidence cross-link append operations.

The failed run is retained as negative evidence. Corrective CI must run on the new exact head SHA before validation can be marked PASS.

## 12. Corrective CI result

- Pull-request run: `51057118890`
- Push run: `51057109005`
- Both runs checked exact source SHA: `e3746f8dfaef79a2ce8dc6ecf2ff3c0f45e878fb`
- Pull-request workflow conclusion: SUCCESS.
- Schema validation: PASS.
- Python compile: PASS.
- Parent UITS regression suite: 28/28 PASS.
- PRR tests: 21/21 PASS.
- Initial failing run `51056857385` remains retained as negative evidence; the idempotency/cycle-test correction resolved it.

This report update also closes a discovered identity-model gap: registry, method, decision and blocker IDs are UITS-derived native references. The PRR namespace and source authority remain proposed and unregistered. The follow-up commit must receive its own exact-SHA CI before final branch verification.

## 13. UITS metadata fail-closed finding

- Run: `51057899993`
- Source SHA: `852b0443e785483a11348b0e4bfc2be9f2d197d1`
- Result: FAIL_CLOSED during registry validation; compile and tests were correctly skipped.
- Cause: the first method catalogue entry used family label `SOURCE_ANALYSIS`, while the initial UITS reference map used `STATIC_SOURCE`. The resulting `method_id` was omitted by JSON serialization and Draft 2020-12 validation rejected the record.
- Correction: assign the deterministic UITS native reference for the exact `SOURCE_ANALYSIS` native key. The validator also recomputes every registry, method and blocker identity from the UITS primitive, so missing or mismatched IDs remain fail-closed.
- This failure is retained as negative evidence. Exact-SHA CI on the corrected commit remains pending.

## 14. Single-object-type UITS correction and validation follow-up

UITS source inspection established that each namespace catalogue entry binds one `object_type`; the validator rejects mismatches. PRR was corrected to one generic `NCVES_RESEARCH_RECORD` object type, one proposed namespace, and distinct typed scopes. Registry, method and blocker identities now use the same UITS-derived key shape. The formal namespace proposal is recorded in `PRR_UITS_NAMESPACE_PROPOSAL.md`; no UITS source registry was modified.

- Run `51058892951`, source SHA `b5d032a31bffac821035763fb17b31ca4dc41235`: FAIL_CLOSED.
- Failure: the method catalogue schema still required the removed `native_id` property after the data model had moved to `natural_key`.
- Correction: schema now requires `method_id` (UITS ref) and `natural_key`; it no longer requires `native_id` in the catalogue record.
- Earlier successful run `51058068947` validated the prior identity model only and is not accepted as verification of this corrected UITS-compatible model.
- Final exact-SHA validation of the corrected model passed on branch head d04d77348d36e36e0ba729c27700c90260f8190f; push Run #51059860888 and pull_request Run #51059872034 both succeeded.

## 15. Final UITS-compatible implementation verification

**Final tested branch head SHA:** `d04d77348d36e36e0ba729c27700c90260f8190f`  
**PRR implementation code SHA:** `228a2b2c56f6d9762798c06455aca5578ff7deb7`  
**Draft PR:** #224 — `engineering/ncves-prr-research-20261222` → `engineering/ncves-uits-core-registry-20261222`  
**PR state:** OPEN / DRAFT / NOT MERGED.

| Verification | Run | Result |
|---|---:|---|
| Push workflow | `51059860888` | SUCCESS |
| Pull-request workflow | `51059872034` | SUCCESS |
| UITS regression suite | both runs | 28/28 PASS |
| PRR adversarial/duplicate suite | both runs | 22/22 PASS |
| Draft 2020-12 schema + registry consistency | both runs | PASS |
| Python compileall | both runs | PASS |

The final tested identity model uses one proposed UITS namespace and one object type (`NCVES_RESEARCH_RECORD`), with record-specific scopes. This corrects the earlier incompatible multi-object-type design. The proposed authority and namespace are still absent from the pinned UITS catalogues; every identity remains `PENDING_UITS_NAMESPACE_APPROVAL`. No `UITSStore.register_native()`, TEST allocation or PROD allocation was invoked.

## 16. Campaign and Level-4 state

- Registered hypotheses: **0**.
- Unique hypotheses: **0**.
- Executed experiments: **0**.
- Independent verdicts: **0**.
- Completed research batches: **0**.
- The target 1000 remains a ceiling, not a claimed count.
- NCVES Level 4 remains **NOT ACCEPTED**. PRR CI does not alter that state.
- Frozen 250-row classification: 85 SUT_EXECUTED / 17 CONTROL_OBSERVED / 148 SOURCE_CAPTURE_ONLY. The 84 non-DEP-01 SUT cases still require Auditor-authored independent Oracles; DEP-01 is the 85th SUT_EXECUTED case and is tracked separately.
- 148 SOURCE_CAPTURE_ONLY cases still require real execution where feasible and independent semantic review; the current evidence set identifies 138 obligation candidates plus 10 principles.
- 17 CONTROL_OBSERVED cases (ADV-01..17) still require independent functional execution. Their existing semantic-traceability dispositions are 0 PASS, 1 FAIL, 13 PARTIAL and 3 INDETERMINATE.
- DEP-01 engineering runner-local persistence/reload evidence is not production durability or independent acceptance.
- Auditor trust root and Owner acceptance remain blocked/absent.
- Auditor LATEST still points to invalid RDX report 022; Engineering REPORT-031 awaits independent re-audit.

## 17. Historical negative runs retained

- `51056857385`: test incorrectly expected non-idempotent UITS identity for identical input.
- `51057899993` / `51057915339`: method ID omitted because the family key was mismatched.
- `51058882784` / `51058892951`: schema still required obsolete `native_id` after method records moved to `natural_key`.

These failures were not deleted or rewritten. Each correction is recorded in Git history and this report. The later exact-SHA runs above validate the corrected one-object-type model.

## 18. Documentation checkpoint

The final registry-state clarification and this report are validated on exact branch head d04d77348d36e36e0ba729c27700c90260f8190f. The subsequent report/ledger-only commit does not change PRR code, schema, tests, workflow or registry data; it receives a separate PR #224 CI check. NCGS Rev0.3.2 and Master Test Register v0.3.2 remain unchanged.
