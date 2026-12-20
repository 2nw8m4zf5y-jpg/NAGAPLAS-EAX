# ADR-006 C-02 — finite coupled station solver: disjunctive-LP formulation

**Date:** 2026-12-12  
**Mode:** DESIGN ONLY / mathematical derivation  
**Disposition:** PROPOSED research artifact; non-normative; not owner-approved  
**Scope:** finite feasibility method for the conservative strict pairwise EPC station system  
**Source baseline:** `data/adr006-source`, ADR-006 Rev 2.1 working source and unchanged PART-001…PART-019

## 1. Executive result

The pairwise oracle defines directed sufficient constraints

```
τ_i > f_ij(τ_j),     f_ij(τ_j) = t_ij^max(τ_j),
```

and each `f_ij` is a finite concave piecewise-linear value function under the stated finite-dimensional LP model. The constraints for all ordered pairs therefore form a **finite disjunctive-linear feasibility problem**, not generally one ordinary LP.

This note derives a complete finite decision procedure for that *strict sufficient system*:

1. enumerate or otherwise finitely represent every affine segment of every `f_ij` over the bounded station domain;
2. choose one active segment for each ordered pair;
3. solve the resulting linear program with a common positive station-slack variable `δ`;
4. declare the strict sufficient system feasible iff at least one segment assignment has an exact optimum `δ*>0`.

The method is complete for the strict sufficient inequalities. It is **not** a complete solver for EPC as worded when endpoint-only contact is permitted: the strict inequalities are stronger than the relative-interior EPC predicate. Consequently, failure of this solver must be reported as `STRICT_SUFFICIENT_SYSTEM_INFEASIBLE`, not `EPC_INFEASIBLE`.

No owner policy, tolerance, endpoint ownership rule, short-wall behavior, or production algorithm is selected here.

## 2. Premises and notation

For each directed eligible pair `(i,j)`, let `f_ij(τ_j)` be the maximum longitudinal station of ray `i` whose full cross-section can intersect the closed clipped footprint of ray `j`. The pairwise oracle establishes that:

- the feasible set is a bounded intersection of four rectangle half-planes and two strip half-planes;
- `f_ij` is obtained by maximizing a linear objective over that set;
- `f_ij` is nondecreasing and finite on the positive station domain;
- the strict condition `τ_i > f_ij(τ_j)` is sufficient for closed-port disjointness, but is not necessary for endpoint-owned EPC.

For each graph edge `e=(A,B)` of length `ℓ_e>0`, the source's ownership partition requires:

```
τ_A,e ≥ 0,  τ_B,e ≥ 0,  τ_A,e + τ_B,e ≤ ℓ_e.
```

Thus each endpoint station is bounded above by its edge length. Let I_E be all endpoint station variables needed by edge-ownership constraints. Let I_P be the subset of station variables that participate in at least one directed eligible pair in P. Both orientations are included for every eligible unordered pair. If P is empty, the EPC optimizer is bypassed; no common slack is maximized and no trim station is inferred from EPC. If P is nonempty, every variable in I_P has an outgoing pair constraint. The exact stable identifiers used for canonical ordering must be unique and source-defined. Variables in I_E minus I_P remain governed by edge ownership and R-10/R-27, not by EPC positivity.

**Source references:** `PART-009.md:44-61` (edge ownership partition); `PART-010.md:64-95` (EPC and short-wall regimes); `PART-011.md:1-73` (candidate tests and sufficient fast path). The mathematical pairwise derivation and coupled-constraint properties are recorded in the companion EPC oracle notes.

## 3. Lemma 1 — finite piecewise-linear representation

Fix one ordered pair `(i,j)`. In the `(v,r)` coordinates of ray `j`, the feasible region is:

```
0 ≤ v ≤ τ_j
-h_j^R ≤ r ≤ h_j^L
-h_i^R ≤ vσ + rc ≤ h_i^L
```

