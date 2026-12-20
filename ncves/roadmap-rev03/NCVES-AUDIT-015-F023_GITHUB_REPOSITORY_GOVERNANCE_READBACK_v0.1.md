# F-023 — Effective GitHub governance read-back

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Exact read-back timestamp: 2026-12-20T06:18:00Z
- Main branch commit observed: `65627f204275f984e2b133f7a7e912062b7a4a4c`
- Ruleset: `30025420` / `NAGAPLAS-MAIN-GOVERNANCE`
- Enforcement: `active`
- Conditions: `~DEFAULT_BRANCH` and `refs/heads/main`; no excluded refs.
- Bypass actors: empty; current user's bypass: `never`.

## Effective rules read back

- Block branch deletion.
- Block non-fast-forward updates.
- Require pull request and one approving review.
- Dismiss stale approvals on new pushes.
- Require review-thread resolution.

## Controls not configured

- Required status checks: **none**. The successful `NCVES required PR validation` check (Run #10, `50590141312`, job `156102077226`) is not required by the ruleset.
- Approval of the most recent push: disabled.
- Code Owner review: disabled.
- No explicit status-check integration source is configured.

## Read-back limitations

The branch object reports `protected=true`, while its legacy branch-protection object reports `enabled=false`. The branch-protection detail endpoint returned HTTP 403 to the connected integration. The ruleset detail endpoint itself was readable and is the basis for the rule list above. No attempt was made to mutate or test protected `main`.

## Disposition

F-023 is **PARTIALLY IMPLEMENTED / NOT CLOSED**. The active ruleset provides meaningful protections, but the missing required checks and disabled last-push/Code Owner review controls prevent full closure. Production/owner policy acceptance and an independent effective-settings review remain separate requirements.
