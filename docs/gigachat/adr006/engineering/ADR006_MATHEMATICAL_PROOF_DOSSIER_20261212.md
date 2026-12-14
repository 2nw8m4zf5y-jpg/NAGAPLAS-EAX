# ADR-006 — Mathematical Proof Dossier

**Date:** 2026-12-12  
**Status:** engineering proof dossier; no owner approval; no production conformance claim.

## 1. Proof-status rules

A result marked PROVEN is valid only under its listed premises. A numerical experiment is OBSERVED, not a proof. A candidate test is NOT EXECUTED unless a real test run exists. None of the proofs below establishes that the production implementation follows the candidate mathematics.

## 2. Contradicted sector claims

### P-001 — positive asymmetric thickness does not imply positive convex miter parameters

**Source:** PART-003.md:7-28.  
**Premises:** exact planar geometry; N=(0,0); u_i=(1,0), n_i=(0,1); u_j=(-3/5,4/5), n_j=(-4/5,-3/5); h_i^L=1 and h_j^R=1/10.

The offset points are C_i=(0,1) and C_j=(2/25,3/50). Solve:

C_i + lambda*u_i = C_j + mu*u_j.

The y equation gives 1 = 3/50 + (4/5)mu, hence mu=47/40. The x equation gives lambda = 2/25 - (3/5)(47/40) = -5/8.

The sector is convex, but the parameter on the first ray is negative. Therefore the universal positive-miter-parameter claim is CONTRADICTED. This does not select a replacement algorithm.

### P-002 — V_out does not equal the described perpendicular-line intersection

**Source:** PART-003.md:30-47.  
**Premises:** same exact basis and thicknesses as P-001.

The perpendicular line through C_i has direction n_i and passes through N because C_i=N+h_i^L*n_i. The perpendicular line through C_j has direction n_j and also passes through N because C_j=N-h_j^R*n_j. For nonparallel normals, their intersection is N.

The proposed expression gives V_out=N+h_i^L*n_i+h_j^R*n_j=(-2/25,47/50), which is not on the first perpendicular line x=0. The formula/description pair is CONTRADICTED as written.

### P-003 — angle classes overlap

**Source:** PART-003.md:49-63.  
For any eps_straight>0:
- theta=pi-eps_straight/2 is both CONVEX and STRAIGHT;
- theta=pi+eps_straight/2 is both REFLEX and STRAIGHT.

The predicates are not a disjoint partition. A deterministic precedence or disjoint classification is required. No epsilon value is selected.

## 3. Exact half-strip properties

Let each footprint be P_i={N+s*u_i+q*n_i | 0<=s<=L_i, -h_i^R<=q<=h_i^L}, with L_i>0 and h_i^L,h_i^R>0, and let U be their finite union.

### P-004 — radial/star-shaped property

For x=N+s*u_i+q*n_i in P_i and any alpha in [0,1], N+alpha(x-N)=N+(alpha*s)u_i+(alpha*q)n_i. Since the longitudinal interval and transverse interval are convex and contain zero, this point remains in P_i. Therefore each P_i is star-shaped with respect to N, and so is U because every point's radial segment lies in the same P_i.

**Status:** PROVEN under exact common-N half-strip premises.  
**Source:** PART-006.md:90-106 and PART-007.md:1-3.

### P-005 — angular support is connected

For a unit direction v, the ray N+r*v enters P_i for sufficiently small r>0 exactly when v dot u_i>=0, with the equality case supplied by the positive cap thickness. Thus each angular support is a closed semicircle. Any two closed semicircles on S1 intersect; the finite union is connected.

**Status:** PROVEN under positive two-sided thickness.  
**Source:** PART-007.md:1-3.

### P-006 — interior(U) is connected

For any two non-antiparallel directions, the forward open half-planes intersect in an open wedge; a sufficiently small positive neighborhood in that wedge lies in both footprints because lengths and both half-thicknesses are positive. For exactly antiparallel directions, their transverse intervals overlap in a nonzero neighborhood around q=0, and the two half-strips cover a neighborhood around N from opposite sides. Thus the footprint interiors connect through interior(U).

**Status:** PROVEN under the premises in §15.  
**Source:** PART-007.md:8-11.