and the objective is `vc-rσ`. The coefficient matrix is fixed; the scalar parameter `τ_j` occurs only as the right-hand side of `v≤τ_j`. This is a one-parameter linear program.

By LP duality, its finite value function is the pointwise infimum of affine functions of `τ_j` over a parameter-independent dual feasible set. A finite-dimensional LP has finitely many relevant basis regimes. Therefore, on any bounded station interval `0<τ_j≤L_j`, the value function has a finite piecewise-affine representation, with breakpoints where the optimal basis changes.

Under rational input coefficients `c,σ,h_i^L,h_i^R,h_j^L,h_j^R,L_j`, the breakpoints and affine coefficients can be represented exactly as rationals. For algebraic or binary64-derived directions, rationality must not be assumed; the corresponding comparisons require exact algebraic arithmetic or certified enclosures.

**Status:** PROVEN under the stated parametric-LP assumptions. This is a structural theorem, not evidence that the current Runner or a production solver computes the breakpoints correctly.

## 4. Lemma 2 — strict pair inequalities are equivalent to positive common slack

For a nonempty directed pair set P, define only the EPC pair slacks:

s_ij(τ) = τ_i - f_ij(τ_j), for each (i,j) in P.

The strict sufficient EPC system requires every s_ij to be positive, together with the edge-ownership constraints. Because P is finite and nonempty, any vector satisfying all strict pair inequalities has:

δ = min_(i,j) in P s_ij(τ) > 0.

Conversely, any δ>0 satisfying s_ij≥δ for every directed pair proves every required strict pair inequality. Moreover, f_ij(τ_j)≥0 because (v,r)=(0,0) is feasible. Since both orientations are included, every variable in I_P has an outgoing pair constraint and is positive whenever δ>0. A separate positivity slack for every variable in I_E is unnecessary and can incorrectly constrain an isolated/unpaired endpoint.

**Theorem:** for nonempty P, the strict sufficient pairwise station system is feasible iff the maximum achievable common pair slack δ* is strictly positive.

If P is empty, this theorem is not invoked: the EPC condition is vacuous and the optimizer is bypassed. Station/cap behavior remains with R-10/R-27.

This transformation removes strict pair inequalities from the numerical feasibility subproblem. It does not introduce an arbitrary epsilon: δ is an optimization variable whose positivity is the exact decision criterion. Its units are length in the station parameter. It is not a Euclidean clearance guarantee and must not be named delta_clear.

## 5. Finite disjunctive-LP construction

For each directed pair `p=(i,j)`, enumerate its affine pieces:

```
f_ij(x) = a_p,k x + b_p,k
for x in [α_p,k, β_p,k],
```

with the intervals covering the complete bounded domain. Adjacent pieces must agree at shared breakpoints. A stable segment identifier is required for reproducibility.

For one complete assignment `K=(k_p)_{p∈P}`, solve the following LP:

**Variables:** all endpoint station variables in I_E and common slack δ. Pairwise constraints use only variables in I_P.

**Constraints:**

```
α_p,k_p ≤ τ_j ≤ β_p,k_p                       for every p=(i,j)
τ_i - a_p,k_p τ_j - b_p,k_p ≥ δ               for every p=(i,j)
τ_A,e ≥ 0, τ_B,e ≥ 0                      for every graph edge e
τ_A,e + τ_B,e ≤ ℓ_e                         for every graph edge e
δ ≥ 0
```

The explicit nonnegative edge-endpoint variables and finite edge lengths imply finite upper bounds. For nonempty P, the common slack is also bounded because every participating station has an outgoing pair inequality and is bounded by its edge length. Every assignment therefore defines a bounded closed polytope (or an empty one), so its LP optimum is attained.

There are finitely many assignments, at most:

```
∏_(p∈P) number_of_affine_pieces(f_p).
```

The global optimum is the maximum `δ*` across all nonempty assignments. The exact decision is:

- `δ*>0`: the strict sufficient system has a feasible station vector;
- `δ*=0`: no vector satisfies all strict sufficient inequalities;
- no feasible assignment: the closed relaxation itself is infeasible, so the strict sufficient system is infeasible.

