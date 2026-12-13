# ADR-006 Stage 3 — R-10 / R-27 bevel-to-logical-interval reconciliation

**Date:** 2026-12-13  
**Status:** ENGINEERING FINDING / PROPOSED CANDIDATE CORRECTION / NOT OWNER-APPROVED  
**Repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Branch baseline:** `engineering/adr006-candidate-contract-20261212`  
**Baseline commit:** `56794fa8a348c19304d269b1eb3fba48f92758c6`  
**Scope:** source reconciliation and exact geometric analysis only. No source PART, production code, workflow, or normative requirement is modified.

## 1. Executive finding

R-10 and R-27 are not yet sufficiently specified to provide the external endpoint data required by the Stage 3 coupled EPC solver.

The current candidate also contains a geometric representation gap:

- R-10 describes bevel endpoints as intersections of a bevel cutoff line with the two offset supporting lines. Such a cutoff line may be oblique to the wall centreline.
- The current Rev 2.6 local-port model represents a port as a full cross-section at one scalar station \(s=\tau\), which is perpendicular to the centreline.
- For an oblique cutoff line, its two intersections with the offset supporting lines generally have different longitudinal coordinates. The scalar centreline intersection does not encode the complete physical port segment.
- Consequently, \(\tau_A+\tau_B=L\) alone does not establish that two endpoint bevels form one identical physical seam.

This is an exact geometric issue, not a floating-point tolerance issue. A rational counterexample is given in §4.

**Disposition:** the current scalar-station solver remains a valid conditional reference for its declared scalar-port premises. It is not yet a complete R-10/R-27 station-generation or bevel-ownership model.

## 2. Source coverage and provenance

The working source mirror contains 19 PART files. The following source facts were checked on the branch baseline:

| Source | Exact source content | Finding |
|---|---|---|
| `PART-001.md`, lines 71–76 | R-10 is listed as bevel construction; candidate C-03 says radial scaling violates offset supporting-line conditions. | R-10 is a working traceability label, not a complete construction rule. |
| `PART-001.md`, line 90 | R-27 is listed as T-junction/logical topology edge intervals; the relation between logical half-edge and physical trim is explicitly UNDERSPECIFIED. | No logical-to-physical interval mapping is supplied. |
| `PART-002.md`, lines 27–41 | Defines an offset supporting line and proves radial scaling by \(s\ne1\) moves the endpoint off that line. It says intersection with a bevel cutoff line is a proposal, not an approved rule. | The failure of radial scaling is established; the cutoff-line rule is not. |
| `PART-004.md`, requirements catalogue | Describes adjacent topology and transaction requirements, but does not add a bevel-cutoff equation or a logical-half-edge/physical-trim mapping. | No missing R-10/R-27 definition is supplied here. |

Relevant blob identities at the inspected baseline:

- PART-001: `d1ad008b5a0e635f9081f5647d3298de4cc62a22`
- PART-002: `60e7da53c3a6aa60048dde4ca75a89cc5879570c`
- PART-004: `ff52d150a6446e8914d4823b112ad16a16aef0b0`
- Source manifest: `65b1d6c36b5adff05482b3af55edc9eda2cd1d94`
- Candidate Rev 2.6: `f634e14855fcbaffe9df789dd312a76c90636a0d`

The 19-part source manifest identifies the selected working copy. It does not convert the source mirror into the historical original or make its candidate proposals normative.

## 3. Exact parameterization of an oblique bevel

Let a directed wall half-edge start at \(A\), have unit tangent \(u\), unit normal \(n\), and finite length \(L>0\). Let the positive left and right half-thicknesses be \(h_L>0\) and \(h_R>0\).

The two offset supporting lines are:

\[
\mathcal L_L=\{A+s u+h_L n:s\in\mathbb R\},
\qquad
\mathcal L_R=\{A+s u-h_R n:s\in\mathbb R\}.
\]

Represent a proposed bevel cutoff line in general form:

\[
\mathcal C=\{x:m\cdot(x-A)=\kappa\},
\]

where \(m\ne0\). A unique intersection with each offset supporting line requires:

\[
m\cdot u\ne0.
\]

