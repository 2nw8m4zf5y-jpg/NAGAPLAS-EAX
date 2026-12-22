# NAGAPLAS REV0.3 ENGINEERING → INDEPENDENT AUDITOR HANDOFF v3.7

**Created UTC:** 2026-12-20T12:12:00Z  
**Status:** SCOPED ENGINEERING CORRECTIONS VERIFIED · CURRENT PR VALIDATION SUCCESS · LEVEL 4 BLOCKED · INDEPENDENT AUDIT NOT EXECUTED · OWNER ACCEPTANCE NOT GRANTED  
**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Supersedes as the current handoff snapshot:** v3.6. The prior v3.6 file is retained unchanged; its document heading says v3.4 and its final validation entry stops at Run #51. This successor corrects the current PR-head and CI references without rewriting history.

## 1. Exact source and PR identities

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Feature branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- **Implementation candidate tested by full preflight:** `98ef09772b41932e51d980dcfd33e14f6e32df13`
- **Current PR head:** `c2c8dfccca7374b010b0abf694e561f89188c5b8`
- PR #214: OPEN / DRAFT / NOT MERGED.
- PR base: `engineering/ncves-audit015-f022-f023-level4-20261220` at `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- Compare from implementation candidate to current PR head: 4 commits ahead, 0 behind. The complete file comparison reports documentation/evidence/ledger additions and updates only; no production implementation or test source changes occurred after candidate `98ef097...`.
- The implementation candidate SHA and the current PR head SHA are distinct identities and must not be conflated.

## 2. Engineering corrections and exact-SHA verification

### AUD-022-F-001 — DEP-01 original-edge oracle integrity

- Adapter and engineering reference oracle compare the actual original-edge collection and semantic tuple: edge ID, source, target, relation type, dependency class, strict prerequisite, cardinality, uniqueness, direction, observed IDs, cyclic IDs and metadata consistency.
- Positive and adversarial regression cases reject missing, extra, duplicate, reversed, relabelled, substituted and inconsistent edges.
- The oracle uses pairwise reachability rather than the production Tarjan SCC implementation. This is algorithmic separation only; it is not role-independent verification and does not authenticate Owner authority.

### F-038 — derived register/evidence consistency

- Successor records: TEST_DISPOSITION_REGISTER v0.10, FIXTURE_READINESS_REGISTER v0.6 and CI_EVIDENCE_RECORD_RUN335 v0.2.
- The cross-register regression recomputes Git blob identities and checks the actual fixture, payload digest, Owner Decision Record 003, evidence path and artifact references.

### Full preflight — Run #342

- Workflow: NCVES Rev0.3 Automated Source Preflight.
- Run ID `50605483746`, job `156149730254`, attempt 1.
- Exact source SHA: `98ef09772b41932e51d980dcfd33e14f6e32df13`.
- Conclusion: SUCCESS.
- Python regression: 261/261.
- Registry integration: 89/89.
- Strict preflight: 250/250.
- Level-2 replay: 250/250.
- Level-3 boundary: 250/250.
- F-022 adversarial API: 31/31.
- Manifest v2.75 source pins: 78/78 (25 implementation, 17 regression, 36 execution configuration).
- Artifact #17356923756: 1,868,884 bytes; SHA-256 `93670baeb4762ffbad611b0dee63a1ea2b478f09d10996b0f2f95058120d6bbf`, recomputed from downloaded bytes in the recorded engineering evidence.
- Artifact/report/case/fixture/F-022 evidence integrity remains as documented in NCVES-REPORT-023 and evidence records.

### Current PR-head validation — Run #52

- Workflow: NCVES Required PR Validation.
- Run ID `50607599922`, job `156156398612`, attempt 1.
- PR head SHA: `c2c8dfccca7374b010b0abf694e561f89188c5b8`.
- Workflow checked out the PR merge ref and the log confirms full merge commit `e8488833d64dc3f3f5a8fbdc5a54a9c3d12f35fd`, merging PR head `c2c8dfccca7374b010b0abf694e561f89188c5b8` into base `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- Conclusion: SUCCESS.
- Python regression: 261/261; registry integration: 89/89.
- This is PR merge-ref validation, not a direct checkout of the PR head and not a replacement for the exact-candidate preflight Run #342.
- No separate preflight run on documentation-only PR head `c2c8dfccca7374b010b0abf694e561f89188c5b8` is claimed. The implementation and test source did not change after exact candidate `98ef097...`.

