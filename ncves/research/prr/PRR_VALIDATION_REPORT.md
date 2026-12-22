# PRR Validation Report

**Revision:** 0.1.0  
**Status:** IMPLEMENTED_CANDIDATE / UITS_NAMESPACE_MODEL_CORRECTED / FINAL_HEAD_CI_PENDING  
**Source base:** `engineering/ncves-uits-core-registry-20261222` @ `f9bf6370ff74982efbdeffd99582edec02223033`  
**Scope:** PRR schemas, deterministic UITS identity adapter, duplicate screening, registry consistency and fail-closed authority checks.

## Validation matrix

| Check | Required | Current result |
|---|---|---|
| JSON parse | All PRR JSON files | NOT EXECUTED |
| Draft 2020-12 meta-schema | PRR schema | NOT EXECUTED |
| Registry schema validation | All registries | NOT EXECUTED |
| UITS identity recomputation | All identity records | NOT EXECUTED |
| Cross-registry references | Hypotheses, experiments, evidence, duplicate index | NOT EXECUTED |
| Duplicate detection | Exact, structural, similarity and justified retest | NOT EXECUTED |
| Negative tests | Invalid IDs, dangling refs, stale SHA, unauthorized verdicts, cycles | NOT EXECUTED |
| Append-only history | Decision log and Git history | NOT EXECUTED |
| NCVES/UITS boundary tests | No normative mutation or parallel allocator | NOT EXECUTED |
| Exact-SHA CI | PRR workflow | NOT EXECUTED |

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
- Final exact-SHA validation of the corrected model remains pending.