The two bevel endpoints are then:

\[
s_L=\frac{\kappa-h_L(m\cdot n)}{m\cdot u},
\qquad
s_R=\frac{\kappa+h_R(m\cdot n)}{m\cdot u},
\]

\[
B_L=A+s_Lu+h_Ln,
\qquad
B_R=A+s_Ru-h_Rn.
\]

The cutoff line intersects the centreline at the scalar centreline station:

\[
\tau_c=\frac{\kappa}{m\cdot u}.
\]

The difference between the two side stations is:

\[
s_L-s_R=-\frac{(h_L+h_R)(m\cdot n)}{m\cdot u}.
\]

Since \(h_L+h_R>0\), the side stations are equal only when \(m\cdot n=0\), i.e. when the cutoff line is perpendicular to the wall centreline. For a general oblique bevel, \(s_L\ne s_R\).

Therefore the physical port is the segment \([B_L,B_R]\), not generally the perpendicular cross-section at \(\tau_c\). The centreline station is useful metadata, but it is not a complete representation of the bevel boundary.

The formula is a parameterization of the proposal recorded in PART-002. It does **not** choose \(m\) or \(\kappa\), and therefore does not invent the missing bevel policy.

## 4. Exact rational counterexample: equal centreline station, different physical seam

Take a wall with:

- \(A=(0,0)\), \(B=(10,0)\), \(L=10\);
- \(u=(1,0)\), \(n=(0,1)\);
- \(h_L=h_R=1\).

Choose the A-end cutoff line:

\[
\mathcal C_A:x+\frac12y=2.
\]

Its exact intersections with the offset lines \(y=1\) and \(y=-1\) are:

\[
B_{A,L}=\left(\frac32,1\right),
\qquad
B_{A,R}=\left(\frac52,-1\right).
\]

Its centreline station is \(\tau_A=2\).

Choose a different B-end cutoff line:

\[
\mathcal C_B:x+\frac14y=2.
\]

Its exact intersections with the same physical offset lines are:

\[
B_{B,L}=\left(\frac74,1\right),
\qquad
B_{B,R}=\left(\frac94,-1\right).
\]

The B-end centreline station, measured from \(B\), is \(\tau_B=8\). Thus:

\[
\tau_A+\tau_B=2+8=10=L.
\]

The scalar equality condition is satisfied, but the two physical port segments are different:

\[
\left[\left(\frac32,1\right),\left(\frac52,-1\right)\right]
\ne
\left[\left(\frac74,1\right),\left(\frac94,-1\right)\right].
\]

They meet at the centreline point \((2,0)\), but they are not the same segment. A shared logical seam ID or equality of centreline stations cannot make these distinct physical segments one common port.

All coordinates and coefficients in this counterexample are rational. No approximate arithmetic or tolerance is involved.

**Consequence:** the candidate rule “\(\tau_A+\tau_B=L\) implies one shared seam” is incomplete when oblique bevel cutoffs are permitted. It needs either a geometric port-coincidence condition or a more general two-ended body/ownership construction.

## 5. R-27 representation gap

A scalar logical interval model can represent the complete physical trim only under an additional restriction or an explicitly defined projection policy.

The candidate currently uses:

- A-end interval \([0,\tau_A]\);
- regular body interval \([\tau_A,L-\tau_B]\);
- B-end interval \([L-\tau_B,L]\);
- a port represented as the full cross-section at \(s=\tau\).

This is internally coherent for perpendicular cutoff ports. It is not automatically equivalent to the oblique R-10 construction above.

A complete R-27 mapping must identify, at minimum:

1. Stable logical identity: Wall ID, endpoint ID, and half-edge orientation.
2. The parameter domain and direction of the logical half-edge.
3. Whether a physical trim is represented by one centreline station, a pair of side stations, or the complete canonical port segment.
4. The exact mapping under orientation reversal, including left/right thickness exchange.
5. The ownership of the bevel segment, adjacent wall body, and any shared seam.
6. The two-ended compatibility condition for a finite wall.
7. Deterministic behavior for exact equality, overlap, degenerate ports, and missing external endpoint data.

