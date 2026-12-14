# ADR-006 Stage 3 — Asymmetric physical-port identity theorem

**Date:** 2026-12-13  
**Status:** PROVEN under stated premises; exact-rational regression added, CI pending  
**Roadmap:** Stage 3 of 5, local ownership / interface ports / coupled feasibility  
**Candidate baseline:** Rev 2.7  
**Scope:** R-10/R-27 two-ended bevel compatibility with strictly positive asymmetric half-thicknesses  
**No production implementation or owner-semantic approval is claimed.**

## 1. Gap addressed

The Rev 2.7 derivation uses positive side weights to relate the two sidewise trim sums to the derived centreline station sum. The previous regression used symmetric thicknesses for its endpoint-reversal and seam examples, and its weighted-equality test instantiated the conclusion directly rather than exercising the implication over varied positive weights.

This note closes that narrow mathematical test gap. It does not choose the R-10 cutoff-line policy or define how production creates cutoff lines.

## 2. Definitions

Let a finite wall edge have length L>0, left half-thickness h_L>0, and right half-thickness h_R>0. At endpoint A, let inward side stations be a_L,a_R. At endpoint B, the inward frame is reversed and the widths swap; let its local side stations be b_L,b_R.

The two physical side sums are

U=a_L+b_R, D=a_R+b_L.

The centreline stations derived from the two cutoff-line intersections are

tau_A=(h_R*a_L+h_L*a_R)/(h_L+h_R),
tau_B=(h_L*b_L+h_R*b_R)/(h_L+h_R).

Therefore

tau_A+tau_B=(h_R*U+h_L*D)/(h_L+h_R).  (1)

The endpoint-reversal width swap is essential: h_B,L=h_R and h_B,R=h_L.

## 3. Theorem: sidewise compatibility

**Theorem.** Under h_L,h_R>0, the two affine cutoff boundaries do not overlap through the wall thickness if and only if

U<=L, D<=L.  (2)

**Proof.** Parameterize the transverse coordinate by q in [-h_R,h_L]. Each cutoff line is nonparallel to the edge direction by the uniqueness premise, so its longitudinal coordinate is affine in q. The signed longitudinal gap between the B-owned and A-owned cutoff boundaries is therefore affine in q. An affine function on a closed interval is nonnegative everywhere exactly when it is nonnegative at both endpoints. At q=h_L, the gap is L-(a_L+b_R)=L-U. At q=-h_R, it is L-(a_R+b_L)=L-D. This proves both directions. QED.

## 4. Corollary: centreline equality plus sidewise bounds

**Corollary.** If (2) holds and tau_A+tau_B=L, then U=D=L.

**Proof.** From (1),

h_R*(L-U)+h_L*(L-D)=(h_L+h_R)*(L-tau_A-tau_B)=0.

By (2), both L-U and L-D are nonnegative. Since both weights are strictly positive, their weighted sum can be zero only if both terms are zero. Hence U=D=L. QED.

This proves exact endpoint coincidence after orientation normalization: the A-left endpoint coincides with the B-right endpoint on the global left offset line, and the A-right endpoint coincides with the B-left endpoint on the global right offset line.

The converse implication without (2) is false. Centreline equality is only a weighted-average equality and can hide one-side overlap.

## 5. Exact asymmetric counterexample

Choose

L=10, h_L=2, h_R=1,
(a_L,a_R)=(2,3), (b_L,b_R)=(8,6).

Then

U=2+6=8, D=3+8=11.

The derived centreline sum is

tau_A+tau_B=(1*8+2*11)/3=10=L,

yet D=11>L: one side overlaps by exactly one unit. Thus scalar equality alone remains insufficient even with asymmetric thicknesses. Every individual station in this fixture lies within the finite edge interval; the failure is not caused by an out-of-range input.

For the compatible equality fixture, choose (b_L,b_R)=(7,8). Then U=D=10, the centreline sum is 10, and both physical port endpoints coincide exactly after endpoint reversal.

## 6. Executable exact-rational evidence

Added .github/scripts/test_adr006_r10_r27_asymmetric_port_identity.py.

The six tests cover:
- exact cutoff-line round-trip with h_L != h_R;
- endpoint reversal with swapped asymmetric widths and exact global port identity;
- a scalar-equality counterexample with one-side overlap under asymmetric widths;
- exhaustive rational combinations of four positive width values and half-unit side sums, checking the weighted-bound implication;
- affine-gap nonnegativity through the full wall thickness from its two endpoint values;
- rejection of a parallel cutoff.

The oracle uses only fractions.Fraction; no floating-point conversion or production geometry code is involved. GitHub Actions run 49088427615 completed SUCCESS on exact head SHA a8dcf60e6709ba731db788a3ae8ac911a2f39b78. The validate job passed syntax validation and the full 252-test regression suite in 38.877 seconds. All six new test methods appear in the job log with result ok. The analyze job was skipped by pull_request policy; no GigaChat independent audit was performed.

## 7. Boundaries and remaining Stage 3 work

PROVEN:
- the sidewise compatibility equivalence for two affine cutoff boundaries under the stated local-frame and positive-thickness premises;
- the weighted centreline identity with endpoint width reversal;
- the corollary that sidewise non-overlap plus centreline equality forces exact port endpoint coincidence;
- an asymmetric scalar-equality counterexample.

NOT ESTABLISHED:
- how R-10 selects or generates the cutoff line;
- how R-27 creates and persists the logical-to-physical trim record;
- general oblique physical-port EPC pairwise oracle or coupled solver;
- duplicate same-direction ray policy;
- short-wall equality/overrun and seam policy;
- local arrangement output and production conformance;
- owner ratification or independent auditor acceptance.

**Stage 3 remains OPEN. ADR-006 remains OPEN. Implementation Gate remains NOT AUTHORIZED.**
