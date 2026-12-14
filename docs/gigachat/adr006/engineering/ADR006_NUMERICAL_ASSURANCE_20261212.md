# ADR-006 — Numerical Assurance Contract

**Date:** 2026-12-12  
**Status:** candidate numeric contract; not owner-approved; no target conformance verified.

## 1. Numeric meaning

1.1. Every finite binary64 input coordinate and thickness is interpreted as the exact dyadic value represented by its bit pattern. This is the numerical input semantics for the candidate oracle. It is not a claim that the value equals the intended physical measurement.

1.2. Non-finite inputs are rejected before geometric ordering, normalization, arrangement or persistence.

1.3. Signed zero is canonicalized at serialization boundaries if adopted. Numeric equality of coordinates must not be delegated solely to a total-order comparison that distinguishes -0 and +0.

1.4. The candidate must declare one world-length unit and use it consistently for coordinates, thicknesses, trim stations and clearances. Unit conversion and acceptable scale domain are owner decisions.

## 2. Exact semantic geometry versus exported geometry

2.1. Exact algebraic geometry is the semantic oracle for the candidate half-strip and arrangement model. Normalization may introduce square roots; exact predicates must account for that. This is not a claim that production code currently implements algebraic arithmetic.

2.2. The preferred clearance target for a bounded verifier is the exact set represented by the final exported binary64 vertices. Those vertices are exact dyadic data once serialized. The verifier must validate and certify those actual vertices, not reconstruct an ideal rectangle from pre-export vectors.

2.3. If the owner requires clearance relative to intended pre-round geometry, the error budget must include every operation that constructs stations, vertices, ports and exports. The current E_proj/E_sat_total expressions do not yet establish such a complete bound.

2.4. Candidate coordinate rounding is one final round-to-nearest, ties-to-even conversion per coordinate after exact canonical geometry. The nominal coordinate error is bounded by half the local binary64 spacing; the accepted global geometric error budget E_out_max is an owner decision. Any rounded topology collapse, duplicate nonadjacent vertex, self-intersection, orientation loss or port mismatch is a controlled failure, never an implicit repair.

## 3. Exported primitive and SAT verifier

3.1. Validate finite exported vertices, canonical order, strict convexity and nondegeneracy using robust/exact predicates. A collapsed or invalid quadrilateral is INVALID_INPUT or NOT CERTIFIED.

3.2. For a convex quadrilateral and segment, test all four quadrilateral edge normals and the segment normal. Do not reduce the set to two axes.

3.3. For each axis, outward-enclose every vertex projection. Compute lower/upper bounds for minima and maxima. Compute both oriented projection gaps with downward rounding.

3.4. Let g_lo be a proven lower bound for a positive projection gap and norm_hi a proven upper bound for the exact axis norm. Certification requires at least one valid axis with g_lo >= up(d_phys * norm_hi), where d_phys is the approved physical clearance. The source also contains a strict comparison form; equality policy must be frozen explicitly before normative adoption.

3.5. If no axis certifies the required gap, return NOT CERTIFIED. This does not establish overlap or infeasibility. A finite axis certificate is conservative and may reject a geometrically valid clearance case.

## 4. Sound interval primitives

For finite closed intervals A=[a_lo,a_hi] and B=[b_lo,b_hi]:

- AddI: lower and upper endpoints are sound outward enclosures of exact endpoint sums.
- MulI: lower is the minimum and upper is the maximum of the four exact endpoint products, each rounded outward.
- SquareI: handle correlation. If 0 is in A, the lower bound is exact +0 and the upper bound is the outward maximum of endpoint squares. Do not use a naive generic MulI(A,A) if it loses the same-operand correlation.
- DivI: only when 0 is excluded from B. If 0 is in B, return NOT CERTIFIED unless a separately approved split-domain operation exists.
- SqrtI: only when a_lo>=0; outward-round both roots. Do not clip a negative lower endpoint to zero.
- DotI and projection: use sound MulI and AddI primitives; preserve dependencies where they are required for a proof.

