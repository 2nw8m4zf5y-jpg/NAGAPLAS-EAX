# ADR-006 Stage 3 — R-10/R-27 exact counterexample correction

**Date:** 2026-12-13  
**Status:** VERIFIED MATHEMATICAL CORRECTION / ENGINEERING CANDIDATE INPUT / NOT OWNER-APPROVED  
**Corrects:** ADR006_STAGE3_R10_R27_BEVEL_INTERVAL_RECONCILIATION_20261213.md, §4 only.  
**Purpose:** repair the B-end local-coordinate/global-coordinate mismatch in the earlier fixture. The earlier report's B-end line and endpoint coordinates must not be reused.

## 1. Defect in the earlier fixture

The earlier §4 stated a B-end cutoff line in an unspecified coordinate frame and then reported its intersections as though they were global coordinates. It also assigned a B-end station measured from B that did not follow from the displayed line equation. That coordinate bookkeeping was incorrect.

The general derivation in the earlier report (§3) is unaffected. The specific B-end example and all conclusions depending on its displayed coordinates are superseded by this correction.

## 2. Correct exact fixture

Let the physical wall be:

- \(A=(0,0)\), \(B=(10,0)\), \(L=10\);
- global tangent \(u=(1,0)\), global normal \(n=(0,1)\);
- global upper offset side \(y=1\), lower offset side \(y=-1\);
- \(h_L=h_R=1\).

### A-end

The A-end cutoff is expressed in the global A frame:

\[
\mathcal C_A:\quad x+\frac12y=2.
\]

It intersects the upper and lower offset sides at:

\[
P_{A,L}=\left(\frac32,1\right),\qquad
P_{A,R}=\left(\frac52,-1\right).
\]

Thus \(s_{A,L}=3/2\), \(s_{A,R}=5/2\), and \(\tau_A=2\).

### B-end

Use the inward B-local frame:

\[
\xi=10-x,\qquad \eta=-y,
\]

so its tangent and normal are \(u_B=(-1,0)\), \(n_B=(0,-1)\). The left/right thicknesses in this reversed frame are swapped, but remain one in this symmetric fixture.

The B-end cutoff is:

\[
\mathcal C_B:\quad \xi-\frac14\eta=8.
\]

This equation is explicitly in B-local coordinates. Substituting \(\xi=10-x\) and \(\eta=-y\) gives the equivalent global equation:

\[
\mathcal C_B:\quad x-\frac14y=2.
\]

Its global intersections with the offset sides are:

\[
P_{B,\mathrm{upper}}=\left(\frac94,1\right),\qquad
P_{B,\mathrm{lower}}=\left(\frac74,-1\right).
\]

In B-local side notation:

\[
s_{B,R}=\frac{31}{4}\quad\text{(global upper side)},\qquad
s_{B,L}=\frac{33}{4}\quad\text{(global lower side)}.
\]

The B-end centreline station measured inward from B is \(\tau_B=8\). Therefore:

\[
\tau_A+\tau_B=2+8=10=L.
\]

The two physical ports are:

\[
[P_{A,L},P_{A,R}]
=\left[\left(\frac32,1\right),\left(\frac52,-1\right)\right],
\]

\[
[P_{B,\mathrm{upper}},P_{B,\mathrm{lower}}]
=\left[\left(\frac94,1\right),\left(\frac74,-1\right)\right].
\]

They are not identical. Their supporting cutoff lines intersect at the centreline point \((2,0)\), but this single intersection does not make the port segments one shared seam.

## 3. Exact side-wise ownership check

The same-global-side endpoint station sums are:

\[
s_{A,L}+s_{B,R}
=\frac32+\frac{31}{4}
=\frac{37}{4}
=\frac{37}{4}<10,
\]

\[
s_{A,R}+s_{B,L}
=\frac52+\frac{33}{4}
=\frac{43}{4}
=10+\frac34>10.
\]

The upper side has a positive remaining body interval of \(3/4\). The lower side has a \(3/4\) overlap between the endpoint-owned trim intervals. Thus the physical body is invalid under the two-sided no-overlap rule, despite centreline station equality.

All inputs, line coefficients, intersections and comparisons are exact rationals. No floating-point tolerance is involved.

## 4. General implication

For positive asymmetric half-thicknesses, centreline station is a thickness-weighted interpolation of the two side stations. If both side-wise endpoint-ownership inequalities are satisfied and the centreline stations sum exactly to \(L\), the weighted average of two values each no greater than \(L\) is \(L\). Since both weights are strictly positive, both side sums must equal \(L\). The two physical port endpoints therefore coincide after orientation normalization.

Accordingly:

- \(\tau_A+\tau_B\le L\) is necessary but not sufficient for physical non-overlap.
- \(\tau_A+\tau_B=L\) alone is not sufficient to create a shared seam.
- With both side-wise compatibility inequalities enforced, exact centreline equality forces physical port coincidence.
- A side-wise overrun is an atomic edge-ownership failure, not a condition to clamp or hide.

## 5. Disposition

This correction is a mathematical fixture and candidate-contract input. It does not claim that a repository test has been added or executed. The general R-10 cutoff-line selection policy remains UNDERSPECIFIED; the R-27 logical-to-physical ownership mapping remains pending owner ratification; the oblique EPC oracle and coupled solver remain NOT IMPLEMENTED / NOT VERIFIED.

Stage 3 remains OPEN. ADR-006 remains OPEN. Implementation Gate remains NOT AUTHORIZED.
