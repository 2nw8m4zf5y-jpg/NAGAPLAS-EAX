# HRA-003 — Finite-state comparison of NCGS bootstrap options A/B/C

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Target: NAGAPLAS-CGF-001 / proposed Rev0.3.2
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Observed source blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d
Research branch baseline: 3e5f2da060ccd2b44147047116b66768eebcff2e
Status: RESEARCH MODEL / NOT NORMATIVE / OWNER DECISION REQUIRED

## 1. Exact normative constraints

The current source §§24.9–24.10 states:
- AC-018 generates and validates a deterministic baseline for the initial approved contract set.
- The bootstrap manifest contains the exact NCGS revision spec_hash, approval record and APPROVED event.
- AC-022 requires two pilot contracts to pass metadata, graph, lifecycle, evidence and baseline validation.
- AC-022 PASS is a precondition to owner approval.
- The one-time exception deferring AC-018 is expressly limited to initial ratification of Rev0.2.0 and cannot be reused for later NCGS revisions.

The currently proposed source identifies itself as Rev0.3.2. Therefore, the Rev0.2.0 exception does not apply to Rev0.3.2 under the literal text.

## 2. State model

State vector:
- C: a separately defined provisional candidate baseline exists and is validated;
- P: AC-022 pilot validation has PASS;
- A: the exact revision has an owner approval event;
- F: the final authoritative AC-018 manifest exists and validates;
- X: activation has occurred.

Initial state: (C=0, P=0, A=0, F=0, X=0).

Safety invariants:
1. X implies A and F.
2. A is bound to the exact revision and spec_hash.
3. F contains that exact approval decision and APPROVED event.
4. Candidate baseline, if used, is non-authoritative and cannot imply APPROVED or ACTIVE.
5. Candidate and final manifests have distinct identities and hashes; final is newly generated, not a mutable rewrite of candidate.
6. No owner approval is inferred from CI, repository presence or pilot PASS.

The model explores the complete reachable state space for each policy configuration by breadth-first search. It is not a production lifecycle validator.

## 3. Option definitions and reachability

| Option | Exception scope | AC-022 baseline semantics | Reachable controlled activation? | Result |
|---|---|---|---|---|
| A | Rev0.2.0 only | Final AC-018 manifest | No for Rev0.3.2 | Exception is out of scope; final manifest requires approval while approval gate requires AC-022 |
| B | Retargeted to first exact ratification revision | Unspecified; conservative final-manifest interpretation | No | Scope problem is addressed, but artifact required by AC-022 remains undefined |
| C | Rev0.2.0 only | Defined provisional candidate baseline | No for Rev0.3.2 | Pilot validation can pass, but AC-018 remains a pre-approval requirement for Rev0.3.2 |
| B+C | Retargeted once to first exact ratification revision | Defined provisional candidate baseline, separate from final manifest | Yes, in the model | Candidate → pilots PASS → owner approval → final manifest → activation |

Reachable B+C trace:
1. generate provisional candidate baseline;
2. validate two pilots against it and record AC-022 PASS;
3. owner approves the exact pinned revision;
4. generate and validate a distinct final AC-018 manifest containing the approval record and APPROVED event;
5. activate only after final manifest validation.

A/B/C are not three complete alternatives. B+C is a combined candidate policy. It is not selected or normative.

## 4. Important qualifications

- Option A may provide a one-time bootstrap for Rev0.2.0 itself, but it does not, by itself, specify a complete subsequent Rev0.3.2 approval path. The current source's explicit Rev0.2.0 scope cannot be silently extended.
- Option B alone is insufficient because it does not define the artifact AC-022 validates. If that artifact is the final AC-018 manifest, the cycle remains.
- Option C alone is insufficient for Rev0.3.2 because the current exception still does not defer AC-018 for that revision.
- B+C is feasible only if the owner chooses both policy changes and the contract specifies exact candidate/final artifact schemas, identity, hash inputs, revision pinning, validation scope, provenance, retention, and fail-closed conversion rules.
- A provisional manifest must not be called an approved baseline, must not enter the active normative set, and must not be accepted as evidence that AC-018 passed.
- The candidate manifest must be immutable once issued. The final manifest must be a new artifact with a separate ID/hash and a reference to the exact candidate artifact used for pilot validation.
- The model assumes final AC-018 requires the approval event because §24.10 says the manifest includes it. If the owner intends a different meaning, the normative text must define that meaning explicitly.

