# ADR-006 Stage 3 — Certified lexicographic selection over finite active-piece assignments

**Date:** 2026-12-13  
**Status:** FORMAL RESEARCH SPECIFICATION / IMPLEMENTED AND CI-VERIFIED ON EXACT HEAD / INDEPENDENT AUDIT NOT CONDUCTED  
**Roadmap:** Stage 3 of 5 — local ownership, interface ports and coupled feasibility  
**Depends on:** EC-ADR006-20261213-27; `ADR006_STAGE3_ALGEBRAIC_LP_CERTIFICATES_20261213.md`  
**Scope:** complete machine-checkable certification of the existing scalar-station finite-assignment research model  
**Explicit boundary:** this specification does not generalize the scalar-station model to Rev 2.7 oblique physical ports, select R-10 cutoff generation, decide R-27 ownership policy, authorize production implementation, or close Stage 3.

## 1. Gap being closed

The current algebraic certificate bundle proves the primary maximum common slack `delta` over every finite active-piece assignment. The reference solver also selects a deterministic secondary tuple:

1. maximize `delta`;
2. minimize total participant trim `S = sum(tau_i)`;
3. lexicographically minimize the participant station vector in sorted stable-ID order;
4. use the lowest deterministic assignment index only when all geometric objective values are identical.

The present verifier deliberately certifies only item 1. Items 2–4 are selected by exhaustive vertex comparison but are not independently certified by proof objects. Therefore the selected station vector is currently a deterministic diagnostic candidate, not a fully certified lexicographic optimum.

This document specifies a finite exact certificate extension. It does not claim that the extension has been implemented or executed.

## 2. Mathematical model and notation

Let (K) be the declared ordered multiquadratic field. For each complete active-piece assignment (omega), let

[
P_omega={xin K^n:A_omega xle b_omega}
]

be its closed bounded assignment polytope. The variable vector is

[
x=(	au_1,ldots,	au_m,delta),
]

where participant station IDs are sorted once in canonical stable-ID order. The finite assignment family is (Omega), and the existing primary certificate proves each (P_omega) empty or provides its exact primary optimum

[
delta_omega=max_{xin P_omega}delta.
]

The global primary optimum is

[
Delta=max_{omegainOmega,,P_omega
earnothing}delta_omega.
]

Define the primary-optimal assignment set

[
Omega_0={omegainOmega:P_omega
earnothing, delta_omega=Delta}.
]

Assignments outside (Omega_0) cannot win any later lexicographic objective and need no secondary certificates.

## 3. Sequential lexicographic certificate construction

For each (omegainOmega_0), optimize the remaining objectives in sequence, while fixing every earlier optimum exactly.

### 3.1 Stage 0 — primary slack

The existing proof object remains:

[
x_omega^{(0)}in P_omega,quad
y_omega^{(0)}ge0,quad
A_omega^T y_omega^{(0)}=e_delta,quad
b_omega^T y_omega^{(0)}=Delta.
]

The verifier checks primal feasibility and the exact dual identities. Weak duality proves no feasible point in that assignment has slack greater than (Delta).

### 3.2 Stage 1 — minimum total trim

Add the exact equality (delta=Delta), represented in (A_omega^{(1)}xle b_omega^{(1)}) by the two rows

[
e_delta^T xleDelta,qquad -e_delta^T xle-Delta.
]

Let (c_S=(1,ldots,1,0)^T). The assignment-level secondary problem is

[
S_omega=min c_S^T x
quad	ext{subject to }xin P_omega, delta=Delta.
]

A certificate consists of a primal witness (x_omega^{(1)}) satisfying the augmented rows and a nonnegative dual vector (y_omega^{(1)}) satisfying

[
y_omega^{(1)}ge0,qquad
(A_omega^{(1)})^T y_omega^{(1)}=-c_S,qquad
(b_omega^{(1)})^T y_omega^{(1)}=-S_omega.
]

For every feasible (x) in the augmented polytope,

[
-c_S^T x
=(y_omega^{(1)})^T A_omega^{(1)}x
le (y_omega^{(1)})^T b_omega^{(1)}
=-S_omega.
]