### P-007 — one simple polygonal boundary for non-degenerate finite union

Because U is star-shaped, each ray from N intersects U in one radial interval [0,rho(theta)]. Its angular support is connected by P-005. On each active rectangle edge, rho is determined by a finite set of ray/edge bounds; the upper envelope has finitely many breakpoints. At a breakpoint, the outer boundary is joined by a radial segment between the one-sided limits. Distinct rays intersect only at N. If the support is the full circle, positive two-sided thickness makes N interior; if it is a proper arc, the two endpoint radial segments close the outer chain through N. The resulting boundary is one simple polygonal curve.

**Status:** PROVEN for exact finite common-N half-strips with L_i>0 and both half-thicknesses strictly positive. It does not prove a robust arrangement implementation, local trim ownership or historical source conformance.  
**Source:** PART-007.md:34-67.

### P-008 — one-sided thickness invalidates P-007

Take N=(0,0), L=1 and opposing footprints P0=[0,1]x[0,1] and P180=[-1,0]x[-1,0]. Their intersection is exactly {N}; the union has two interior components touching at N and does not have one simple Jordan boundary.

**Status:** PROVEN exact counterexample.  
**Source:** PART-007.md:74-84.

## 4. Local ownership and EPC

### P-009 — global union boundary is not local junction output

A whole-wall footprint includes remote wall caps and geometry outside the node-owned trim interval. Therefore a local junction must use clipped footprints Q_N,e and emit only local exposed fragments plus explicit interface ports.

**Status:** PROVEN scope distinction.  
**Source:** PART-009.md:34-55 and PART-009.md:63-90.

### P-010 — pairwise port collision stations form a closed interval

Under the exact orthonormal unit-ray model, the set of (t,q) for which a point on the port cross-section lies in another clipped footprint is the intersection of finitely many closed half-planes and bounded rectangles. It is therefore compact and convex. Its projection onto the t-axis is a compact convex subset of R, hence a closed interval. The last collision station f_ij is attained.

**Status:** PROVEN under the exact model and positive-domain assumptions.  
**Source:** ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md, §§3–6.

### P-011 — strict last-station rule is sufficient, not complete for endpoint-owned EPC

For t>f_ij(tau_j), the complete cross-section of ray i is disjoint from Q_j, so tau_i>f_ij(tau_j) is sufficient for closed-port disjointness. It is stronger than relative-interior EPC when endpoint-only contact is permitted. An exact rational fixture shows equality can leave only an endpoint contact while the port relative interior remains disjoint.

**Status:** PROVEN; strict threshold is not necessary for endpoint-owned EPC.  
**Source:** ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md, §§5–7; ADR006_C02_EPC_CLAUSES_2_5_AND_SHORT_WALL_20261212.md, §4.

### P-012 — same-direction duplicate rays make strict independent-port isolation infeasible

For u_i=u_j, c=1 and sigma=0. With positive half-thicknesses, the pairwise collision station interval is [0,tau_j]. The two strict requirements imply tau_i>tau_j and tau_j>tau_i, a contradiction.

**Status:** PROVEN for independent strict port decomposition.  
**Source:** ADR006_C02_EPC_COUPLED_STATION_CONSTRAINTS_20261212.md, §5.

### P-013 — endpoint trim overrun is infeasible for separate ownership

For edge length L_e, two nonnegative endpoint intervals can be disjoint and leave a nonnegative regular-body interval only if tau_A+tau_B<=L_e. If the sum exceeds L_e, separate endpoint ownership is impossible. Strict rejection versus a joint cluster is not derivable from geometry.

**Status:** PROVEN algebraically; policy owner-owned.  
**Source:** PART-010.md:84-90; ADR006_C02_EPC_CLAUSES_2_5_AND_SHORT_WALL_20261212.md, §9.

### P-014 — fast pairwise threshold is not a complete joint solver

The source explicitly identifies branch-dependent max/min terms and a disjunctive piecewise-linear feasibility problem. Failure of a sufficient fast threshold does not prove infeasibility. A complete solver must enumerate/solve all active pieces or provide another proved global method, preserve strict inequalities and select deterministically.

