# NCVES Rev0.3.3 — DEP-01 Functional Observation Addendum

**Classification:** NON-NORMATIVE ENGINEERING EXECUTION EVIDENCE  
**Mission:** NCVES-REV033-ENGINEERING-REMEDIATION-001  
**Code commit:** `5b308a7dbdd5f3c58cf8af12cb4e16e941e38eea`  
**CI:** [Run #24](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50113839932)  
**Status:** SUT OBSERVATION EXECUTED / INDEPENDENT ORACLE PENDING

## Implemented

- Added deterministic SCC analysis in `ncves/engine/dependency_graph.py`.
- Routed registry cycle detection through the shared SCC-based implementation in `ncves/engine/registry.py`.
- Added the DEP-01 adapter in `ncves/roadmap-rev03/adapters/dep01.py`.
- Updated the functional runner to persist raw SUT observations without issuing a verdict when the independent Auditor oracle is absent.
- Added an adapter manifest with DEP-01 only; no oracle binding is registered.
- Added regression coverage for DEP-01, acyclic graphs, self-loops, disjoint SCCs with bridge edges, and overlapping cycles.

## CI #24 evidence

- Run ID: `50113839932`; exact head SHA: `5b308a7dbdd5f3c58cf8af12cb4e16e941e38eea`; conclusion: SUCCESS.
- Regression tests: **28/28 PASS**.
- Structural/source-identity preflight: **250/250 PASS**.
- Functional runner: **1/250 executed** as `EXECUTED_PENDING_INDEPENDENT_ORACLE`; **249 BLOCKED**.
- Independent verification: **0/250**.
- Fixture inventory: 1 materialized, 167 missing concrete, 82 templates, 0 invalid.
- Artifact ID: `17142279229`; ZIP SHA-256: `f30cdb34b7c1644fd1f409cb613c1717f846110775d8e0d90eb48782657c0932`; size: 56,107 bytes.
- Functional execution report SHA-256: `550cb09cd575aca42c4ef3d19e8ce29f52f00f662742c625b12b2b5617cfead6`.
- DEP-01 evidence SHA-256: `372cdb6ce33c2a3122839c2689e7997ebe5effa453ba49544b0f02a7fa97111d`.

## DEP-01 observed output

- SCC: `[["A","B"]]`.
- Cycle present: `true`.
- Cyclic edges: `NCVES-DEP-01-EDGE-A-TO-B`, `NCVES-DEP-01-EDGE-B-TO-A`.
- Both original edges retained: `true`.
- `oracle_result`: `null`.
- Independent verification: `NOT VERIFIED`.

The observation is a real SUT execution on the materialized synthetic fixture. It is not a PASS. The separate Auditor must reproduce the result with an independent algorithm and review the owner-authority disposition.

## Remaining scope

- 249/250 functional cases remain blocked by missing source-grounded fixtures and/or SUT adapters.
- 250/250 independent verifications remain pending.
- The readiness categories remain unchanged: A0 / B0 / C24 / D53 / E34 / F139.
- Frozen register Rev0.3.2, canonical NCGS, protected branches and PR merge state were not changed.
