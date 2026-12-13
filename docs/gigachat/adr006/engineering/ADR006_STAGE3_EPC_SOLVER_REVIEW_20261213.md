# ADR-006 Stage 3 Review — EPC Solver Boundary Cases

**Date:** 2026-12-13  
**Mode:** Engineering contract review / mathematical specification  
**Status:** VERIFIED CONTRACT DEFECT; correction recorded in Candidate Rev 2.2  
**Baseline:** PR #81 branch `engineering/adr006-candidate-contract-20261212`; Candidate Rev 2.1 and the pinned ADR-006 source mirror  
**Scope:** Stage 3, PART-009…PART-012; EPC pairwise/coupled station solver only

## 1. Finding EPC-SOLVER-01 — empty pair set makes the slack objective unbounded

### 1.1 Baseline rule

Candidate Rev 2.1 §3.5.2 selected a common positive slack `delta`, maximized it, then minimized total trim and applied a stable lexicographic tie-break. It did not define the case where the eligible ordered-pair set is empty.

The pairwise EPC oracle explicitly states that when there are no other eligible incident primitives, pairwise isolation is vacuous and no maximum is evaluated. The candidate solver clause did not carry that guard into the optimization definition.

### 1.2 Exact counterexample

Take an eligible component containing exactly one ray `i`. Then `J_i = empty`, so

```text
P = {(i,j) | j in J_i} = empty.
```

The proposed slack constraints

```text
tau_i >= f_ij(tau_j) + delta, for all (i,j) in P
```

contain zero inequalities. If no independent upper bound is imposed on `delta`, every real `delta > 0` is feasible. Therefore the objective `maximize delta` is unbounded and has no finite optimum. The same applies to a node with zero eligible rays.

This is not geometric infeasibility. The EPC condition has no pair to check. Returning INFEASIBLE would be false; attempting an ordinary finite active-piece solve is undefined.

### 1.3 Required disposition

- If the ordered-pair set is empty, bypass the EPC slack optimizer.
- Do not invent `tau=0`, a positive trim, or a wall-cap policy from the EPC condition.
- Delegate station selection and endpoint-cap ownership to the separately governed R-10/R-27 rules.
- If the ordered-pair set is nonempty, include both orientations for each eligible unordered pair.
- Use the closed relaxation `tau_i >= f_ij(tau_j)+delta`, `delta >= 0`, with finite edge ownership bounds.
- A certified optimum `delta*=0`, or a proved empty closed relaxation, means no strictly feasible vector exists for this sufficient isolated-port system: return INFEASIBLE.
- If active-piece coverage or exact comparisons cannot be certified: return NOT CERTIFIED. Do not call uncertainty or solver incompleteness infeasibility.

### 1.4 Why positive slack implies positive stations

The common node `N` lies on every port-supporting cross-section and belongs to every clipped footprint. In the exact pairwise collision set, `(t,q)=(0,0)` is therefore feasible for every positive `tau_j`, so `f_ij(tau_j) >= 0`.

For a nonempty eligible unordered-pair set, both orientations are generated. Every participating ray consequently has at least one outgoing inequality. If `delta>0`, then `tau_i >= f_ij(tau_j)+delta > 0`. Thus the positive-station domain of the pairwise oracle is respected by every strictly feasible solution. The empty-pair case must be bypassed rather than forced through this argument.

## 2. Finding EPC-SOLVER-02 — infeasible versus not certified must remain distinct

Because the ordered-pair set is finite, if every strict inequality holds then the minimum of the finitely many positive slacks `tau_i-f_ij(tau_j)` is itself positive. Conversely, any common `delta>0` satisfying the closed relaxation satisfies every strict inequality. Therefore maximizing the common slack is an exact feasibility reduction for a nonempty finite pair set, provided the piecewise-linear feasible domain and optimum are completely certified. A finite exact solver can establish that no `delta>0` solution exists. That is a proved infeasibility result for the selected sufficient isolated-port decomposition. By contrast, failure to enumerate every active piece, inability to certify a breakpoint comparison, or numerical uncertainty does not prove infeasibility.

The result taxonomy is therefore:

| Solver evidence | Required result |
|---|---|
| Certified feasible solution with `delta*>0` | FEASIBLE for the sufficient EPC construction |
| Certified optimum `delta*=0` | INFEASIBLE for the sufficient EPC construction |
| Certified empty closed relaxation | INFEASIBLE for the sufficient EPC construction |
| Incomplete active-piece coverage / unresolved comparison / unproved optimum | NOT CERTIFIED |

This classification does not prove that no alternative endpoint-owned or joint-cluster geometry exists. It applies only to the candidate's sufficient isolated-port construction.

