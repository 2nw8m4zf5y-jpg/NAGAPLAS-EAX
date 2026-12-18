# PH-00 Runner Allocation Diagnostic v0.1

**Classification:** NON-NORMATIVE CI INFRASTRUCTURE EVIDENCE / NOT TEST EXECUTION  
**Case:** CASE 001 / 250 — PH-00  
**Branch:** `engineering/ncves-supreme-remediation-20261218`  
**Exact tested source commit:** `b7ce3246da167a7032efc2deffc4f9a1bee64d1d`

## 1. Runner fallback implemented

The preflight and GigaChat workflows were changed to the documented GitHub-hosted `ubuntu-slim` runner class. Both workflow timeouts were set to 15 minutes, the documented maximum for this runner class. The workflow changes and this attempt are recorded in commit `b7ce3246da167a7032efc2deffc4f9a1bee64d1d`.

## 2. Exact-SHA execution results

| Workflow | Run | Job | Runner label | Job state | Runner ID | Steps |
|---|---:|---:|---|---|---:|---:|
| NCVES Rev0.3 Automated Source Preflight | `50387730778` (#180) | `155457163105` | `ubuntu-slim` | QUEUED at read-back | NOT ASSIGNED | 0 |
| NCVES GigaChat Read-Only Audit Fallback | `50387730645` (#12) | `155457162403` | `ubuntu-slim` | FAILURE before steps | 0 | 0 |

Both runs target exact HEAD `b7ce3246da167a7032efc2deffc4f9a1bee64d1d`.

## 3. Previous standard-runner retry evidence

The preceding `ubuntu-latest` preflight attempt 4 (run `50386085980`, job `155456182229`) and `ubuntu-24.04` GigaChat attempt 4 (run `50386377834`, job `155456296027`) both completed before steps with `runner_id=0`, empty runner name and `steps=[]`.

The move to `ubuntu-slim` did not yet produce a GigaChat runner assignment. The preflight remains queued without an assigned runner at this checkpoint. No tests, fixture materializers, adapter execution, or GigaChat API request have run.

## 4. Cause assessment and boundary

The public GitHub Status history reports no incident on 2026-12-18. This does not rule out a repository/account-specific Actions restriction. The current GitHub connector exposes repository/workflow/run operations but not account billing usage or Actions budget settings. Therefore the root cause of runner unavailability remains UNKNOWN. Exhausted included minutes, a zero-dollar budget, or other account-level restrictions are possibilities only, not verified findings.

Do not authorize paid overage, alter billing settings, or change repository access controls as an engineering workaround. The account owner must inspect Actions usage/budget settings if the `ubuntu-slim` job also terminates without a runner.

## 5. Honest disposition

- Runner allocation on standard Ubuntu labels: NOT AVAILABLE in observed attempts.
- Runner allocation on `ubuntu-slim`: GigaChat NOT AVAILABLE; preflight QUEUED / NOT ASSIGNED at capture.
- Tests on exact SHA: NOT EXECUTED.
- Independent GigaChat verdict: NOT EXECUTED.
- PH-00 acceptance: OPEN / BLOCKED.
- Completed cases: 0/250.
- CASE 002: NOT OPENED.
