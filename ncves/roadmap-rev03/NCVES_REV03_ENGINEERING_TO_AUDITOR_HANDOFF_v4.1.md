# NCVES REV0.3 — ENGINEERING TO INDEPENDENT AUDITOR HANDOFF v4.1

**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Status:** ENGINEERING CI VERIFIED ON EXACT CANDIDATE SHA; INDEPENDENT AUDIT PENDING; LEVEL 4 BLOCKED.

## 1. Exact source identity

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Exact candidate SHA tested: `4b5a69568e0720d237f4f655ad91ad1bb21978bf`
- PR #214: OPEN / DRAFT / NOT MERGED.
- PR base SHA: `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- Required PR validation merge-ref SHA: `4330c64dab28e733f819510982ee2709b925cbd4`.
- Active immutable execution manifest: `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.89.json`
- Manifest Git blob SHA: `9b0592d32d19af825a6efe0a2b541faebf2625d2`.

This handoff is a documentation-only successor. It does not alter the exact candidate SHA above.

## 2. CI evidence

- Preflight Run #400 / ID `50745805658` / Job `156591203677`: SUCCESS on exact candidate SHA `4b5a69568e0720d237f4f655ad91ad1bb21978bf`.
- Required PR Validation Run #85 / ID `50745811038` / Job `156591220608`: SUCCESS on merge ref `4330c64dab28e733f819510982ee2709b925cbd4`.
- Python regression: 268/268.
- Registry integration: 89/89.
- F-022 adversarial verifier API tests: 31/31.
- Automated preflight: 250/250 PASS, 0 failures.
- Level-2 replay: 250/250 PASS.
- Level-3 oracle boundary: 250/250 PASS.
- Source pin groups reported by CI: 26 implementation + 17 regression + 39 execution-configuration entries. The combined verified-source map contains 81 unique path keys because at least one path is represented in more than one group; do not describe this as 82 unique paths.
- Preflight artifact ID: `17414271796`.
- Artifact size: 1,869,705 bytes.
- Artifact SHA-256 from GitHub: `15e28fbccc008989b4db16dc126a9f8c42cd7282e7d30abd1e0a79f72d529f4d`.
- Artifact downloaded and SHA-256 independently recomputed; digest matches.
- ZIP contents: 829 entries.
- Functional evidence hashes: 250/250 verified against ZIP bytes.
- Fixture hashes: 250/250 verified against ZIP bytes.
- Generated Auditor review packet SHA-256: `19fbf987ce30a69b04bbfaf6906550da34b4f9c69a212957a34720d7a145ab30`, matches the generated-preflight report.
- Generated locator semantic review SHA-256: `e5ee3f7be26dae33a36d76841fe921aa74d5d3dce8b9b8b7ccf7d7801b7f4ef8`, matches the generated-preflight report.

## 3. AUD-016-F-002 — implementation correction and verified CI scope

The DEP-01 observation model now separates three origins:

1. **Production SUT projection:** `execution_scope=GRAPH_PROJECTION_ONLY`; `sut_outputs` contains SCC, cycle-presence and cyclic-edge-ID projections only.
2. **Engineering adapter assessment:** `adapter_assessment` contains metadata validation over fixture-derived normalized records and explicitly labels that provenance.
3. **Engineering reference oracle:** computes the graph verdict and overall `BLOCKED` decision. The SUT observation no longer reports a case decision or disposition.

The functional runner and Level-2 replay compare only the declared SUT projection. The original-edge observability guard reads the adapter assessment and requires `NOT_VERIFIED`. Regression consumers were updated to preserve this separation.

The final artifact's DEP-01 row reports:
- `execution_class=SUT_EXECUTED` (the production graph functions were invoked);
- `case_decision=null` in the SUT observation;
- `disposition=BLOCKED` and `oracle_decision=BLOCKED` from the engineering reference oracle;
- original-edge record preservation remains NOT VERIFIED;
- Level-2 replay PASS and Level-3 boundary PASS.

## 4. Explicit limitations and non-claims

- Complete original-edge record preservation remains **NOT VERIFIED**.
- The production dependency graph API exposes projections, not full source-edge records or a persisted original record.
- Adapter metadata validation is not a production product/persistence API result.
- The SUT does not return the overall `BLOCKED` decision.
- The engineering reference oracle is not a role-independent Auditor oracle.
- Functional report completion status remains **NOT COMPLETE**.
- Functional pass count remains 0; functional fail count remains 0. The absence of independent verdicts is not a pass.
- Independent oracle authored/executed/verified counts remain 0.
- Independent semantic acceptance remains 0/250.
- Locator semantic support remains 0/17.
- Owner acceptance remains 0 / NOT GRANTED.
- Owner authority is not externally authenticated.

## 5. AUD-016-F-001 — Documents report bridge

Documents Engineer-to-Auditor branch `engineer/ncves-level4-remediation-002-20261220` now contains NCVES-REPORT-024, INDEX and LATEST pointing to it. Documents PR #12 remains OPEN / DRAFT / NOT MERGED. The stale pointer on Documents `main` is not considered fixed until PR #12 is merged and main-branch INDEX/LATEST are fetched and their exact Git blob SHAs verified.

## 6. Auditor review requests

1. Independently inspect exact candidate SHA `4b5a69568e0720d237f4f655ad91ad1bb21978bf` and manifest v2.89.
2. Recompute the source pins and artifact digest independently.
3. Inspect DEP-01 observation evidence and confirm SUT, adapter and oracle provenance remain separate.
4. Challenge the fixture-derived metadata validation and common-mode risks.
5. Confirm full original-edge preservation remains NOT VERIFIED absent a real production API or persisted record.
6. Re-run the regression suite and Level-2 replay independently, and inspect artifact contents.
7. Keep AUD-016-F-002 open until independent reproduction and explicit Auditor verdict.
8. Keep AUD-016-F-001 open until Documents main-branch readback after PR #12 merge.

## 7. Governance and acceptance

- PR #214 remains OPEN / DRAFT / NOT MERGED.
- No changes to `main` or ICM-001.
- No protected governance settings, secrets, keys, or trust roots changed.
- F-023 governance remains a separate partial blocker.
- Level 4 remains BLOCKED / NOT COMPLETE.
- Levels 5–8 remain deferred.