## 3. Current findings and acceptance boundary

| Finding / gate | Engineering state | Remaining condition |
|---|---|---|
| AUD-022-F-001 | ENGINEERING VERIFIED | Independent Auditor retest pending |
| F-038 | ENGINEERING VERIFIED | Independent Auditor review pending |
| F-022 | 31/31 engineering tests PASS | Independent Auditor retest pending |
| F-023 | PARTIAL | Ruleset lacks required status checks; Code Owner review and last-push approval are disabled; classic branch-protection API returns 403 |
| F-035 | 78/78 source pins verified | Independent Auditor retest pending |
| F-036 | Level-3 boundary 250/250 engineering PASS | Independent Auditor review pending |
| F-037 | Artifact/report hashes engineering-verified | Independent Auditor review pending |
| Independent semantic case verdicts | 0/250 | Auditor-owned verdicts absent |
| Locator semantic support | 0/17 | Auditor-owned semantic support absent |
| Production Auditor trust root / externally controlled evidence registry | NOT PROVISIONED | Requires authorized production trust/custody provisioning |
| Independent Auditor execution | NOT EXECUTED | Read-only audit must be performed by the separate Auditor role |
| Owner acceptance | NOT GRANTED | Owner-only decision |

## 4. F-023 governance readback

Live ruleset #30025420 was fetched at the current repository state:

- Enforcement: ACTIVE.
- Targets: default branch and `refs/heads/main`.
- Requires one PR approval, dismisses stale approvals, resolves review threads, blocks deletion and non-fast-forward updates, and has no bypass actors.
- It does **not** configure required status checks.
- `require_code_owner_review=false`.
- `require_last_push_approval=false`.
- The classic branch-protection endpoint returned HTTP 403 `Resource not accessible by integration`.

No repository settings, rulesets, permissions or branch protections were changed. Engineering cannot repair this gate through source code. It remains an Owner/authorized-administrator action.

## 5. Auditor request

The Independent Auditor must remain READ-ONLY and independently:

1. Reproduce the baseline AUD-022-F-001 counterexample at the preserved baseline SHA.
2. Independently derive expected edge semantics from the frozen source/fixture, then challenge the corrected adapter/oracle without reusing its expected-result logic.
3. Re-run the positive and adversarial DEP-01 cases on exact candidate SHA `98ef09772b41932e51d980dcfd33e14f6e32df13`.
4. Inspect F-038 cross-register identity and evidence bindings.
5. Independently retrieve and hash artifact #17356923756, verifying source/run linkage and member digests.
6. Re-evaluate F-022, F-023, F-035, F-036, F-037, AUD-022-F-001 and F-038 without inheriting Engineering VERIFIED labels.
7. Review all 250 case dispositions and 17 locator excerpts for semantic support; record only Auditor-owned verdicts supported by evidence.
8. State whether the trust-root and external-custody requirements can be met with currently provisioned infrastructure.
9. Issue a bounded independent verdict for Level 4. Do not assign Owner acceptance.

Use the read-only addendum `NCVES_REV03_DEP01_AUDITOR_HANDOFF_ADDENDUM_v0.2.md` and the referenced reports/registers/evidence.

## 6. Sequence and exclusions

- Finish Level 4 first.
- Levels 5, 6 and 7 remain deferred until Level 4 has passed its required gates.
- Level 8 remains deferred until after Levels 5–7; its architecture is unchanged.
- Do not merge PR #214 or Documents PR #12.
- Do not modify `main`, change settings/secrets, provision production credentials, release or deploy.
- Engineering self-review is not independent audit. CI success is not semantic acceptance. No Owner acceptance is claimed.

**Final status: LEVEL 4 BLOCKED / NOT COMPLETE.**
