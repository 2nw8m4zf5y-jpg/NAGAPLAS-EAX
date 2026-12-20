# Exact source snapshot

Original source: `ncves/roadmap-rev03/NCVES-AUDIT-015-F023_GITHUB_REPOSITORY_GOVERNANCE_READBACK_v0.1.md`
Original Git blob SHA: `62df829c8f59ed78cdaf2e61491fad34438167d8`
Original source line range: 1-33
Source commit: `1c50ee41a019aeff3e2c5edbde2b141312a22bcc`

The numbered lines below preserve original source line numbers. The snapshot is a review transport artifact; cite both the original source path/line range and this snapshot's local line range. No runtime source was changed.

```text
0001 | # F-023 — Effective GitHub governance read-back
0002 | 
0003 | - Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
0004 | - Exact read-back timestamp: 2026-12-20T06:18:00Z
0005 | - Main branch commit observed: `65627f204275f984e2b133f7a7e912062b7a4a4c`
0006 | - Ruleset: `30025420` / `NAGAPLAS-MAIN-GOVERNANCE`
0007 | - Enforcement: `active`
0008 | - Conditions: `~DEFAULT_BRANCH` and `refs/heads/main`; no excluded refs.
0009 | - Bypass actors: empty; current user's bypass: `never`.
0010 | 
0011 | ## Effective rules read back
0012 | 
0013 | - Block branch deletion.
0014 | - Block non-fast-forward updates.
0015 | - Require pull request and one approving review.
0016 | - Dismiss stale approvals on new pushes.
0017 | - Require review-thread resolution.
0018 | 
0019 | ## Controls not configured
0020 | 
0021 | - Required status checks: **none**. The successful `NCVES required PR validation` check (Run #10, `50590141312`, job `156102077226`) is not required by the ruleset.
0022 | - Approval of the most recent push: disabled.
0023 | - Code Owner review: disabled.
0024 | - No explicit status-check integration source is configured.
0025 | 
0026 | ## Read-back limitations
0027 | 
0028 | The branch object reports `protected=true`, while its legacy branch-protection object reports `enabled=false`. The branch-protection detail endpoint returned HTTP 403 to the connected integration. The ruleset detail endpoint itself was readable and is the basis for the rule list above. No attempt was made to mutate or test protected `main`.
0029 | 
0030 | ## Disposition
0031 | 
0032 | F-023 is **PARTIALLY IMPLEMENTED / NOT CLOSED**. The active ruleset provides meaningful protections, but the missing required checks and disabled last-push/Code Owner review controls prevent full closure. Production/owner policy acceptance and an independent effective-settings review remain separate requirements.
0033 | 
```
