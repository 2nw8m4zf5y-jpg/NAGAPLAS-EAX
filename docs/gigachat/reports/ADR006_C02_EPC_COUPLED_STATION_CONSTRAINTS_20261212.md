# ADR-006 C-02 — coupled EPC station constraints

**Date:** 2026-12-12  
**Mode:** DESIGN ONLY / mathematical derivation  
**Status:** PROPOSED ANALYSIS; not owner-approved normative text  
**Scope:** EPC clause 1 and its sufficient pairwise station condition  
**Inputs:** ADR-006 working document §§19.2–20.5; ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md

## 1. Purpose

The pairwise EPC oracle establishes, for each ordered pair of distinct eligible rays (i,j), a sufficient condition

    τ_i > f_ij(τ_j),   f_ij(τ_j) := t_ij^max(τ_j).

It does not select all stations simultaneously. This note records mathematical properties of the coupling and the consequences for a future finite solver. It does not choose a trim policy, a numeric clearance margin, endpoint ownership, or the short-wall behavior.

## 2. Monotonicity of the pairwise threshold

For fixed directions and thicknesses, let F_ij(τ) be the feasible collision set in the (v,r) frame of ray j:

    0 ≤ v ≤ τ,  -h_j^R ≤ r ≤ h_j^L,
    -h_i^R ≤ vσ+rc ≤ h_i^L.

For 0<τ_1≤τ_2, the rectangle for τ_1 is contained in the rectangle for τ_2, while the strip constraints are unchanged. Hence

    F_ij(τ_1) ⊆ F_ij(τ_2).

The objective t=vc-rσ is unchanged. Taking maxima over nested nonempty compact sets gives

    f_ij(τ_1) ≤ f_ij(τ_2).

Therefore f_ij is nondecreasing on the positive station domain. Increasing the other ray's clipped length can never reduce the sufficient isolation station required on ray i.

This is a proof from set inclusion; it does not depend on floating-point computation or a clipping implementation.

## 3. Piecewise-linear structure

For fixed i,j, the feasible region is a two-dimensional linear program whose only parameter is the right-hand side v≤τ_j. Its dual feasible region is independent of τ_j; the parameter enters the dual objective affinely. The value function is therefore the pointwise infimum of affine functions over the dual feasible set. Since the primal is feasible and bounded for every τ_j>0, the value is finite and concave in τ_j. In this finite-dimensional linear program, the value function is piecewise linear on its parameter domain.

Equivalently, a finite active-basis description partitions the positive τ_j axis into intervals on which f_ij is affine. Breakpoints occur when the optimal active basis changes. The six-half-plane clipping bound limits the geometric vertex count at each fixed station, but does not by itself specify a robust basis-transition implementation.

Consequences:
- a single evaluation of f_ij is a finite exact linear-optimization problem;
- the full station problem is coupled through all ordered pairs;
- the pairwise threshold is monotone, but a simultaneous feasible vector is not obtained by solving each pair independently;
- exact/certified comparison is still required at basis changes and strict boundaries.

## 4. The simultaneous feasibility system

For each incident ray i, define its eligible neighbor set J_i. The sufficient isolated-port system is

    τ_i > f_ij(τ_j)  for every i and every j∈J_i,

together with the edge ownership constraints

    τ_A,e ≥ 0,  τ_B,e ≥ 0,  τ_A,e+τ_B,e ≤ ℓ_e.

The pairwise conditions are directed: both i←j and j←i must be checked. They are generally nonlinear as a combined system because each f_ij is piecewise-linear and the active pieces depend on the unknown stations.

The system is not justified as one ordinary LP. A complete finite method may use active-piece enumeration, a certified disjunctive-linear formulation, or another proved global method. A fast sufficient threshold is only a pruning/acceptance shortcut; its failure cannot be treated as proof of infeasibility.

## 5. Exact duplicate-ray obstruction

For same-direction rays u_i=u_j, c=1, σ=0. Under strictly positive half-thicknesses, their transverse intervals overlap around zero, and the pairwise collision station interval is exactly [0,τ_j]. Thus

    f_ij(τ_j)=τ_j.

