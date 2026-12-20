# F-023 — Proposed GitHub repository governance for NAGAPLAS-EAX

- Proposal: `NCVES-AUDIT-015-F023-GOVERNANCE-PROPOSAL-001`
- Revision: 0.1
- Status: **PROPOSED / BLOCKED_OWNER_AUTHORIZATION**
- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Target: `refs/heads/main`
- Source finding: NCVES-AUDIT-015, Documents blob `d2a6bbaa3fee15c124fb12582146166aa714cbfd`
- No administrative setting has been changed by Engineering.

## 1. Observed baseline

The Independent Auditor reports that GitHub branch metadata for `main` returned `protected=false`, the repository rulesets endpoint returned an empty list, and the audited feature branch was also unprotected. The branch-protection detail endpoint returned HTTP 403 to the connected integration. The audited commit was reported unsigned. These observations do not prove tampering; they show that effective server-side change-control protections were not established by the available read-back.

## 2. Proposed ruleset

Create one active repository ruleset targeting only `refs/heads/main`.

| Control | Proposed setting | Verification requirement |
|---|---|---|
| Enforcement | Active | Read back ruleset ID, target, enforcement and update timestamp |
| Pull requests | Require PR before merge | Confirm direct pushes are rejected for ordinary actors |
| Reviews | At least 1 approving review | Confirm self-approval is not counted |
| Stale approvals | Dismiss approvals after new changes | Confirm effective setting |
| Last push approval | Require approval of most recent push by someone other than pusher | Confirm effective setting |
| Review conversations | Require all review conversations resolved | Confirm effective setting |
| Status checks | Require exact NCVES PR validation check(s) | Confirm check context and GitHub Actions source integration ID |
| Branch freshness | Require branch up to date before merge | Enable strict required checks |
| Force pushes | Block non-fast-forward updates | Confirm force push rejected |
| Deletion | Block branch deletion | Confirm delete rejected |
| Linear history | Require linear history if compatible with the owner's merge policy | Owner decision and effective read-back |
| Signed commits | Optional owner decision; see §5 | Do not enforce until signer/key process is selected and tested |

**Required-check caveat:** the current `NCVES Rev0.3 Automated Source Preflight` workflow is triggered by `push` and `workflow_dispatch`, not `pull_request`. Its current job name is `Structural, identity and regression preflight`. Do not require this check on PRs until a dedicated PR-triggered validation workflow is implemented and observed on a test PR. Recommended dedicated workflow check context: `NCVES required PR validation`. Bind the exact check to the GitHub Actions integration ID read from GitHub's own check-run metadata. Do not guess or hardcode an unverified integration ID.

## 3. Review restrictions

Recommended minimum:
- One approval from a reviewer other than the PR author.
- Dismiss stale approvals when new commits are pushed.
- Require approval of the most recent push by someone other than the pusher.
- Require all review conversations resolved.
- If a verified `CODEOWNERS` file is introduced and maintained, require Code Owner review for protected paths. Do not claim this control is active until the file and ruleset are read back.
- Keep PR #210 Draft and PR #209 Draft until their independent review and required checks are complete.

## 4. Bypass and emergency recovery

- Configure no standing bypass actors in the ruleset.
- Do not silently exempt repository administrators from the stated review/check policy. Confirm the platform's actual administrator-bypass behavior during read-back.
- Emergency recovery must be owner-authorized, time-bounded, documented in an issue/change record, limited to the minimum necessary actor and scope, and followed by restoration of the ruleset and a verification read-back.
- Preserve the emergency change, actor, timestamps, rationale, affected refs and before/after ruleset snapshots. A recovery exception must not become a permanent invisible bypass.

If GitHub's plan or repository policy cannot technically prevent a particular administrator bypass, record that as a residual risk rather than claiming the control is enforced.

## 5. Signed commits

GitHub reported the audited commit as unsigned. This is a provenance limitation, not evidence of malicious modification.

Owner decision required:
1. Whether signed commits are mandatory for `main`.
2. Accepted signing method(s), such as verified SSH or GPG signatures.
3. How the owner and automation identities obtain, protect, rotate and revoke signing credentials.
4. Whether automated commits can be signed without exposing private keys to general CI jobs.

Do not enable a required-signature rule until the selected signing process has been tested on a non-protected branch and GitHub reports the resulting commits as verified. Never place signing private keys in the repository or ordinary CI logs.

## 6. Suggested ruleset structure (non-operative)

The following is a policy outline, not an API-ready payload. Resolve the status-check integration ID and owner choices before applying it.

```yaml
target:
  branch: refs/heads/main
enforcement: active
bypass_actors: []
rules:
  - pull_request:
      required_approving_review_count: 1
      dismiss_stale_reviews_on_push: true
      require_last_push_approval: true
      required_review_thread_resolution: true
  - required_status_checks:
      strict_required_status_checks_policy: true
      contexts:
        - NCVES required PR validation
  - non_fast_forward: {}
  - deletion: {}
  - required_linear_history: {} # owner decision
  - required_signatures: {}      # owner decision; enable only after signing pilot
```

This outline deliberately does not invent the GitHub Actions integration ID, CODEOWNERS ownership, administrator bypass semantics or signing-key setup.

## 7. Owner implementation procedure

1. Open the NAGAPLAS-EAX repository on GitHub.
2. Open **Settings → Rules → Rulesets**.
3. Create a repository ruleset targeting branch `main`.
4. Apply the review, status-check, force-push and deletion policies above.
5. Keep bypass actors empty unless the owner explicitly approves a narrowly scoped recovery actor.
6. Before enabling required checks, implement and observe the dedicated PR-triggered validation workflow on a test PR; read the exact check name and source integration ID from GitHub.
7. Save the ruleset.
8. Read back the saved ruleset through an authorized administrative session. Verify target branch, enforcement state, every rule, bypass actors and exact status-check source.
9. Test using a disposable non-protected branch/PR: direct push to main must be blocked; missing review must block merge; missing required check must block merge; force-push and branch deletion must be rejected.
10. Record the effective ruleset ID, configuration snapshot/hash, test evidence, timestamp and reviewer. Recheck after changes to workflows, repository ownership, plan, teams or access permissions.

## 8. Periodic audit

- Monthly effective-ruleset read-back.
- Immediate review after owner/team/permission changes, workflow renames, branch renames, repository transfer or GitHub plan changes.
- Verify required checks still originate from the approved GitHub Actions integration and are not spoofable by another app.
- Verify no unexpected bypass actors or inactive/overlapping rulesets exist.
- Preserve before/after snapshots and audit events append-only.

## 9. Acceptance boundary

F-023 remains **BLOCKED_OWNER_AUTHORIZATION** until:
- the owner explicitly authorizes application of the selected policy;
- GitHub confirms the ruleset is active for `main`;
- exact review restrictions and required status-check sources are read back;
- force-push and deletion protections are confirmed;
- bypass behavior is documented and tested;
- signed-commit status is either owner-approved and verified or explicitly deferred by the owner.

A committed proposal, Draft PR, green CI run or unsigned/unchecked configuration file does not establish effective GitHub repository protection.
