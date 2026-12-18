# PH-00 Frozen Case and Acceptance Specification Excerpts v0.1

**NON-NORMATIVE NAVIGATION AID / READ-ONLY.** All source excerpts are verbatim; source paths, blob SHAs and line ranges are authoritative.

## Frozen case record
Source: `ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json`; blob `d741c5604ab8c32c03fa821eda8a22b6624bafe9`; lines 114-114.

```json
{entry,valid-output,missing-output,missing-test,stale-source}
```

## PH-00 specification
Source: `ncves/roadmap-rev03/sources/SRC-NCVES-PHASE-GATE-SPEC-v0.2.md`; blob `9c203d4d1f5612e6d57e73712152ca579c88affd`; lines 8-24.

```text
### PH-00 — Source recovery and authorization
- **Purpose:** Recover exact source identities, EAX continuity, live refs and bounded authority.
- **Required activities:** Retrieve all nine required documents; verify commit/blob; inspect PR #8/#162/#163; compare branch heads; inspect lifecycle records; record missing items as UNKNOWN.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: all mandatory sources, PR metadata, EAX archive. Outputs: source baseline, evidence intake, recovery log, drift report.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-00`
- **Mapped Gate:** Gate 1
- **PASS criteria:** PASS only if every required source is verified or explicitly blocked with impact; no substituted source; no approval inferred. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.
```
