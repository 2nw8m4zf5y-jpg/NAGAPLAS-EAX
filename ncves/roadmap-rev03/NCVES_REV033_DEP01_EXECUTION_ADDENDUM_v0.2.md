# NCVES Rev0.3.3 — DEP-01 Functional Observation Addendum v0.2

**Classification:** NON-NORMATIVE ENGINEERING EXECUTION EVIDENCE  
**Mission:** NCVES-REV033-ENGINEERING-REMEDIATION-001  
**Implementation commit tested:** `a94d918d19ce97ffde166c8d00a5a1db000ca747`  
**CI:** [Run #25](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50116468525)  
**Status:** SUT OBSERVATION EXECUTED / INDEPENDENT ORACLE PENDING

## Implemented

- Added deterministic SCC analysis in `ncves/engine/dependency_graph.py`.
- Routed registry cycle detection through the shared SCC-based implementation in `ncves/engine/registry.py`.
- Added the DEP-01 adapter in `ncves/roadmap-rev03/adapters/dep01.py`.
- Updated the functional runner to persist raw SUT observations without issuing a verdict when the independent Auditor oracle is absent.
- Added an adapter manifest with DEP-01 only; no oracle binding is registered.
- Added regression coverage for DEP-01, acyclic graphs, self-loops, disjoint SCCs with bridge edges, and overlapping cycles.
- Added the existing NCVES registry integration suite to the Rev03 CI workflow, including pinned dependencies and path filters for engine/test changes.

## CI #25 evidence

- Run ID: `50116468525`; exact head SHA: `a94d918d19ce97ffde166c8d00a5a1db000ca747`; conclusion: SUCCESS.
- Functional-runner regression tests: **28/28 PASS**.
- Registry integration tests: **31/31 PASS**.
- Structural/source-identity preflight: **250/250 PASS**.
- Functional runner: **1/250 executed** as `EXECUTED_PENDING_INDEPENDENT_ORACLE`; **249 BLOCKED**.
- Independent verification: **0/250**.
- Fixture inventory: 1 materialized, 167 missing concrete, 82 templates, 0 invalid.
- Artifact ID: `17146300466`; ZIP SHA-256: `9dd315fd8a3e4787781331b7f0d8f6d9ae333a78980663765703efd22203fdf2`; size: 56,106 bytes.
- Functional execution report SHA-256: `e70e5919becf7984e048357a471dcfd590a152230ceb755e33b902ab394906be`.
- DEP-01 evidence SHA-256: `9765412d60467ddc6b394cc2de78aa32b1d855a056ae6bea09efe00e76d5cf86`.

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