If both rays are required to have isolated ports, the ordered pair conditions become

    τ_i>τ_j,  τ_j>τ_i,

which is impossible.

This is a formal infeasibility result for independent-port decomposition of duplicate same-direction rays. It is not a numerical near-parallel issue and cannot be repaired by increasing precision or changing a tolerance. Such rays must be rejected, merged under an approved identity policy, or routed through a separately specified joint-domain policy. The existing source already identifies coincident-ray handling as a pre-solver/domain policy; this derivation explains why it is necessary.

For exact opposite-direction rays u_j=-u_i, c=-1, σ=0, the other footprint has v=-t, so no positive station t intersects it. Thus f_ij(τ_j)=0 for the positive-station domain. This contrast confirms that same-ray and opposing-ray cases must not be conflated.

## 6. Strict feasibility and deterministic selection

The required inequalities are strict. Consequently, a feasible set may be open at a limiting station vector and need not contain a componentwise least feasible vector. A solver cannot silently replace > with ≥, choose an arbitrary epsilon, or round a limiting solution onto the boundary.

A complete contract/algorithm must define:
1. the represented input domain and exact meaning of strict comparison;
2. whether a positive clearance margin is required, and how it is derived from the accepted numerical error model;
3. a deterministic selection objective/tie-break among feasible station vectors;
4. the finite edge-length feasibility check after all incident constraints are considered;
5. the controlled result when the feasible set is empty or cannot be certified.

If a fixed positive margin m_i is adopted, the candidate system becomes τ_i ≥ f_ij(τ_j)+m_i (or a precisely specified outward-certified equivalent). The margin is a contract parameter, not a value the solver may invent.

## 7. Required solver obligations and tests

The following are proposed, not frozen or executed against NAGAPLAS source:

- EPC-SYS-01: verify monotonicity against an exact oracle over a rational station sweep; exact proof remains the set-inclusion argument in §2.
- EPC-SYS-02: verify the pairwise value function's piecewise-affine segments and breakpoint transitions against exact rational LP/vertex enumeration.
- EPC-SYS-03: same-direction duplicate rays produce a certified infeasibility witness for the two strict inequalities.
- EPC-SYS-04: opposite-direction rays produce zero positive-station collision threshold under the stated model.
- EPC-SYS-05: asymmetric widths and near-parallel/near-antiparallel pairs preserve the ordered-pair constraints without division by a small sine.
- EPC-SYS-06: a multi-ray cycle is solved jointly; no pairwise independent choice is accepted as a global solution.
- EPC-SYS-07: endpoint trims satisfy τ_A+τ_B≤ℓ_e exactly; equality is handled as one shared station, excess is never silently clamped.
- EPC-SYS-08: strict-boundary and margin cases are classified as feasible, infeasible, or uncertified without tolerance-based acceptance.
- EPC-SYS-09: permutation of ray input order leaves the selected canonical station vector and ownership result unchanged.
- EPC-SYS-10: any infeasible/uncertified result follows the separately approved fail-fast or joint-cluster policy and preserves transaction state.

## 8. Disposition

**PROVEN**
- f_ij is nondecreasing in τ_j, by nested feasible-set inclusion.
- The same-direction duplicate-ray pair makes the two strict independent-port inequalities mutually inconsistent.
- The exact opposite-direction case has no positive-station collision with the other ray's clipped footprint.

**PROVEN under standard finite-dimensional LP assumptions**
- f_ij is a finite concave piecewise-linear value function of τ_j on the positive domain.

**UNDERSPECIFIED / OPEN**
- Complete coupled solver and deterministic station selection.
- Owner policy for duplicate/coincident directed rays.
- Positive margin and strict-boundary semantics under the accepted numerical model.
- Short-wall fail-fast versus super-junction clustering.
- Endpoint ownership, EPC clauses 2–5, exact port conformity and arrangement correctness.
- Production and Android target conformance.

No ADR source or PART file, product code, test register, or CI configuration was changed by this note. This is a proposed mathematical engineering artifact only. C-02/R-08 remains OPEN / BLOCKED; Implementation Gate remains NOT AUTHORIZED.