## 3. Verification and limitations

- The counterexample in §1.2 is a direct consequence of an empty universal constraint set and an unconstrained objective variable.
- The `f_ij >= 0` premise follows from the shared-node point `N` in the exact pairwise footprint model.
- Both orientations are required because EPC is checked for each port against every other eligible clipped footprint.
- No production code, geometric arrangement, Native/Kotlin parity, or target ABI behavior was tested.
- No GigaChat execution was performed.
- No source PART or working-copy ADR text was modified.

## 4. Persisted correction

Candidate Rev 2.2 adds the empty-pair bypass and the explicit result classification in §3.5.2. The finite acceptance register adds EPC-011 and EPC-012. The master roadmap records this change as EC-ADR006-20261213-01.

**Implementation Gate:** NOT AUTHORIZED.  
**Owner acceptance:** NOT PERFORMED.  
**Independent Auditor acceptance:** NOT PERFORMED.


### EPC-SOLVER-06 — nonparticipant endpoint station input

Candidate Rev 2.3 distinguished I_P from I_E but left the values of I_E\\I_P free/unspecified in the coupled LP. Source PART-001.md:90-90 leaves R-27 logical-half-edge to physical-trim mapping UNDERSPECIFIED; PART-002.md:27-41 says the R-10 bevel endpoint alternative is not approved. Exact rational counterexample: antiparallel pair f_12=f_21=0, unit edge ownership a+u<=1 and b<=1. Free u gives delta*=1; fixed external u=3/4 gives delta*=1/4. Candidate Rev 2.4 now requires accepted fixed values or owner-approved admissible-set semantics for all I_E\\I_P, else NOT CERTIFIED. The value 3/4 is a test input, not a normative requirement. See ADR006_STAGE3_NONPARTICIPANT_STATION_SCOPE_20261213.md. A missing-input test now verifies NOT CERTIFIED / EPC_NONPARTICIPANT_STATION_INPUT_MISSING. Full coupled solver remains OPEN.


### EPC-SOLVER-07 — exact rational coupled reference solver

A small-instance exact rational reference solver now enumerates every Cartesian-product assignment of closed pairwise affine pieces and every vertex of each bounded assignment LP. Decision variables are I_P stations plus delta; fixed I_N values are substituted into edge ownership. The solver requires both directed pair orientations, validates piece-domain coverage/continuity/nonnegative monotone values, and returns NOT CERTIFIED on missing inputs or search caps. It distinguishes base edge-ownership INFEASIBLE from STRICT_SUFFICIENT_SYSTEM_INFEASIBLE. Thirteen exact tests pass, including a shared three-ray/six-directed-pair fixture (delta*=1/2) and a multi-piece six-assignment fixture (4 feasible assignments, 12 vertices, delta*=592267/745200). See ADR006_STAGE3_COUPLED_REFERENCE_SOLVER_20261213.md. This remains a rational research oracle, not production and not a portable primal/dual certificate generator.


### EPC-SOLVER-08 — reserved station-ID sentinel aliases the internal slack variable

The Rev 2.6 candidate §3.5.8.5 requires opaque station IDs and a separately represented slack coordinate. Inspection of the committed solver at the pre-fix baseline found a contract violation: `.github/scripts/adr006_epc_coupled_reference_solver.py` used the literal string `"__delta__"` as a sentinel inside the generic `add(coefficients, bound)` helper. A valid pair-participant station with that exact ID was therefore routed to the slack coordinate instead of its own station index.

The regression fixture uses station IDs `"__delta__"` and `"b"`, unit physical edges, fixed external stations `u=3/4`, `v=0`, and the exact antiparallel pairwise pieces. The expected optimum is `delta*=1/4` with pair station `tau["__delta__"]=1/4`. Against the pre-fix sentinel implementation the test fails: result `STRICT_SUFFICIENT_SYSTEM_INFEASIBLE` instead of `FEASIBLE`. Against the corrected implementation it passes.

Correction: the helper now accepts a dedicated `delta_coefficient` argument and always maps station keys through `station_index`; the slack coordinate is written only through `delta_index`. No station string is reserved. The solver test count is now 14; the complete Stage 3 reference suite is 23 tests. Local test evidence is tied to the mounted source snapshot SHA-256 `8c05ffed84109b862900a3d5425fbee41c41d07455035b89aa5368b5b30ccc4c` and test SHA-256 `4a8294675e24755010965904d8f9ecbccb73cde0d6f64b91868e515a0ff3bf77`; the branch source/test hashes are recorded separately in the Rev 2.6.1 snapshot. GitHub Actions for the correction remain pending.

