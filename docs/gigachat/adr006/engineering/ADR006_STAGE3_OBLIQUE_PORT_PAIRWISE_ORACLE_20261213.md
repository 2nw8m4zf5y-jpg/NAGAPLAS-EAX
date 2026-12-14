# ADR-006 Stage 3 — Exact pairwise oracle for oblique physical ports

**Date:** 2026-12-13  
**Status:** RESEARCH PRIMITIVE IMPLEMENTED / 15 TEST METHODS CI-VERIFIED  
**Roadmap:** Stage 3 of 5 — local ownership, interface ports and coupled feasibility  
**Candidate baseline:** Rev 2.7  
**Scope:** exact-rational relative-interior intersection of a physical port segment with another endpoint-owned convex half-strip footprint  
**No production implementation, owner-semantic approval, or full EPC solver is claimed.**

## 1. Gap addressed

The current exact-rational EPC active-piece oracle reduces a pairwise collision test to a scalar station function under its perpendicular cross-section port model. R-10/R-27 permits a proposed oblique cutoff-line construction, whose physical port has two distinct side endpoints. The asymmetric-port theorem and short-wall classification establish sidewise ownership, but they do not yet provide an exact pairwise collision predicate operating directly on the complete oblique port segment.

This change adds that missing geometric primitive for fixed rational local footprints. It does not choose the cutoff line, solve for its stations, or replace the coupled station solver.

## 2. Geometric input model

A local directed half-edge is supplied with exact origin N, exact right-handed orthonormal tangent/normal pair (u,n), positive half-thicknesses hL,hR, and positive side stations sL,sR.

The endpoint-owned footprint is the closed convex trapezoid with cyclic vertices:

\[
Q=[N-h_Rn,\;N+s_Ru-h_Rn,\;N+s_Lu+h_Ln,\;N+h_Ln].
\]

The physical port is the complete far segment:

\[
P=[N+s_Lu+h_Ln,\;N+s_Ru-h_Rn].
\]

For an oblique cutoff, sL and sR differ in general. The model stores both endpoints; the centreline station is not used as a substitute.

The reference builder requires sL,sR>0, hL,hR>0, and an exact rational right-handed orthonormal frame. It rejects degenerate inputs rather than repairing them. Algebraic directions derived from arbitrary binary64 normalization are outside this primitive's domain.

## 3. Exact segment/convex-footprint predicate

Parameterize the port as p(t)=p0+t(p1-p0), 0<=t<=1. Normalize the footprint to counter-clockwise vertex order v0,...,v(m-1). For each directed polygon edge e_k=v_(k+1)-v_k, closed-convex membership is exactly:

\[
\operatorname{cross}(e_k,p(t)-v_k)\ge0.
\]

Each condition is affine in t:

\[
\alpha_k+\beta_k t\ge0,\quad
\alpha_k=\operatorname{cross}(e_k,p_0-v_k),\quad
\beta_k=\operatorname{cross}(e_k,p_1-p_0).
\]

Starting with I=[0,1], intersect I with every exact half-line constraint. If beta_k=0, the constraint is either always satisfied or makes the intersection empty. Otherwise its exact rational root updates the lower or upper endpoint of I. Because the footprint is convex, the final intersection is one closed interval or empty.

The exact result classes are:

- DISJOINT: the closed port segment has empty intersection with the closed footprint.
- ENDPOINT_ONLY: the intersection is confined to t=0 or t=1. This is not promoted to clearance; a separate endpoint/seam ownership policy is required.
- RELATIVE_INTERIOR_CONTACT: the intersection contains any t in (0,1). This includes proper crossing, containment, polygon-vertex contact in the port interior, and positive-length coincident boundary intervals.

The symmetric pairwise wrapper checks both obligations P_i intersect Q_j and P_j intersect Q_i. It returns INTERIOR_CONFLICT if either relative interior intersects, ENDPOINT_CONTACT_REQUIRES_POLICY if only endpoint contact remains, and DISJOINT only if both directed obligations are disjoint.

## 4. Correctness argument

For a counter-clockwise strictly convex polygon, its closed interior is the intersection of the closed left half-planes of its directed edges. Substituting the affine segment parameterization turns each half-plane condition into one exact linear inequality in scalar t.

The intersection of finitely many intervals and half-lines with [0,1] is an interval or empty. The clipping algorithm maintains exactly that intersection after each edge. By induction over the polygon edges, the final interval equals precisely the set of segment parameters whose points belong to the closed polygon.

A nonempty interval intersects the relative interior of the segment exactly when its upper endpoint is greater than zero and its lower endpoint is less than one. Otherwise any remaining contact is confined to a port endpoint. Thus the three result classes are exhaustive and mutually exclusive.

All operations are over integers and fractions.Fraction; no epsilon, floating-point comparison, sampling, or production geometry output is used.

## 5. Executable evidence

Added:
- .github/scripts/adr006_oblique_port_pairwise_oracle.py
- .github/scripts/test_adr006_oblique_port_pairwise_oracle.py

Fifteen exact-rational test methods pass on the exact branch commit. GitHub Actions run 49112821169 completed SUCCESS on commit 09b48ae5ac73458a03776e48f7c1bb99e69713e9. The validate job passed Python syntax validation and the complete EAX regression suite: **280 tests in 23.182 seconds, OK**. All 15 methods in test_adr006_oblique_port_pairwise_oracle.py appear in the job log with result ok. The analyze job was skipped by pull_request policy; no independent audit was performed.

The local prototype run had 14 scenarios; the committed test module adds one further explicit invalid-frame/domain test. Exact committed-module verification is the CI result above.

## 6. Boundaries

**PROVEN under the stated premises:**
- the clipping interval equals the exact intersection of a segment with a closed strictly convex polygon;
- the result classes distinguish no contact, endpoint-only contact, and relative-interior contact;
- the symmetric wrapper checks both directed port/other-footprint obligations.

**CI-VERIFIED on exact commit 09b48ae5ac73458a03776e48f7c1bb99e69713e9:**
- all 15 exact-rational test methods pass;
- full configured EAX regression suite: 280 tests, 23.182 seconds, terminal result OK;
- validate job SUCCESS; analyze job SKIPPED by pull_request policy.

**NOT ESTABLISHED:**
- R-10 cutoff-line selection/generation;
- R-27 logical-to-physical trim record and persistence semantics;
- owner policy for endpoint-only contacts, tapered contact, shared seam, or overlap;
- pairwise geometry after multi-ray arrangement clipping or union/fragment ownership;
- generalized coupled station optimization over the new segment/polygon predicate;
- exact algebraic/binary64 direction backend;
- portable certificates, production geometry, Native/Kotlin parity, target ABI behavior, or independent audit.

DISJOINT is local to the two directed pairwise contact obligations for the supplied fixed rational footprints. It is not a global EPC_FEASIBLE result.

**Stage 3 remains OPEN. ADR-006 remains OPEN. Implementation Gate remains NOT AUTHORIZED.**