## 5. Counterexamples

CE-013-A: Rev0.3.2 with Rev0.2.0-only exception. No transition can satisfy the approval guard before final manifest; no final manifest can be generated before approval.
CE-013-B: exception retargeted but AC-022 still requires final manifest. AC-022 cannot pass before approval; approval cannot occur before AC-022.
CE-013-C: provisional candidate allows AC-022 to pass, but the Rev0.2.0-only exception still does not defer AC-018 for Rev0.3.2.
CE-013-D: later revision 0.3.3 cannot inherit a one-time exception targeted to 0.3.2.

## 6. Proposed acceptance conditions if owner selects B+C

These are proposed requirements for owner consideration, not silently adopted normative text:
- Candidate baseline has a distinct type and namespace, e.g. CANDIDATE_PILOT_BASELINE; it is not an AC-018 manifest.
- Candidate baseline binds the exact NCGS contract_id, revision, spec_hash, source commit/blob identity, pilot contract IDs/revisions/spec_hashes, graph snapshot, metadata snapshot, evidence snapshot and validator version.
- Candidate baseline has no approval status, no APPROVED event and no active_normative_set authority.
- AC-022 validates two pilots against the immutable candidate baseline and records the exact candidate ID/hash.
- The one-time exception applies only to the exact first ratification revision named by an immutable owner decision; it cannot be reused for any other revision or contract.
- Approval decision is an immutable owner-authored record bound to exact revision/spec_hash and references AC-022 evidence.
- Final AC-018 manifest is generated after approval, references the exact approval decision/event and candidate baseline, and has its own canonical bytes, ID and hash.
- Activation is prohibited until final AC-018 validation passes.
- Candidate validation, approval or final manifest failure never mutates prior artifacts; retries create separately identified attempt records.

## 7. Verdict

PROVEN FROM SOURCE: Rev0.2.0-only exception does not cover the current Rev0.3.2 proposal.
PROVEN WITHIN THE EXPLICIT MODEL: A, B-alone and C-alone have no reachable activation path under their stated semantics; B+C has a path.
NOT PROVEN: that B+C is the owner's intended policy or the only possible policy.
UNKNOWN / UNDERSPECIFIED: canonical candidate artifact format, candidate hash definition, pilot snapshot semantics, one-time exception authority, final manifest schema, and exact adoption/migration policy.
NOT EXECUTED AT AUTHORING: new GitHub CI tests. CI status must be appended only after exact-commit execution is observed.
OWNER DECISION REQUIRED: whether to adopt B+C, choose another policy, or amend the acceptance criteria by explicit owner decision.

No Documents normative source was modified by this research tranche.

## 8. Exact-head CI evidence

On EAX commit `523db0837d19b385b60d16e2930e69a46670e35c`:
- Push run `49170158848`, job `151258835785`: SUCCESS; 241 tests in 0.173s.
- PR run `49170165747`, job `151258857327`: SUCCESS; 244 tests in 0.176s.
- All seven new bootstrap tests passed in both.
- Three existing GigaChat runner tests are present in PR log but absent from push log. Cause UNKNOWN; full-suite count reproducibility is not established.

## 9. CI source-identity correction

The earlier interpretation of the 241-vs-244 test count difference as unexplained is superseded by direct source comparison.

- Push run 49170158848 tested branch head `523db0837d19b385b60d16e2930e69a46670e35c`: 241 tests.
- PR run 49170165747 tested synthetic merge commit `9cb5a94d7e69f247d8079d7f03c4ea8771154a0e`: 244 tests. Merge parents were the branch head and base `74c0383a8c35c318cd0784334f2d9ac70e010260`.
- The PR merge tree's GigaChat test file contains exactly three additional methods inherited from base. This explains the complete delta; no flaky collection defect was demonstrated.
- The previous "exact-head CI" wording for the PR run was inaccurate. It was an integration merge-tree run, not a head-only run.
- Workflow source-identity and path-filter correction has been committed separately; its CI is pending.