For exact rational data, each subproblem can be solved with exact rational LP arithmetic. A floating-point LP result without a verified primal/dual certificate is not a proof. For non-rational coefficients, use certified interval/algebraic comparisons; if a sign cannot be certified, return `NOT CERTIFIED`, not infeasible.

## 6. Completeness proof and scope boundary

Assume P is nonempty. Take any endpoint station vector satisfying every strict pair inequality and the edge-ownership constraints. For every directed pair, the value τ_j belongs to at least one affine-piece interval. Select one such interval for each pair. The vector satisfies the corresponding segment LP constraints with δ equal to the minimum of its finitely many positive pairwise slacks. Thus at least one enumerated LP has an optimum greater than zero. No slack term is taken over unpaired endpoint stations. If P is empty, bypass the optimizer as stated in §2 and §4.

Conversely, if an enumerated LP has `δ>0`, its selected affine formulas equal the respective `f_ij` values throughout their selected intervals. Its constraints therefore imply `τ_i>f_ij(τ_j)` for every directed pair, and all edge ownership inequalities hold.

This proves completeness for the **strict sufficient system**, provided the piecewise-affine representation is complete and its coefficients/breakpoints are evaluated exactly or certified.

It does not prove completeness for EPC itself. EPC permits endpoint-only contact when a deterministic ownership rule resolves it. The companion EPC clauses 2–5 note gives an exact rational example where EPC can pass at `τ_i=f_ij(τ_j)`, while the strict closed-port sufficient condition fails. A zero optimum therefore cannot be promoted to a claim that no EPC-compliant endpoint-owned solution exists.

## 7. Deterministic solution selection is a separate policy

Feasibility does not uniquely select stations. A possible deterministic engineering policy is:

1. maximize the common station slack `δ`;
2. among all global maximizers, lexicographically minimize the station vector ordered by stable canonical ray/edge IDs;
3. apply a final stable segment-assignment tie-break.

The feasible set at fixed maximum `δ` is a finite union of compact polytopes, so this lexicographic selection exists when the maximum is attained. However, maximizing station slack is not automatically the product's desired trim objective. Alternatives include minimizing total trim, minimizing deviation from a separately approved preferred station vector, or a priority-weighted objective.

**OWNER DECISION REQUIRED:** the normative objective and tie-break must be approved before this selection policy can become part of ADR-006. The feasibility theorem above does not depend on which deterministic objective is chosen.

## 8. Complexity and implementation risks

- The direct segment-assignment count is exponential in the number of directed pairs and their piece counts. Finiteness is not a performance guarantee.
- Branch-and-bound may prune partial assignments using exact LP relaxations, but it may report infeasible only after the remaining finite search is exhausted or a complete proof certificate is produced.
- Pairwise monotonicity does not remove coupling: each `τ_j` controls several functions, and both directions of every eligible pair may impose constraints.
- A failed sufficient fast path is not a proof of joint infeasibility.
- Same-direction duplicate rays yield `f_ij(τ_j)=τ_j`; the two directed strict inequalities contradict one another. This is a useful exact infeasibility witness for the strict independent-port model.
- Near-parallel directions must not be handled by unguarded division by a small sine. The pairwise LP representation avoids requiring such a division in its mathematical statement.
- The active-piece list itself needs an exact/certified generator. An approximate list that omits a breakpoint invalidates the completeness proof.
- If endpoint-only contact is permitted, a separate exact EPC predicate and ownership solver remains necessary; this disjunctive LP is only a conservative sufficient path.

## 9. Finite verification obligations (proposed; NOT EXECUTED)