**Status:** PROVEN limitation of the fast path; complete solver remains proposed.  
**Source:** PART-011.md:36-49; ADR006_C02_EPC_COUPLED_STATION_CONSTRAINTS_20261212.md, §§2-7.

## 5. SAT and interval proof obligations

### P-015 — candidate SAT axis set

For a strictly convex quadrilateral and a segment, the candidate separating-axis set is all four quadrilateral edge normals plus the segment normal. For each axis, projection extrema must include all vertices and both oriented gaps. A valid outward lower gap can certify distance at least d_phys when compared with an upward bound on d_phys times axis norm.

**Status:** PROVEN under convex quadrilateral/segment assumptions.  
**Source:** PART-013.md:23-52; PART-014.md:1-13.

### P-016 — TwoSum / IntervalAdd conditional soundness

If the exact TwoSum graph satisfies x+y=s+e under the accepted IEEE model, then:
- lower enclosure is nextDown(s) iff e<0, otherwise s;
- upper enclosure is nextUp(s) iff e>0, otherwise s.

This is conditional on the theorem, finite intermediates, rounding mode, gradual underflow and preservation of the operation graph. A source paper mapping does not prove compiler/runtime conformance.

**Status:** PROVEN CONDITIONALLY; external theorem adoption or self-contained derivation remains open.  
**Source:** PART-015.md:30-42, PART-015.md:65-71, PART-016.md:1-18.

### P-017 — local TwoSum input guard is not closed under composition

For M=2^1020, [M,M]+[M,M]=[2M,2M] is finite and valid as a single exact sum, but the result exceeds the next call's |endpoint|<=M precondition. A runtime consumer guard or sound static range proof is required before feeding a result into another TwoSum call.

**Status:** PROVEN exact counterexample.  
**Source:** PART-016.md:66-92; PART-017.md:1-50.

### P-018 — constructive finite active-piece enumeration for the pairwise EPC LP

For fixed exact coefficients c and sigma with c²+sigma²=1, the pairwise feasible region is a bounded nonempty intersection of six half-planes. Each non-parallel pair of boundary lines yields an affine candidate vertex in station x. There are at most 15 such candidates. Testing each against all six inequalities gives one closed feasibility interval. The objective at each candidate is affine. The complete upper-envelope breakpoint set consists of the domain endpoints, all candidate interval endpoints and all pairwise objective crossings over overlapping intervals. There are at most 137 breakpoints and 136 open cells. On each cell, candidate feasibility and objective ordering are constant; exact midpoint selection and exact endpoint checks produce the complete piece list.

**Status:** PROVEN under exact pairwise LP premises.  
**Reference evidence:** ADR006_STAGE3_ACTIVE_PIECE_ENUMERATION_20261213.md; exact Fraction oracle; four local test methods; 500 fixtures and 4,436 exact comparisons against independent clipping. General algebraic direction comparison remains unimplemented.

### P-019 — pair-participant positivity and solver variable scope

For every pair, (v,r)=(0,0) is feasible, so f_ij>=0. If both orientations are present, every station variable participating in at least one directed pair has an outgoing pair inequality; a positive common slack therefore implies its station is positive. No separate positivity row is required for those participants. Applying tau_i>=delta to every edge-coupled endpoint variable can overconstrain an isolated/unpaired endpoint that has no EPC pair obligation. The solver must distinguish pair participants I_P from all edge-coupled endpoint variables I_E; nonparticipants remain governed by edge ownership and R-10/R-27. The empty-pair set bypasses the optimizer.

**Status:** PROVEN conditional implication; explicit index-set contract correction required.  
**Reference:** ADR006_STAGE3_ACTIVE_PIECE_ENUMERATION_20261213.md, §5.

## 6. Claims that remain unproved or unverified

- The exact E_sat_total/E_proj operation-level error formula is not proven for the full construction graph.
- The complete multi-pair coupled EPC LP solver, exact primal/dual certificate generation and algebraic coefficient backend remain open. Pairwise active-piece generation is now proven and the rational reference prototype is verified; the candidate station objective still requires owner ratification.
- The arrangement implementation's exactness, degeneracy handling and output canonicalization are not verified.
- The TwoSum theorem's applicability to every accepted input and the target compiler/runtime execution profile remain open.
- None of the mathematical results proves production code conformance or Native/Kotlin parity.