Therefore (c_S^T xge S_omega). The primal witness attains equality, proving the minimum.

The global secondary optimum is

[
S^*=min_{omegainOmega_0}S_omega,
qquad
Omega_1={omegainOmega_0:S_omega=S^*}.
]

### 3.3 Stages 2 through m+1 — stable-ID station vector

For each assignment still in the active tie set, minimize stations in sorted stable-ID order. At coordinate (k), add exact equalities fixing

[
delta=Delta,quad S=S^*,quad
	au_1=	au_1^*,ldots,	au_{k-1}=	au_{k-1}^*.
]

Each equality (g^Tx=v) is represented by the two inequalities (g^Txle v) and (-g^Txle-v). Then solve

[
T_{omega,k}=min 	au_k
]

over the resulting nonempty compact polytope.

The proof object contains a primal witness and a dual vector (y_{omega,k}ge0) satisfying

[
A_{omega,k}^T y_{omega,k}=-e_k,qquad
b_{omega,k}^T y_{omega,k}=-T_{omega,k}.
]

The same weak-duality argument proves that no feasible point preserving the already-fixed prefix can have a smaller (k)-th station.

At each coordinate, take the minimum over assignments that remain tied on every preceding global objective. Retain only assignments attaining that minimum. After all (m) coordinates, every remaining assignment has the same complete station vector. The lowest canonical assignment index may be selected as a deterministic representation tie-break; this final index choice does not change geometry or station values.

## 4. Global correctness theorem

**Theorem.** Assume:

1. (Omega) is finite and completely enumerated;
2. every (P_omega) is a correctly reconstructed closed bounded polytope over the declared ordered field (K), or has a valid Farkas infeasibility proof;
3. every nonempty assignment has a valid primary primal/dual certificate;
4. every assignment retained at a secondary stage has a valid primal/dual certificate for that stage's exact augmented constraints;
5. all equality rows use exact values from previously certified global optima;
6. assignment ordering and station-ID ordering are canonical and deterministic.

Then the sequential procedure in §3 returns the global lexicographic optimum of

[
maxleft(delta, -sum_i	au_i, -	au_1,ldots,-	au_might)
]

over the finite union (igcup_{omegainOmega}P_omega). If multiple assignments attain the same complete geometric tuple, choosing the lowest canonical assignment index is deterministic and does not alter the selected geometry.

**Proof.**

The primary certificate proves (Delta=max_omegadelta_omega). Any assignment with (delta_omega<Delta) is strictly worse in the first lexicographic coordinate and cannot be globally optimal, so restricting to (Omega_0) is exact.

For every (omegainOmega_0), the equality-constrained secondary polytope is nonempty because a primary-optimal primal witness exists. It is bounded because it is a closed subset of the bounded (P_omega). Its primal/dual certificate proves (S_omega) is the exact minimum total trim in that assignment. Taking the finite minimum (S^*) and retaining only (Omega_1) therefore gives exactly the assignments that can attain the first two global objective coordinates.