The current source does not define these fields or rules. They remain proposed candidate semantics, not recovered normative text.

## 6. Candidate correction paths

### Path A — retain scalar stations

Restrict the bevel cutoff line to be perpendicular to the wall centreline. Then \(m\cdot n=0\), so:

\[
s_L=s_R=\tau_c.
\]

This preserves the current scalar interval and perpendicular-port model. It is the smaller change, but it restricts the geometry and does not support general oblique bevel cutoffs.

### Path B — retain general oblique bevels (recommended engineering direction)

Make the exact physical port segment \([B_L,B_R]\) the primary R-10 output. Preserve the centreline station as derived metadata, and retain both side stations as part of the trim boundary record.

R-27 should map each stable logical half-edge to the canonical physical trim boundary, including orientation and side correspondence. Two endpoint trims must be checked using their complete physical boundaries and the resulting regular-body polygon, not only the sum of two centreline stations.

For an exact shared seam, the endpoint port segments must be identical after orientation normalization, including endpoint coordinates and ownership identity. If the segments differ, the result must not be represented as one shared seam.

The scalar inequality \(\tau_A+\tau_B\le L\) may remain a necessary centreline condition, but it must not be treated as a sufficient physical non-overlap or seam-identity proof for oblique cutoffs.

This path preserves general bevel geometry and is the safer candidate direction. It requires revision of the current port and edge-ownership model, plus a new independent oracle. It is not yet owner-ratified.

## 7. Required finite verification set

Before R-10/R-27 can be marked resolved in the candidate:

1. Exact perpendicular-cut fixture: \(m\cdot n=0\) reduces both side stations to \(\tau_c\).
2. Exact oblique-cut fixture: both endpoints remain on their respective offset supporting lines.
3. Exact orientation-reversal fixture: global port geometry is unchanged after reversing the half-edge and swapping left/right thicknesses.
4. Dual-end fixture from §4: equal centreline stations with unequal port segments must not be accepted as one shared seam.
5. Exact identical-port fixture: one shared seam is accepted only when the canonical segments and ownership identity agree.
6. Two-ended body fixtures: no side inversion, self-crossing, positive-area overlap, or unowned gap; exact boundary cases are classified explicitly.
7. Missing R-10/R-27 endpoint data: coupled EPC returns NOT CERTIFIED, not INFEASIBLE, and does not set the missing station to zero or optimize it freely.
8. Permutation invariance: input edge order and endpoint enumeration do not change canonical geometry or ownership.

The exact-rational counterexample in §4 is a mathematical fixture specification, not a claim that a repository test or production test has already been executed.

## 8. Stage 3 and solver boundary

The existing nonparticipant-input gate remains correct in principle: \(I_N=I_E\setminus I_P\) must be supplied by an independently defined endpoint/ownership process. The EPC optimizer must not invent these values.

However, if the accepted R-10/R-27 model returns oblique physical ports, the external input cannot be treated as only an unexplained scalar without also preserving the physical port data needed for edge ownership and seam validation.

Accordingly:

- Pairwise active-piece construction: PROVEN under its exact rational premises.
- Finite multi-pair rational reference solver: PROVEN under its declared fixed-input, scalar-station premises.
- Four-station independent oracle: CI-VERIFIED on commit `21b1831712347445a44b13c1166e1907a3f94c4f`, run `49079645446`.
- General R-10 bevel cutoff policy: UNDERSPECIFIED.
- General R-27 logical-to-physical ownership mapping: UNDERSPECIFIED.
- Scalar equality as proof of an oblique shared seam: CONTRADICTED by the exact counterexample in §4.
- Production geometry, algebraic/binary64 backend, portable certificates, independent audit, and owner acceptance: OPEN / NOT VERIFIED.
- Stage 3 and ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.

## 9. Required next step

Revise the candidate contract to select and define the R-10/R-27 representation path before extending the EPC solver again. The recommended path is general oblique ports as first-class physical boundaries, with R-27 preserving their exact mapping to stable logical half-edge ownership.

Do not modify PART-001…PART-019 or present this report as historical source recovery. Do not close Stage 3 or authorize implementation on the strength of this analysis alone.
