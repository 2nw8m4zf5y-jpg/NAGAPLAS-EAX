# ADR-006 Stage 3 — exact active-piece enumeration

**Date:** 2026-12-13  
**Baseline:** Candidate Rev 2.2, branch engineering/adr006-candidate-contract-20261212, HEAD d1358e89857a80db4358dc27efb12f4bd855da10  
**Scope:** PART-009…PART-012; pairwise EPC active-piece generator and its coupled-LP interface.  
**Disposition:** Pairwise construction PROVEN under exact premises; rational prototype VERIFIED; coupled solver remains OPEN.

## Result

The earlier coupled-solver note proved finite piecewise-linearity but treated “enumerate every active piece” as a premise. This report supplies the missing constructive algorithm.

For x=tau_j, the pairwise feasible set is the intersection of six half-planes in (v,r):

- 0<=v<=x
- -h_j^R<=r<=h_j^L
- -h_i^R<=sigma*v+c*r<=h_i^L

The objective is cv-sigma*r, where c²+sigma²=1.

Every boundary has fixed left coefficients and a right side affine in x. Enumerate the at most 15 non-parallel pairs of the six boundary lines. Each intersection is an affine point (v0+v1*x,r0+r1*x). Testing it against all six inequalities gives one closed feasibility interval or the empty set. Its objective is affine on that interval.

The complete breakpoint set consists of:
1. 0 and L_j;
2. every candidate feasibility-interval endpoint;
3. every crossing of two candidate objective lines that lies in their overlapping feasibility intervals.

Between consecutive sorted breakpoints, the feasible candidate set and ordering of objective lines are constant. One exact midpoint therefore identifies the maximum affine function on that cell. At every breakpoint, evaluate all feasible candidates and require exact agreement with an adjacent closed piece. Missing coverage or unresolved comparison returns NOT CERTIFIED.

A bounded 2-D polytope has an optimum at an extreme point, and every extreme point is the intersection of at least two non-parallel active boundary lines. Thus the finite candidate list contains a maximizer for every station in [0,L_j]. Each candidate feasibility domain is an interval because every remaining constraint is affine in x. This proves the generator complete under the exact pairwise LP premises.

There are at most 15 candidates, 30 feasibility endpoints, and 105 pairwise crossings: at most 137 breakpoints and 136 open cells before coalescing. This is a finite bound, not a runtime guarantee.

## Coupled-system correction

Distinguish I_P, station variables that participate in at least one directed eligible pair, from I_E, all endpoint station variables needed for edge ownership. Both pair orientations are present. Since (v,r)=(0,0) is feasible, f_ij>=0; every variable in I_P has an outgoing pair constraint, so delta>0 already implies positive station values. A separate tau_i>=delta row is redundant for I_P and must not be applied to every variable in I_E: that could impose an EPC positivity requirement on an isolated/unpaired endpoint. Non-participants remain governed by edge ownership and R-10/R-27. Empty P still bypasses the optimizer.

The complete finite search chooses one closed affine piece per directed pair and solves the corresponding LP with pair interval constraints, common slack, nonnegative endpoint stations and edge trim sums. It is complete for the strict sufficient isolated-port system only, conditional on exact/certified LP solutions. It does not decide endpoint-owned EPC equality cases.

## Executable evidence

Added an exact standard-library Fraction oracle and unittest suite:
- .github/scripts/adr006_epc_active_piece_oracle.py
- .github/scripts/test_adr006_epc_active_piece_oracle.py

Local result: 4 test methods PASS; 500 deterministic rational Pythagorean-direction fixtures; 4,436 exact station evaluations agree with an independently implemented rational polygon-clipping oracle; 142 fixtures contain multiple active affine pieces. Source-derived near-parallel, near-antiparallel and six-vertex fixtures match exact expected values. Parallel, antiparallel and perpendicular limits pass. Float inputs are rejected rather than silently rationalized.

This validates the rational reference oracle only. General normalized binary64-derived algebraic directions, complete multi-pair LP search, primal/dual certificates, branch-and-bound, production geometry, Native/Kotlin parity and target ABI remain open.

## Findings

- EPC-SOLVER-03 (MAJOR): active-piece generation was previously abstract. Pairwise construction gap now closed mathematically; rational prototype verified.
- EPC-SOLVER-04 (MAJOR): the earlier standalone PR #68 draft does not distinguish pair participants from all edge-coupled station variables. Define I_P/I_E and omit the global tau_i>=delta row; otherwise isolated endpoints may be overconstrained.
- EPC-SOLVER-05 (MAJOR): finite piece assignment count is exponential. Performance, exact LP certificates and safe pruning remain open.

## Status

PROVEN: finite pairwise candidate-vertex and breakpoint construction; completeness of exhaustive piece assignments for the strict sufficient system, conditional on exact/certified LP solutions.

VERIFIED: four local test methods; 500 fixtures; 4,436 exact station comparisons; 142 multi-piece fixtures.

OPEN: algebraic coefficient backend; complete multi-pair LP solver; exact primal/dual certificates; branch-and-bound/performance; endpoint ownership and short-wall policy; owner ratification; GigaChat independent review; production geometry and target ABI conformance.

Result taxonomy: FEASIBLE only with certified delta*>0; STRICT_SUFFICIENT_SYSTEM_INFEASIBLE only after exhaustive certified search or complete infeasibility certificate; NOT CERTIFIED for incomplete pieces, unresolved comparisons, interrupted search or absent proof certificates. Never promote strict sufficient-system infeasibility to full EPC_INFEASIBLE where endpoint-only contact is permitted.

Implementation Gate: NOT AUTHORIZED. Owner acceptance: NOT PERFORMED. Independent GigaChat review: PENDING.