This closes the identified research-reference implementation defect only. It does not prove production solver conformance, exact algebraic direction support, portable primal/dual certificates, or R-10/R-27 station-generation semantics.


### EPC-SOLVER-09 — GigaChat audit attempt 1 / evidence gate

Issue #91 / run `49076249067` successfully reached GigaChat, but the strict contract-review quality gate rejected the report because source-coverage repair for PART-002.md returned no recognized file block. The runner failed closed and uploaded diagnostics artifact `16660257410`. No findings from this run are accepted as independent evidence. A narrower retry will transmit PART-001.md as the only original PART file; any PART-002-only claim remains UNKNOWN unless separately evidenced.


### EPC-SOLVER-10 — GigaChat implementation review #94 not accepted

GigaChat Issue #94 / run `49076676541` returned a successful workflow, but the report is NOT ACCEPTED as independent verification. It claimed that all Gaussian elimination arithmetic used exact rational values while quoting the pre-fix lines where the augmented matrix copied integer coefficients unchanged and divided with Python `/`. The report did not recognize that `int / int` produces binary float. It also did not provide a complete test-file audit and made generic VERIFIED claims without test-to-claim traceability. The review was performed on commit `65d1af738244f0675a094b199f937eb78f56d682`, before EPC-SOLVER-11 correction. Its no-defect conclusion is contradicted by the exact counterexample below and is not accepted.

### EPC-SOLVER-11 — integer division leaks binary float into exact rational LP

The pre-fix `_solve_square` initialized its augmented matrix by copying row coefficients and RHS values without rational normalization, then divided each row entry by the pivot. Some constraint rows are built from integer literals (the station-domain lower/upper rows). When an active basis contains integer-only coefficients, Python performs integer true division as binary float. These float coordinates can then enter feasibility checks and vertex comparison, violating the exact-rational solver contract.

Exact counterexample: two participants a,b; unit physical edges; fixed external stations u=0 and v=3/4; pairwise functions f_ab(x)=x/2 and f_ba(x)=3x/4. The exact optimum is a=3/14, b=1/4, delta=5/56. The pre-fix solver returned STRICT_SUFFICIENT_SYSTEM_INFEASIBLE with delta=0 and omitted the exact optimum. The regression test fails against the old implementation and passes after normalizing every matrix/RHS entry through _fraction before Gaussian elimination.

Independent test evidence: 100 deterministic two-station rational LP fixtures are compared against a separate Cramer's-rule vertex enumerator (no use of the solver's _solve_square or _enumerate_vertices); all 100 match the exact optimum and lexicographic station vector. Coupled solver suite: 16 test methods PASS. Full Stage 3 reference suite: 25 tests PASS. GitHub Actions run `49077134099` on commit `8ba32e2b6324240a791984710aa834d37492ed1b` reports 236 EAX regression tests PASS. This is research-reference verification only.


### EPC-SOLVER-12 — GigaChat Issue #95 partial review

GigaChat Issue #95 / run `49077562451` confirmed that the Rev 2.6.2 `_solve_square` implementation normalizes matrix and RHS entries through `_fraction` before division (snapshot lines 39-63). This limited source observation is consistent with the committed correction.

The same report marked the exact fixture VERIFIED by referring to documentation, but marked the Cramer's-rule oracle and 100-fixture test UNKNOWN/INFERRED despite the separate test snapshot being listed among the five transmitted files. It stated that the test implementation was missing when the test snapshot actually contains the helper and test methods. Therefore the report is PARTIAL and NOT ACCEPTED as an independent test audit. The exact test source is preserved in the Rev 2.6.3 test snapshot; independent verification remains the local test and CI evidence, not GigaChat's assertion.

### EPC-SOLVER-13 — independent four-variable Cramer's-rule oracle

Added a deterministic five-fixture three-station test for the six-directed-pair coupled LP. The independent oracle enumerates 4D vertices using a 4x4 determinant/Cramer's rule, checks all 13 inequalities, and applies the same lexicographic objective. It does not call the solver's `_solve_square` or `_enumerate_vertices`. All five fixtures match the exact coupled solver result. This extends independent differential coverage beyond the two-station case; it remains a finite research test, not a proof of all possible instances.


### EPC-SOLVER-14 — exact current-head CI verification

GitHub Actions run `49077884157` on commit `30d5013f53ca2238e1697aedc744d9460a23cdfa` completed SUCCESS. The validation job reports 237 tests PASS, including the two-station 100-fixture oracle and the three-station five-fixture oracle. This is configured CI evidence only; it does not replace independent mathematical audit or owner acceptance.