| Test ID | Input / operation | Required oracle result |
|---|---|---|
| EPC-FS-01 | Enumerate all active affine pieces for a rational pair | Piece intervals cover the bounded domain with no gaps; adjacent values agree at breakpoints |
| EPC-FS-02 | Rational station sweep across every piece and breakpoint | Piece formula equals independent exact vertex-enumeration value of `f_ij` |
| EPC-FS-03 | Compare common-slack LP with direct strict-inequality evaluation on finite rational fixtures | `δ*>0` iff the strict system has a feasible vector on those fixtures |
| EPC-FS-04 | Two same-direction duplicate rays | Exact witness `f_ij=τ_j`; strict two-way system infeasible |
| EPC-FS-05 | Exact opposite-direction pair | Pairwise threshold zero under the stated model |
| EPC-FS-06 | Multi-ray directed cycle with shared edge constraints | Joint solver result agrees with exhaustive exact segment-assignment enumeration |
| EPC-FS-07 | Fast sufficient bound fails but one exact joint solution exists | Must not report infeasible before the complete fallback |
| EPC-FS-08 | Endpoint-only EPC counterexample | Strict sufficient solver may reject; report must not say `EPC_INFEASIBLE` |
| EPC-FS-09 | Permute input ray order while retaining stable IDs | Same selected canonical vector and segment assignment |
| EPC-FS-10 | Irrational/algebraic or uncertified coefficient comparison | Return exact/certified result or `NOT CERTIFIED`; never coerce uncertainty to infeasibility |
| EPC-FS-11 | `τ_A+τ_B=ℓ_e` and `>ℓ_e` | Equality preserves one shared station; excess follows only the approved short-wall policy |
| EPC-FS-12 | LP optimum lies exactly at `δ=0` | Strict sufficient system is not accepted; no epsilon substitution |

All tests are proposed. None was run against NAGAPLAS production code. No executable solver, benchmark, or platform-conformance claim is made.

## 10. Disposition and next proof boundary

**PROVEN**
- The strict station system can be represented as a finite union of linear programs when every pairwise value function's complete piecewise-affine representation is available.
- A positive common station slack is equivalent to satisfying all finitely many strict sufficient inequalities.
- Exhaustive exact/certified segment-assignment feasibility is complete for that strict sufficient system.

**OPEN / UNDERSPECIFIED**
- Efficient complete active-piece generation and search for realistic junction valence.
- Exact/certified coefficients when unit directions arise from normalized binary64 endpoint differences.
- Normative deterministic station-selection objective.
- Endpoint-only contact ownership and the complete EPC predicate.
- Short-wall fail-fast versus super-junction clustering.
- Port representation, arrangement primitive inventory, exact conformity and global boundary correctness.
- Operation-level numerical/SAT error proof and target compiler/runtime conformance.

**Non-claims:** this note does not close C-02/R-08, does not complete any of the five GigaChat source batches, does not amend the ADR source or PART files, does not establish production behavior, and does not authorize implementation. ADR-006 remains `INCOMPLETE / NOT ACCEPTED`; C-02/R-08 remains `OPEN / BLOCKED`; Implementation Gate remains `NOT AUTHORIZED`.


## 8. 2026-12-13 correction — pair-participant versus edge-endpoint station sets

The earlier draft used a universal row tau_i>=delta for every station in its index set without specifying whether that set excluded isolated/unpaired endpoint stations. This is ambiguous and can overconstrain EPC when the variable set includes an endpoint with no outgoing pair.

The corrected formulation defines I_P (pair participants) separately from I_E (all endpoint stations needed for edge ownership), removes the universal station-slack row, and relies on f_ij>=0 plus both pair orientations to imply positive stations for I_P. Variables in I_E minus I_P receive only their edge-ownership constraints and R-10/R-27 station/cap rules. An empty P bypasses the optimizer.

This correction aligns the standalone note with Candidate Rev 2.2/2.3. It does not close the active-piece generator or multi-pair solver; see Candidate Rev 2.3 and ADR006_STAGE3_ACTIVE_PIECE_ENUMERATION_20261213.md for the constructive pairwise breakpoint algorithm and its separate evidence.

**Status:** variable-scope ambiguity corrected in this research note; owner acceptance and complete solver verification remain open.