Inductively, suppose the active assignment set contains exactly those assignments attaining the already established global objective prefix. For each such assignment, the next equality-constrained polytope is nonempty (the preceding stage's primal witness satisfies the fixed prefix) and bounded. Its primal/dual certificate proves the exact minimum of the next station coordinate within that assignment and prefix. Taking the finite minimum across the active assignments and retaining only assignments attaining it gives exactly those that attain the extended global prefix. Induction over all (m) coordinates proves that the final set consists precisely of assignments attaining the global lexicographic tuple. The canonical assignment-index tie-break selects one representation from this set without changing the tuple. QED.

## 5. Why the proof objects are sufficient

The secondary problems are minimization LPs. Their dual sign convention is intentionally the maximization certificate for (-g^Tx):

[
yge0,quad A^Ty=-g,quad b^Ty=-v.
]

For any feasible (x), these identities imply (g^Txge v). A primal witness with (g^Tx=v) proves attainability. The verifier need not trust a solver's objective comparison, vertex ordering, or search trace.

The equality constraints are ordinary pairs of linear inequalities over (K), so no new arithmetic domain is introduced. Existing exact field addition, multiplication, inversion, equality and sign operations are sufficient.

The secondary feasible set is nonempty by construction from the preceding certified primal witness. If a secondary solver reports infeasibility, omits a witness, exhausts a cap, or cannot find a dual proof, the correct result is NOT CERTIFIED. It must not be reclassified as geometric infeasibility.

For a fixed objective in (n) variables, a nonnegative dual witness can be reduced to support size at most (n) by conic Carathéodory applied to the active constraint normals. The support search remains finite. The configured aggregate certificate budget must include every secondary stage and every retained assignment; exhaustion fails closed.

## 6. Independent verifier obligations

A separate verifier must reconstruct, rather than accept from the generator:

- the canonical station and assignment order;
- every original assignment LP;
- the exact primary optimum (Delta);
- the primary tie set (Omega_0);
- each stage's equality rows from previously verified values;
- each stage's primal feasibility;
- each stage's dual multiplier signs and exact identities;
- each global minimum and tie-set reduction;
- the final complete station vector and deterministic assignment-index selection.

It must reject:
- omitted or duplicated assignments;
- omitted objective stages for an assignment that remains tied;
- an assignment incorrectly removed from a tie set;
- altered objective values or equality right-hand sides;
- negative, zero, duplicate, or out-of-range multipliers;
- a dual vector that proves only the primary objective;
- a final candidate inconsistent with the certified station vector;
- any floating-point coercion, approximate equality, or cap-exhausted partial result.

The verifier must not import the generator, the algebraic vertex solver, or the multiquadratic field implementation. Shared source values are permitted only as raw inputs; proof checking arithmetic and LP reconstruction must remain a separately implemented path.

## 7. Implemented certificate bundle

The primary v1 bundle remains unchanged as the proof of maximum common slack. The secondary proof is carried separately in the result field `secondary_certificate_bundle`, using:

- `nagaplas.epc-coupled-algebraic-lexicographic-certificate.v1`.

The implemented bundle currently contains:

- `schema`, `field_generators`, and canonical sorted `station_ids`;
- `primary_delta` and the count of assignments whose primary optimum equals that global value;
- `assignments[]`, keyed by the exact primary assignment index;
- for each retained assignment, an ordered `stages[]` list:
  - `MIN_TOTAL_TRIM` first;
  - one `MIN_STATION` record for each stable-ID-ordered station reached by the global tie-set reduction;
  - each stage contains its exact `value`, `primal_point`, and sparse `dual_certificate`;
- `global_optimum` containing the final assignment index, delta, total trim and complete participant station vector;
- `assignment_tie_break`, which selects the lowest finite assignment index only after the complete station vector is identical.

The verifier reconstructs every assignment LP from the raw pair/edge/external-station inputs, appends the exact equality pairs implied by the already verified global objective prefix, checks each stage's primal feasibility and dual identity over its independently implemented rational coefficient kernel, recomputes every global minimum and tie-set reduction, and checks the final candidate. It imports neither the algebraic solver nor the multiquadratic field implementation.

The current v1 bundle deliberately does not carry a source-input digest, a serialized equality-prefix digest, or aggregate counters. Those are provenance/portable-persistence extensions, not substitutes for the present verifier's reconstruction from raw inputs. Before persisted cross-process certificates or production interchange are claimed, bind the bundle to a canonical input identity and define the digest encoding.

## 8. Scope limitation introduced by Rev 2.7

This specification certifies the current scalar-station research model only. Rev 2.7 correctly identifies that an oblique cutoff line generally intersects the two offset supporting lines at different stations (s_L
e s_R). The physical port is then a trapezoid's far segment, not a perpendicular cross-section at one scalar (	au).

The exact-rational oblique pairwise oracle currently classifies a fixed supplied port segment against a fixed convex footprint. It does not choose the cutoff line, optimize its side stations, or solve the coupled general-oblique EPC problem. Consequently:

- the scalar active-piece LP and this lexicographic certificate extension are valid only in the perpendicular-cut subdomain (mcdot n=0), or another explicitly proved reduction to one scalar station;
- they must not be presented as complete for general Rev 2.7 oblique ports;
- R-10 cutoff-line selection/generation and R-27 physical ownership inputs remain prerequisites for a general oblique coupled solver;
- endpoint-contact, TAPERED_CONTACT, SHARED_SEAM and OVERLAP policies remain owner decisions.

This is a material scope boundary, not a reason to discard the already valid perpendicular-subdomain proofs.

## 9. Finite acceptance tests

The implementation and independent verifier must add at least:

1. unique primary, secondary and full lexicographic optimum;
2. multiple assignments tied on primary slack but separated by total trim;
3. multiple assignments tied on primary and total trim but separated at the first station coordinate;
4. ties that persist through several station coordinates;
5. identical full geometric tuples across different assignment indices;
6. breakpoint points covered by adjacent closed pieces with deterministic assignment tie-break;
7. exact multiquadratic values in primary and secondary equality rows;
8. dependent-radical and rational-field parity;
9. primal witness tampering at every secondary stage;
10. dual multiplier tampering, sign changes and omitted multipliers;
11. wrong equality prefix, wrong tie set and omitted objective stage;
12. missing/duplicated assignment records;
13. cap exhaustion during each objective stage;
14. an infeasible primary assignment with Farkas proof alongside assignments that attain the global primary optimum;
15. randomized bounded rational fixtures compared against a separate exhaustive-vertex/Cramer's-rule oracle.

Every test must preserve the exact source input and seed. The verifier must reject all tampered bundles. A passing test suite is evidence for the implementation, not a replacement for the theorem.

## 10. Current disposition and next step

- Primary multiquadratic primal/dual/Farkas proof objects: IMPLEMENTED / CI-VERIFIED on commit `a40e3d2cdb15ea5e1c8ce956c2b7b4401febaea6`, run `49144652133`.
- Primary proof verifier: IMPLEMENTED / CI-VERIFIED; separate exact Fraction-based code path, not an external proof assistant.
- Secondary minimum-total-trim certificate: IMPLEMENTED / CI-VERIFIED in the separate lexicographic bundle.
- Stable-ID lexicographic station certificates: IMPLEMENTED / CI-VERIFIED, including global tie-set reduction and deterministic final assignment-index selection.
- Exact-head implementation commit: `3f0fa2444e5a949195b40947110c7cde66856fdb`; PR `#97` (stacked on PR `#81`).
- Exact-head CI: workflow run `49148287555`; validate job SUCCESS; Python syntax validation SUCCESS; full regression suite **339 tests in 67.917 seconds, OK**. Analyze job SKIPPED because the run was a pull_request event.
- Verified test additions: all primary-optimal piece assignments tied at a closed breakpoint receive sequential proof stages; deterministic assignment-index selection; rejection of a missing secondary bundle; rejection of a tampered secondary dual multiplier. Existing multiquadratic, primary primal/dual/Farkas and tamper tests remain green.
- Safe branch-and-bound/search-tree proof: NOT IMPLEMENTED.
- General oblique EPC coupled solver: NOT IMPLEMENTED; fixed rational oblique pairwise oracle is CI-VERIFIED only for its declared fixed-input scope.
- R-10 cutoff generation and R-27 physical ownership policy: UNDERSPECIFIED / OWNER DECISION REQUIRED.
- Source-input digest and canonical persisted-certificate identity: NOT IMPLEMENTED; raw-input reconstruction is used by the current verifier.
- Production geometry, Native/Kotlin parity, target ABI conformance: NOT EXECUTED.
- Independent audit: NOT CONDUCTED. GigaChat historical contract-review attempts remain NOT ACCEPTED where their quality gates failed; this CI run did not execute GigaChat.
- Owner approval: NOT RECORDED.
- Stage 3 and ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.

**Next bounded engineering action:** add adversarial secondary-stage tests for unequal cross-assignment trim minima, station-coordinate tie separation, tie-set/equality-prefix tampering and certificate-budget exhaustion. Then continue the separately scoped branch-and-bound proof and general-oblique EPC work without broadening the scalar solver's claims.