Every primitive must return a finite enclosure or NOT CERTIFIED. Saturation to DBL_MAX and silent clipping are forbidden.

## 5. TwoSum and residual-directed IntervalAdd

5.1. The candidate TwoSum graph is the exact six-operation sequence mapped to Knuth Algorithm 2.4 and equation (2.11). Preserve every rounding point. The external theorem assumes its stated floating-point model; the paper mapping alone does not establish the NAGAPLAS target execution environment.

5.2. Under finite inputs |a|,|b|<=2^1020, round-to-nearest, gradual underflow and binary64 operations without reassociation, the source derives finite intermediate bounds through db. Final residual safety relies on the exact-transform theorem. The owner must choose between accepting the external theorem as a normative lemma or requiring a self-contained derivation in the candidate.

5.3. Given x+y=s+e exactly:
- lower endpoint: nextDown(s) if e<0, else s;
- upper endpoint: nextUp(s) if e>0, else s.

Reject if the required neighbor is infinite or the runtime profile cannot guarantee the theorem premises.

5.4. This rule must be checked against an independent exact dyadic oracle at exact sums, positive/negative residuals, binade boundaries, signed zero, subnormal boundaries and finite extremes.

## 6. Composition and range analysis

6.1. Define beta([lo,hi])=max(abs(lo),abs(hi)). If beta(A),beta(B)<=M, then exact endpoint addition has magnitude <=2M. This local result does not make the M-bounded TwoSum input domain compositionally closed.

6.2. Before a result is consumed by another TwoSum node requiring |endpoint|<=M, validate the actual finite binary64 endpoints. A static bound B>M means NOT PROVEN for that consumer; it does not prove the actual value is outside the domain.

6.3. Static transfer uses exact dyadic or rigorously upward-rounded bound arithmetic. Runtime guards may accept actual values that satisfy the next consumer even if a coarse static bound is inconclusive.

6.4. All intermediate nodes and certificates remain staged until every node and downstream consumer guard succeeds. No partial certificate is externally visible.

6.5. Terminal-output policy is separate. A terminal result not consumed by another TwoSum node is governed by its own output contract, not automatically by the next-call input bound.

6.6. MulI, SquareI, DivI, SqrtI, DotI and SAT transfer functions require complete outward primitive definitions, finite-range proofs, denominator guards, dependency handling and a finite DAG proof. The current formulas are a mathematical framework, not an implemented verifier.

## 7. Target conformance evidence required

Before any claim of executable numeric assurance, the target build must identify:
- compiler and exact version;
- target CPU and Android ABI;
- compile flags, including fast-math, contraction and reassociation settings;
- rounding mode and FENV access behavior;
- gradual-underflow behavior and FTZ/DAZ state;
- FMA and TwoProd implementation, if used;
- exact operation graph and binary64 storage/rounding points;
- test binary identity, source SHA, run identity and complete test output.

Required executable tests include:
1. exact TwoSum identity against an exact dyadic oracle over the approved domain;
2. IntervalAdd containment across exact, inexact, positive-residual, negative-residual, zero and subnormal cases;
3. outward interval multiplication, square, division and square root;
4. SAT interval projection and clearance against exact rational fixtures;
5. overflow, underflow, FTZ/DAZ and rounding-mode guards;
6. repeated execution and supported-ABI reproducibility.

A host test does not prove Android ABI behavior. A passing numerical suite does not replace the mathematical proof. No such production/ABI test is recorded as executed in this dossier.

## 8. Numeric closure status

- Exact dyadic input interpretation: candidate semantic model.
- S1–S4 geometry: PROVEN under exact premises, not numeric implementation proof.
- SAT axis set: PROVEN under convex quadrilateral/segment premises.
- Exported-set interval certificate: formalized candidate, primitives not implemented/verified.
- E_out_max, d_phys semantics and numeric domain: OWNER DECISION REQUIRED.
- TwoSum theorem adoption/self-contained proof: OWNER DECISION REQUIRED.
- Compiler/FENV/FTZ/DAZ/ABI conformance: UNKNOWN / NOT VERIFIED.
- Production tests: NOT EXECUTED.
