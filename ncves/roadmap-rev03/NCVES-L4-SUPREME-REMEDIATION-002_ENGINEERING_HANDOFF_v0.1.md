# NAGAPLAS NCVES Level 4 — Engineering Remediation Handoff v0.1

**Mission:** `NCVES-L4-SUPREME-REMEDIATION-002`  
**Document status:** READY FOR ENGINEERING ACTION · LEVEL 4 BLOCKED / NOT COMPLETE  
**Audience:** NAGAPLAS Engineering Assistant  
**Prepared:** 2026-12-21  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`

## 1. Purpose and role boundary

This is an implementation handoff from the completed Auditor review. Engineering must remediate the confirmed DEP-01 observation/provenance defect, reconcile stale governance metadata, and produce a new exact-SHA evidence package.

The Independent Auditor is the originator of the finding and remains read-only for this work. Engineering must not rewrite, weaken, or close the Auditor's original finding. After the engineering correction and evidence publication, the Auditor will independently re-examine the new exact SHA.

This handoff is an engineering work instruction, not an audit acceptance, owner acceptance, merge authorization, or Level-4 completion declaration.

## 2. Live repository and PR identity

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Engineering branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Current branch / PR #214 head at handoff preparation: `4a85fb7fe6171569afa5e13a94fb99ee550c37b0`
- Full preflight candidate previously tested: `98ef09772b41932e51d980dcfd33e14f6e32df13`
- PR #214: OPEN / DRAFT / NOT MERGED.
- PR base: `engineering/ncves-audit015-f022-f023-level4-20261220`
- Main observed in the preceding live governance review: `65627f204275f984e2b133f7a7e912062b7a4a4c`; protected.
- The PR head, prior full-preflight candidate and main SHA are different identities. Do not conflate them.

The PR #214 description and linked historical records were observed to contain a stale head pointer (`c2c8dfccca7374b010b0abf694e561f89188c5b8`). Update only the relevant PR description/metadata if authorized and supported, and record the actual current head. Do not rewrite immutable historical evidence.

## 3. Verified evidence baseline and its limits

### 3.1 Full preflight on the earlier candidate

Run #342:
- Run ID: `50605483746`
- Exact source SHA: `98ef09772b41932e51d980dcfd33e14f6e32df13`
- Conclusion: SUCCESS.
- Python regression: 261/261.
- Registry integration: 89/89.
- Strict preflight: 250/250.
- Level-2 replay: 250/250.
- Level-3 boundary: 250/250.
- F-022 adversarial API: 31/31.
- Manifest v2.75 source pins: 78/78.
- Artifact ID: `17356923756`.
- Downloaded ZIP SHA-256 previously recomputed and matched GitHub metadata: `93670baeb4762ffbad611b0dee63a1ea2b478f09d10996b0f2f95058120d6bbf`.
- Artifact size: 1,868,884 bytes; 829 entries.

### 3.2 Latest PR validation

Run #54:
- Run ID: `50625619351`
- Head SHA: `4a85fb7fe6171569afa5e13a94fb99ee550c37b0`
- Conclusion: SUCCESS.
- This is PR validation evidence only. It does not replace a full preflight on the new remediation SHA, prove semantic correctness, or establish independent acceptance.

### 3.3 Semantic execution boundary

The 250-case set is not 250 independent semantic passes:
- 85 cases classified SUT_EXECUTED.
- 17 cases classified CONTROL_OBSERVED.
- 148 cases classified SOURCE_CAPTURE_ONLY.
- Independent semantic acceptance: 0/250.
- Locator semantic verdicts: 0/17.

The Level-2/Level-3 and preflight pass counts are structural, provenance, replay and boundary checks. Do not describe them as 250 independently accepted product behaviors.

## 4. Primary blocker: AUD-022-F-001 / DEP-01

**Auditor finding:** `AUD-022-F-001`  
**Status:** NOT RESOLVED / OPEN FOR ENGINEERING REMEDIATION.

### 4.1 Confirmed issue

The current observation path in `ncves/roadmap-rev03/adapters/dep01.py` constructs `observation.original_edges` by copying `raw_edges` from the same test fixture. The production dependency graph path in `ncves/engine/dependency_graph.py` returns the graph/SCC result but does not itself return the full original edge records with their metadata.

The tests then mutate the already-created observation. Therefore, the negative tests demonstrate that the oracle can detect mutations in a pre-formed observation. They do **not** establish that the real SUT preserved the original source-edge records through its actual processing path.

This is a provenance and claim-scope defect. Do not dismiss the existing negative tests; correct what they prove and how the observation is obtained.

### 4.2 Required engineering correction

1. Trace the real DEP-01 path from authoritative input through the production SUT and identify the actual SUT output or persisted record that can be observed.
2. Populate the observation from that actual SUT output/persisted record. Do not echo the fixture's `raw_edges` into the observation and label the result as SUT-preserved.
3. Preserve the authoritative fixture and frozen test-register identities. Do not rewrite fixture bytes, frozen register entries, decision IDs, or historical Auditor findings to make the test pass.
4. If the product/SUT has no operation or persisted representation that returns the original edge records, explicitly narrow the supported claim. In that case, mark original-edge preservation **NOT VERIFIED** and retain the relevant gate as blocked. Do not invent a product capability or infer preservation from the fixture.
5. Keep graph-result verification separate from original-record preservation and from Owner authority. A graph result may be correct while the overall acceptance remains BLOCKED.

### 4.3 Required adversarial regression tests

Tests must exercise the actual SUT observation boundary, not only mutate an already-constructed observation. Demonstrate rejection when the SUT output/persisted record:
- drops all original edges or one original edge;
- changes source or target, including reversing direction;
- changes relation type, dependency class, or strict-prerequisite metadata;
- substitutes an edge ID;
- inserts an unknown or duplicate edge;
- omits the original-edge field or returns an incomplete record;
- reports a correct SCC while the original-edge record is incomplete or inconsistent.

For each test, identify the input, actual SUT invocation, observed output/persisted record, expected result, actual result, and evidence identity. Where a mutation is not meaningful for the product contract, explain why rather than manufacturing a test.

### 4.4 Acceptance criteria for this finding

AUD-022-F-001 may move to engineering-fixed / retest-pending only when:
- the observation is demonstrably sourced from actual SUT output or persisted product state, or the claim is explicitly narrowed;
- negative tests exercise the real boundary and fail against the defective implementation where feasible;
- corrected tests pass on a new exact commit SHA;
- source pins, evidence records, and affected registers are reconciled append-only;
- the engineering report clearly separates graph correctness, original-edge preservation, and Owner-authority status.

The finding must remain open until the Independent Auditor has reviewed the new exact SHA and issued its own verdict. Engineering CI cannot close an Auditor finding.

## 5. F-023 governance reconciliation

The previous live read-back of ruleset `30025420` showed:
- Required check `NCVES required PR validation` enabled.
- One approving review required.
- Stale approvals dismissed on new pushes.
- Last Push Approval enabled.
- Review-thread resolution enabled.
- Branch deletion and non-fast-forward updates blocked.
- No bypass actors.
- Code Owner Review remains disabled.

Therefore F-023 is **PARTIAL / NOT CLOSED**, not “all governance absent” and not “fully complete.” Preserve this distinction in all current summaries and registers.

Engineering actions:
1. Correct stale narrative/status references in the PR description and any mutable successor tracking record so they reflect the live read-back above.
2. Preserve historical records as immutable; create linked successor revisions where a record requires correction.
3. Do not claim Code Owner Review is enabled. A verified Auditor GitHub user/team and valid CODEOWNERS mapping are still required.
4. Do not attempt to modify repository rulesets or protected-branch settings through source commits. No supported ruleset-write action was available in the prior connected session. Escalate that administrative action to the Owner through the authorized GitHub administrative path.
5. Do not infer that a successful PR validation on an engineering base branch proves enforcement against a merge to protected `main`.

## 6. Other findings and gates

| Item | Current status | Engineering treatment |
|---|---|---|
| F-022 | CI evidence 31/31 PASS; independent rerun pending | Preserve exact evidence; do not label independently accepted |
| F-035 | 78/78 source pins matched on the earlier candidate | Recheck pins against the new exact SHA |
| F-036 | Level-3 boundary checks 250/250 PASS on the earlier candidate | Preserve the fail-closed authority boundary; not semantic acceptance |
| F-037 | Earlier artifact/report hashes verified | Preserve prior evidence and bind new artifacts independently |
| F-038 | Successor registers and evidence reviewed; independent regression execution not performed | Do not close based solely on review or Engineering CI |
| Independent semantic acceptance | 0/250 | Remains an acceptance blocker |
| Locator semantic support | 0/17 | Remains an acceptance blocker |
| Production Auditor trust root | NOT PROVISIONED | Deferred blocker; no fabricated or self-issued trust anchor |
| External Auditor-controlled WORM/append-only evidence registry | NOT PROVISIONED | Deferred blocker; GitHub Engineering repository is not proof of independent custody |
| Owner acceptance | NOT GRANTED | Owner-only decision |

A signing key is **not required** to continue DEP-01 engineering remediation, run tests, produce exact-SHA CI evidence, or prepare the next Auditor handoff. Only cryptographic signing, externally trusted attestation, key-custody proof and any WORM-backed registry controls remain blocked/deferred.

## 7. Bounded execution plan

### WP-01 — Recover and inspect
- Read the current DEP-01 adapter, production dependency-graph implementation, all call sites, relevant tests, frozen fixture/register, active manifest, and linked finding/decision records.
- Confirm the actual branch head before editing.
- Produce a short requirement-to-source-to-test impact map.
- Do not edit until the observation boundary and source of truth are established.

### WP-02 — Correct observation provenance
- Implement the smallest contract-correct change that obtains the observed original-edge record from actual SUT output or persisted state.
- If no such SUT output exists, narrow the claim and retain NOT VERIFIED rather than fabricating one.
- Preserve graph PASS / overall BLOCKED when Owner authority is unauthenticated.

### WP-03 — Adversarial regression and impact sweep
- Add the real-boundary negative tests in §4.3.
- Run the focused DEP-01 suite and all affected regression tests.
- Confirm the tests fail against the pre-correction path where feasible.
- Check for unintended changes to fixture authority, frozen register, decision IDs, manifest pins, and evidence semantics.

### WP-04 — Append-only record reconciliation
- Update the active findings/correction register, Level-4 progress ledger, engineering completion ledger, DEP-01 work package, and relevant evidence index as successor records.
- Preserve previous versions and the Auditor's original finding text.
- Explicitly record any unsupported claim as NOT VERIFIED.
- Synchronize the PR description's head SHA and status summary with live GitHub state.

### WP-05 — Exact-SHA build, test and evidence
- Commit the correction on the existing authorized engineering branch; do not modify `main`.
- Run the full required preflight and PR validation against the exact new SHA.
- Retrieve the resulting artifact and recompute its SHA-256 from downloaded bytes.
- Bind every report, test, source pin, fixture, run, attempt and artifact to the exact new SHA.
- Read back all published records and verify their Git blob identities and contents.

### WP-06 — Auditor handoff
- Prepare a separate Auditor handoff containing the exact new SHA, commit, test/run IDs, raw outputs, artifact digest, source pins, changed files, negative-test matrix, residual risks, and all unresolved gates.
- Do not ask the Auditor to implement the correction.
- The Auditor independently re-examines the actual SUT observation provenance and adversarial tests and returns an Auditor-owned finding verdict.
- Do not claim Level 4 completion until every mandatory gate and Owner acceptance requirement is satisfied.

## 8. Authority and non-goals

Authorized scope: investigate and correct DEP-01 engineering code/tests and append-only engineering evidence on the existing feature branch; reconcile mutable tracking metadata; run builds/tests/CI and publish evidence.

Not authorized:
- merging PR #214 or any other PR;
- modifying `main`, ICM-001, protected branch settings, repository rulesets, secrets, credentials or access controls;
- generating or substituting a fake Auditor key/trust root;
- creating paid cloud resources or changing deployments;
- weakening frozen test/register/fixture authority or deleting historical evidence;
- advancing NCVES to Levels 5–8 before Level 4 is complete.

Escalate administrative settings, identity/custody provisioning, cost-bearing resources, normative conflicts and owner-only acceptance decisions.

## 9. Required completion report from Engineering

The next Engineering response/report must state:
1. exact base and resulting commit SHA;
2. exact changed paths and why each change is needed;
3. the actual SUT observation source, with code path and data-flow proof;
4. tests added/changed, including pre-fix failure and post-fix pass evidence where feasible;
5. exact commands/workflows, run IDs, attempts, exit statuses and logs;
6. artifact ID, byte size and recomputed SHA-256;
7. manifest/register/fixture identities and source-pin results;
8. append-only successor record paths and blob SHAs;
9. updated PR #214 head and PR description status;
10. remaining blockers, especially F-023, 0/250 semantic acceptance, 0/17 locator verdicts, trust-root/registry provisioning, Auditor verdict and Owner acceptance.

**Exit status for this handoff:** Engineering action requested. AUD-022-F-001 remains NOT RESOLVED until actual-SUT provenance is demonstrated and the Independent Auditor independently verifies the correction. NCVES Level 4 remains BLOCKED / NOT COMPLETE.
