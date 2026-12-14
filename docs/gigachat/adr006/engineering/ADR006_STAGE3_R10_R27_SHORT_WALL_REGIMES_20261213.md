# ADR-006 Stage 3 — Oblique short-wall regime classification

**Date:** 2026-12-13  
**Status:** Exact classification derived under Rev 2.7 premises; owner policy remains OPEN  
**Roadmap:** Stage 3 of 5 — local ownership, interface ports and coupled feasibility  
**Scope:** two endpoint-owned oblique cutoff boundaries on one finite wall edge  
**No production implementation or owner decision is claimed.**

## 1. Why the scalar short-wall rule is no longer sufficient

The source-era scalar rule checks τ_A+τ_B against L. Rev 2.7 correctly replaces scalar-only physical compatibility with two sidewise sums:

[
U=s_{A,L}+s_{B,R},qquad D=s_{A,R}+s_{B,L}.
]

The exact no-overlap condition is U<=L and D<=L. For positive half-thicknesses,

[
	au_A+	au_B=rac{h_R U+h_L D}{h_L+h_R}.
]

This weighted-average identity means the scalar condition is necessary when both side constraints hold, but it is not sufficient. A scalar sum below L can coexist with one-side overlap.

## 2. Exact regime partition

For L>0 and h_L,h_R>0:

| Exact side condition | Geometric classification | What is established |
|---|---|---|
| U<L and D<L | POSITIVE_BODY | Strictly positive longitudinal gap at both offset sides; affine gap is positive throughout thickness. |
| U=L and D<L, or U<L and D=L | TAPERED_CONTACT | No overlap; gap is zero at one offset side and positive at the other. The two port segments share exactly one endpoint, not the full segment. |
| U=L and D=L | SHARED_SEAM | Both port endpoints coincide after orientation normalization; no positive-length regular-body interval remains across the wall thickness. |
| U>L or D>L | OVERLAP | The affine gap is negative at at least one offset side; separate endpoint-owned trims overlap. |

The classification is geometric, not a normative acceptance policy. In particular, the owner must decide whether TAPERED_CONTACT is valid output or a controlled rejection. For SHARED_SEAM, the contract must select a single shared seam identity or explicit rejection. For OVERLAP, the source lists strict atomic rejection and super-junction clustering as alternatives; neither is silently selected here.

## 3. Exact counterexamples to scalar-only classification

Let L=10, h_L=2, h_R=1, A stations (2,3).

### 3.1 Scalar sum below L, but one side overlaps

Choose B stations (b_L,b_R)=(5,9). Then U=11 and D=8, so

[
	au_A+	au_B=rac{1cdot11+2cdot8}{3}=9<10,
]

yet U>L by one unit. A scalar-only check would accept this overlapping pair of endpoint trims.

### 3.2 Scalar equality, but one side overlaps

Choose (b_L,b_R)=(8,6). Then U=8 and D=11, and

[
	au_A+	au_B=rac{1cdot8+2cdot11}{3}=10=L.
]

One side still overlaps by one unit. This is the asymmetric-width version of the scalar-equality trap.

### 3.3 One-side contact is not a full shared seam

Choose (b_L,b_R)=(5,8). Then U=10 and D=8. The ports share the endpoint on the global left offset line, but their other endpoints differ. The centreline sum is 26/3, below L. This is a tapered-contact regime, not a shared full port.

### 3.4 Full shared seam

Choose (b_L,b_R)=(7,8). Then U=D=10. Both port endpoints coincide exactly after endpoint reversal. This is the only one of the four regimes above that establishes a complete shared physical port segment.

## 4. Proof of the regime partition

The signed longitudinal gap g(q) between the two cutoff boundaries is affine in the transverse coordinate q over [-h_R,h_L]. Its endpoint values are

[
g(h_L)=L-U,qquad g(-h_R)=L-D.
]

An affine function is strictly positive on the whole closed interval exactly when both endpoint values are strictly positive. It is nonnegative exactly when both endpoint values are nonnegative. It is negative somewhere exactly when at least one endpoint value is negative.

If both endpoint gaps are zero, the affine gap is identically zero; the two cutoff lines coincide over the wall thickness and their physical port segments are identical. If exactly one endpoint gap is zero and the other positive, the ports meet at one endpoint only. These observations establish the four-way geometric partition above. They do not determine whether the owner wants to accept or reject the degenerate contact cases.

## 5. Executable exact-rational evidence

Added .github/scripts/test_adr006_r10_r27_short_wall_regimes.py.

Six tests cover:
- strict positive body gap;
- one-side contact and non-identity of the complete ports;
- full shared-seam endpoint identity;
- scalar centreline sum below L despite one-side overlap;
- scalar centreline equality despite one-side overlap;
- the positive-width implication from both sidewise bounds to the scalar bound over an exhaustive finite rational grid.

The test module uses fractions.Fraction only. It is a research classification oracle, not production geometry or an approved owner policy. GitHub Actions run 49088738031 completed SUCCESS on exact head SHA 2b97b25800121d9e808e8d9e3f61f4266b482545. The validate job passed syntax validation and the complete 258-test regression suite in 27.113 seconds. All six new short-wall test methods appear in the job log with result ok. The analyze job was skipped by pull_request policy; no GigaChat independent audit was performed.

## 6. Required owner decisions and remaining Stage 3 work

1. TAPERED_CONTACT: accept a zero-gap-at-one-side tapered wall-body interface, or reject it under a stricter positive-clearance/port-isolation rule.
2. SHARED_SEAM: create one stable shared seam identity, or reject zero-length regular-body ownership.
3. OVERLAP: strict fail-fast atomic rejection, or an explicitly specified super-junction cluster path.
4. Define deterministic error/result IDs and transaction rollback behavior for each rejected regime.
5. Connect the selected policy to R-07 priority, R-10 cutoff generation, R-19 atomicity and R-27 physical edge ownership.
6. Extend EPC from scalar stations to complete physical trim-boundary records for general oblique ports.

**PROVEN:** the four-way geometric classification under the stated premises.  
**OWNER DECISION REQUIRED:** acceptance/rejection and topology policy for TAPERED_CONTACT, SHARED_SEAM and OVERLAP.  
**NOT ESTABLISHED:** R-10 cutoff generation, general oblique EPC solver, local arrangement output and production conformance.

**Stage 3 remains OPEN. ADR-006 remains OPEN. Implementation Gate remains NOT AUTHORIZED.**


## 8. CI verification

GitHub Actions run 49088738031 completed SUCCESS on exact head SHA 2b97b25800121d9e808e8d9e3f61f4266b482545. The validate job passed Python syntax validation and the complete 258-test regression suite in 27.113 seconds, terminal result OK. All six tests in test_adr006_r10_r27_short_wall_regimes.py appear in the job log with result ok. The analyze job was SKIPPED by pull_request policy; no GigaChat independent audit was performed.

This verifies the exact-rational research classification tests only. It does not choose the owner policy for contact/overlap regimes, implement production geometry, or close Stage 3.
