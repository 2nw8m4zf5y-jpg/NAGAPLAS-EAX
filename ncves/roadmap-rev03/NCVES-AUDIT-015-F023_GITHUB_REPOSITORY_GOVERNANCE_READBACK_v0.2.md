# F-023 — Live GitHub Governance Readback v0.2

**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Readback date:** 2026-12-21  
**Source:** Live GitHub Rulesets API, ruleset ID 30025420  
**Main SHA observed:** `65627f204275f984e2b133f7a7e912062b7a4a4c`

## Live configuration

Ruleset `NAGAPLAS-MAIN-GOVERNANCE` is **active** and targets the default branch and `refs/heads/main`.

| Control | Live value |
|---|---|
| Required status check | Enabled |
| Required context | `NCVES required PR validation` |
| GitHub Actions integration ID | `15368` |
| Required PR approvals | 1 |
| Dismiss stale approvals on push | Enabled |
| Last Push Approval | Enabled |
| Review-thread resolution | Enabled |
| Code Owner Review | **Disabled** |
| Branch deletion | Blocked |
| Non-fast-forward updates | Blocked |
| Bypass actors | None |
| Strict up-to-date status-check policy | Disabled |

## Effective-test limitation

PR #214 targets engineering branch `engineering/ncves-audit015-f022-f023-level4-20261220`, not `main`. Its successful validation #64 proves that the required PR workflow passed on the PR merge ref `5058337897313dd28f4d1b2c4562a89760ac7784`. It does **not** prove that the effective ruleset blocks an unauthorized merge into `main`.

No negative merge-protection test against `main` was executed. No ruleset, branch protection, secret, access-control or repository setting was changed in this mission.

## Verdict

**F-023 = PARTIAL / NOT CLOSED.**

The required status check and Last Push Approval are enabled. Code Owner Review remains disabled. The effective enforcement path on `main` still requires a separately authorized and safely executed negative test.

