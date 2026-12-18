# PH-00 Runner Allocation Diagnostic v0.2

**Classification:** NON-NORMATIVE CI INFRASTRUCTURE EVIDENCE / NOT TEST EXECUTION  
**Case:** CASE 001 / 250 — PH-00  
**Observed branch HEAD:** `5d96aeb092047224fb7d73bee376ec841136fabf`  
**Exact source commit tested by both workflows:** `b7ce3246da167a7032efc2deffc4f9a1bee64d1d`

## 1. Final read-back of the ubuntu-slim attempt

The exact-SHA preflight run `50387730778` (#180), job `155457163105`, label `ubuntu-slim`, completed FAILURE before any step. The raw GitHub job record reports:

- `runner_id=0`
- empty `runner_name`
- `steps=[]`

The exact-SHA GigaChat run `50387730645` (#12), job `155457162403`, label `ubuntu-slim`, likewise completed FAILURE before any step with `runner_id=0`, empty runner name and `steps=[]`.

## 2. Combined runner allocation evidence

All attempted runner labels failed before executing any workflow step:

| Runner label | Workflow | Exact run/job | Observed result |
|---|---|---|---|
| `ubuntu-latest` | Preflight | `50386085980` / `155456182229` attempt 4 | runner_id=0, no steps |
| `ubuntu-24.04` | GigaChat | `50386377834` / `155456296027` attempt 4 | runner_id=0, no steps |
| `ubuntu-slim` | Preflight | `50387730778` / `155457163105` attempt 1 | runner_id=0, no steps |
| `ubuntu-slim` | GigaChat | `50387730645` / `155457162403` attempt 1 | runner_id=0, no steps |

The public GitHub Status history reports no incident on 2026-12-18. That is not proof that the user's repository/account is unrestricted. The current connector cannot read account-level billing usage or Actions budget controls. The root cause remains UNKNOWN.

## 3. Execution and audit disposition

- Preflight Python tests: NOT EXECUTED.
- Fixture materializers: NOT EXECUTED.
- PH-00 adapter: NOT EXECUTED.
- Functional runner: NOT EXECUTED.
- GigaChat API call: NOT EXECUTED.
- Independent Auditor verdict: NOT EXECUTED.
- PH-00 acceptance: OPEN / BLOCKED.
- Completed cases: 0/250.
- CASE 002: NOT OPENED.

## 4. Required external prerequisite

The GitHub account owner must inspect Actions included usage and budget controls for the account/repository. The engineering session does not have billing visibility and must not change budgets, add payment methods, or authorize paid overage. Once the account owner confirms that Actions usage is permitted, the workflows can be retried on the exact current branch HEAD.

This is a bounded infrastructure blocker, not evidence of a defect in NCVES application code and not a passing or failing test verdict.
