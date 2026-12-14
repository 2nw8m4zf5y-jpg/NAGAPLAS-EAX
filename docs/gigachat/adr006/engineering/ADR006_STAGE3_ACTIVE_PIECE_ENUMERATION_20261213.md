# ADR-006 Stage 3 — exact active-piece enumeration for the EPC pairwise oracle

**Date:** 2026-12-13  
**Mode:** Engineering mathematical derivation + exact rational reference implementation  
**Status:** PAIRWISE ACTIVE-PIECE CONSTRUCTION PROVEN UNDER DECLARED MODEL; RATIONAL PROTOTYPE VERIFIED; COUPLED SOLVER NOT CLOSED  
**Candidate baseline:** `engineering/adr006-candidate-contract-20261212` at `d1358e89857a80db4358dc27efb12f4bd855da10`  
**Contract baseline:** `ADR006_CANDIDATE_CONTRACT_REV2.2.md` at the candidate branch SHA above. The source manifest SHA-256 `4e441480c853f6fd9930b50bcc6d484d1a259b2b05432d7c473533ec597a9f78` identifies the PART-001…PART-019 source mirror; the active-piece equations and coupled-solver premise are taken from the pairwise-oracle and coupled-station engineering reports, not attributed to PART-009…PART-012 verbatim.  
**Scope:** Stage 3, PART-009…PART-012; constructive finite enumeration of each `f_ij` and the finite coupled-LP interface.

## 1. Executive result

The earlier coupled-solver note proved that each `f_ij` is a finite concave piecewise-linear value function, but left the active-piece generator abstract: “enumerate every affine segment” was a premise of the completeness theorem, not yet a reproducible construction.

This report closes that pairwise construction gap for exact rational unit-direction coefficients and gives a finite exact algorithm that extends structurally to exact algebraic coefficients:

1. write the pairwise feasible region as six parameterized half-planes in `(v,r)`;
2. enumerate all non-parallel pairs of the six boundary lines (at most 15 candidate vertices);
3. solve each candidate vertex as an affine function of station `x=τ_j`;
4. intersect its six feasibility inequalities with `[0,L_j]`, obtaining one closed interval or the empty set;
5. enumerate every crossing of two candidate objective-affine functions over their overlapping feasibility intervals;
6. sort all interval endpoints and objective crossings, select the maximum active affine function on each open cell, and verify every breakpoint exactly;
7. return NOT CERTIFIED (never an incomplete function) if coverage, endpoint agreement, or exact comparisons fail.

The coarse finite bound is at most 15 candidate vertex functions, at most 137 breakpoints (two domain endpoints, at most 30 candidate-interval endpoints, and at most 105 pairwise objective crossings), and therefore at most 136 open cells before coalescing identical adjacent pieces.

A standard-library `Fraction` oracle and deterministic tests were added. Four test methods pass, including 500 exact rational Pythagorean-direction fixtures and 4,436 exact station evaluations against an independently implemented rational polygon-clipping oracle. This verifies the rational prototype and finite fixtures only. It is not production geometry evidence and does not implement the complete multi-pair LP search.

## 2. Exact pairwise LP

Use the ray-`j` frame and the definitions in the pairwise oracle:

\[
c=u_i\cdot u_j,\qquad \sigma=u_i\times u_j,\qquad c^2+\sigma^2=1.
\]

For `x=τ_j`, the feasible set is:

\[
K_{ij}(x)=\left\{(v,r):
\begin{array}{l}
0\le v\le x,\\
-h_j^R\le r\le h_j^L,\\
-h_i^R\le \sigma v+cr\le h_i^L
\end{array}\right\},
\]

and the objective is:

\[
f_{ij}(x)=\max_{(v,r)\in K_{ij}(x)}(cv-\sigma r).
\]

For every `x∈[0,L_j]`, `K_ij(x)` is nonempty because `(v,r)=(0,0)` is feasible, and it is compact because it is contained in `[0,x]×[-h_j^R,h_j^L]`. The value is therefore finite and attained. The inclusion of `x=0` is the closed-domain extension used by the LP relaxation; a positive common slack forces every participating station positive because `f_ij(x)≥0`.

The six inequalities in `A v+B r≤C_0+C_1 x` form are:

| Boundary ID | A | B | C0 | C1 |
|---|---:|---:|---:|---:|
| B0: `v≥0` | -1 | 0 | 0 | 0 |
| B1: `v≤x` | 1 | 0 | 0 | 1 |
| B2: `r≥-h_j^R` | 0 | -1 | `h_j^R` | 0 |
| B3: `r≤h_j^L` | 0 | 1 | `h_j^L` | 0 |
| B4: `σv+cr≥-h_i^R` | `-σ` | `-c` | `h_i^R` | 0 |
| B5: `σv+cr≤h_i^L` | `σ` | `c` | `h_i^L` | 0 |

No division by `c` or `σ` is required. Parallel boundary pairs are skipped by an exact zero-determinant test. This handles exact parallel, antiparallel and perpendicular cases without a small-sine denominator.

## 3. Lemma A — every maximizing point is represented by a candidate affine vertex

Each boundary line has coefficients independent of `x` and a right-hand side affine in `x`. The intersection of any two non-parallel boundary lines is therefore:

\[
v(x)=v_0+v_1x,\qquad r(x)=r_0+r_1x.
\]

There are `C(6,2)=15` boundary-line pairs. Every candidate intersection is tested against all six inequalities. Each test is an affine inequality in `x`; intersecting those six half-lines with `[0,L_j]` gives one closed feasibility interval, possibly empty or a singleton.

For a fixed `x`, `K_ij(x)` is a bounded polyhedron in `R²`. A linear objective attains its maximum at an extreme point. Every extreme point of a nonempty bounded polyhedron in `R²`, including a lower-dimensional segment or singleton, is the intersection of at least two non-parallel active boundary lines. Therefore the finite candidate list contains at least one maximizing candidate at every `x∈[0,L_j]`.

On a candidate's feasibility interval, its objective is affine:

\[
c\,v(x)-\sigma\,r(x)=b_k+a_kx.
\]

Consequently `f_ij` is the pointwise maximum of a finite collection of affine functions, each restricted to a closed interval.

**Conclusion:** the active-candidate set is finite and complete under the exact pairwise LP premises.

## 4. Lemma B — the explicit breakpoint set is complete

Let the nonempty candidate functions be `g_k(x)=a_kx+b_k`, each valid on a closed interval `[l_k,u_k]`.

The feasible candidate set can change only at one of the finitely many interval endpoints `l_k,u_k`. The ordering of two candidate objective values can change only where their affine functions cross, and only while both candidates are feasible. For every overlapping pair of validity intervals, compute the exact crossing if the slopes differ and include it when it lies in the overlap.

Let `B` contain:
- `0` and `L_j`;
- every candidate validity-interval endpoint;
- every in-overlap crossing of two candidate objective lines.

Between consecutive sorted values in `B`, no candidate enters or leaves the feasible set and no two candidate objective lines change order. Therefore one fixed candidate is maximal throughout each open cell. Evaluating at an exact rational/algebraic midpoint identifies that active formula.

At every breakpoint, independently evaluate the maximum over all feasible candidate vertices and require agreement with at least one adjacent closed affine piece. Adjacent pieces must agree at their shared endpoint. If these checks fail, the generator must return NOT CERTIFIED.

There are at most 15 candidate functions. Thus:

\[
|B|\le 2+2(15)+\binom{15}{2}=137,
\]

so there are at most 136 open cells before adjacent identical affine pieces are coalesced. This is a coarse worst-case combinatorial bound, not a runtime guarantee.

**Conclusion:** this construction supplies the previously abstract finite active-piece enumeration required by the coupled-LP completeness theorem.

## 5. Coupled solver integration and variable-scope correction

Let `P` be the finite set of directed eligible pairs, with both orientations included for each eligible unordered pair. Let `I_P` be the station variables that participate in at least one directed pair. Let `I_E` contain every endpoint station variable needed by the finite edge-ownership constraints, including an opposite-end station that may not itself participate in any pair.

For each pair `p=(i,j)`, choose one active piece:

\[
f_{ij}(x)=a_{p,k}x+b_{p,k},\quad x\in[\alpha_{p,k},\beta_{p,k}].
\]

For one complete piece assignment, the LP includes:

\[
\alpha_{p,k}\le \tau_j\le\beta_{p,k},
\]

\[
\tau_i-a_{p,k}\tau_j-b_{p,k}\ge\delta,
\]

\[
\tau_{A,e}\ge0,\quad\tau_{B,e}\ge0,\quad
\tau_{A,e}+\tau_{B,e}\le L_e,\quad\delta\ge0.
\]

The objective is to maximize `δ`. Since `(v,r)=(0,0)` is feasible for every pairwise set, `f_ij≥0`. Both orientations are present, so every variable in `I_P` has an outgoing pair constraint and `δ>0` implies its station is positive. No separate `τ_i≥δ` row is needed for those participants.

**Scope correction to the earlier standalone solver draft:** a row `τ_i≥δ` applied indiscriminately to every station in `I_E` can impose an EPC positivity requirement on an isolated or otherwise unpaired endpoint. That station has no pairwise EPC obligation. The row must be omitted, or restricted to `I_P` where it is redundant. Non-participating endpoint stations remain nonnegative and are governed by their edge-ownership and R-10/R-27 rules. If `P` is empty, the EPC optimizer is bypassed entirely as already required by Candidate Rev 2.2.

For nonempty `P`, each piece assignment is a closed LP region. The complete finite search is the Cartesian product of the pairwise piece lists. Every feasible strict vector lies in at least one such assignment because the piece intervals cover the full closed station domain; every assignment LP with `δ>0` satisfies the corresponding strict pairwise inequalities. Thus exhaustive exact/certified enumeration is complete for the strict sufficient isolated-port system, not for endpoint-owned EPC cases that can pass at equality.

The existing Candidate Rev 2.2 objective remains: maximize common station slack, then minimize total trim on the maximum-slack face, then lexicographically select by stable half-edge ID. This is a candidate policy, not a mathematical necessity, and remains subject to owner ratification. The piece-assignment search can be exponential; finite does not mean acceptably fast. Any pruning must preserve a proof that all unvisited assignments cannot improve the certified optimum.

## 6. Exact rational reference implementation

Added:
- `.github/scripts/adr006_epc_active_piece_oracle.py`
- `.github/scripts/test_adr006_epc_active_piece_oracle.py`
- `docs/gigachat/reports/ADR006_STAGE3_ACTIVE_PIECE_ENUMERATION_TEST_LOG_20261213.txt`

The implementation:
- uses only Python standard-library `Fraction`;
- rejects float inputs rather than silently rationalizing approximate values;
- requires the exact unit-pair identity `c²+σ²=1`;
- enumerates all non-parallel pairs of six boundary lines;
- derives each candidate's exact feasible station interval;
- enumerates all objective crossings on overlapping intervals;
- checks full domain coverage and exact breakpoint continuity;
- raises on any uncertified or incomplete partition.

The tests use an independently implemented exact Sutherland–Hodgman clipping oracle, not the candidate-vertex implementation itself. The three fixed rational fixtures are transcribed from `ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md` §§7.7–7.8 (the two near-parallel cases and the six-vertex case); they are report-derived fixtures, not direct quotations from PART-011.

### Executed result

| Check | Result |
|---|---:|
| Unit test methods | 4 PASS |
| Deterministic rational fixtures | 500 |
| Exact station evaluations against independent clipping | 4,436 |
| Fixtures with more than one active affine piece | 142 |
| Pairwise-oracle-report exact fixtures (§§7.7–7.8) | 3 PASS |
| Same-direction / opposite-direction / perpendicular limits | PASS |
| Non-unit and inexact float input rejection | PASS |

The exact local stdout, stderr, exit code and source checksums are recorded in `ADR006_STAGE3_ACTIVE_PIECE_ENUMERATION_TEST_LOG_20261213.txt`. This is a local reference-oracle run. GitHub Actions validation on the resulting repository commit is a separate pending gate. The tests do not exercise product C++ geometry, Kotlin/JNI parity, Android ABI behavior, the multi-pair coupled LP, or the actual arrangement/port output.

## 7. Findings

### EPC-SOLVER-03 — active-piece generation was previously abstract

**Severity:** MAJOR  
**Disposition:** PAIRWISE CONSTRUCTION GAP CLOSED MATHEMATICALLY; RATIONAL REFERENCE VERIFIED.

The prior note established finite piecewise-linearity but did not give a reproducible algorithm for finding every basis interval and breakpoint. Sections 2–4 provide a complete finite construction with a 15-candidate bound and an exact rational implementation.

### EPC-SOLVER-04 — solver station index set must distinguish pair participants from edge-coupled endpoints

**Severity:** MAJOR  
**Disposition:** CONTRACT CLARIFICATION REQUIRED; no production implementation claim.

The earlier standalone solver draft used `τ_i≥δ` for “every station i” without defining whether its station index set excludes isolated/unpaired endpoint stations. If such a station is included, the row adds a constraint not implied by EPC and can change feasibility. Define `I_P` and `I_E` separately and omit the row; pair constraints already imply positive stations for `I_P`. This finding concerns the earlier draft, not a claim that Candidate Rev 2.2 currently contains that extra row.

### EPC-SOLVER-05 — finite enumeration is not a practical complexity guarantee

**Severity:** MAJOR  
**Disposition:** OPEN PERFORMANCE / ALGORITHM ENGINEERING ITEM.

The pairwise generator has a small finite upper bound, but the complete assignment count is the product of piece counts over all directed pairs. This is exponential in pair count. The mathematical completeness proof is not a performance proof. Benchmarking, exact LP certificate generation, and safe branch-and-bound remain open under R-29 and the numeric contract.

## 8. Required next work and status

**PROVEN**
- Every pairwise LP optimum is represented by one of at most 15 affine candidate vertex functions.
- Each candidate's feasible station domain is one closed interval.
- All active-formula changes occur at candidate interval endpoints or pairwise objective crossings.
- The stated breakpoint set is complete; the coarse bound is 137 breakpoints / 136 open cells.
- Exhaustive active-piece assignments with common slack are complete for the strict sufficient pairwise system, conditional on exact/certified LP solution and complete pairwise piece lists.

**VERIFIED**
- Exact rational reference implementation passes four test methods.
- 500 deterministic rational fixtures and 4,436 exact station evaluations agree with an independently implemented clipping oracle.
- Three fixed near-parallel, near-antiparallel and six-vertex fixtures from the prior pairwise-oracle report match their exact expected values. These are finite cross-report regression fixtures, not source-PART-derived requirements.

**OPEN / NOT VERIFIED**
- Exact algebraic/certified comparison backend for normalized binary64 endpoint directions.
- Complete multi-pair LP enumerator and exact primal/dual certificates.
- Safe branch-and-bound and performance budget for realistic junction valence.
- Normative endpoint ownership, arrangement inventory and short-wall seam representation.
- Owner ratification of the station objective and candidate semantics.
- GigaChat independent contract review of this new exact active-piece construction.
- Production geometry tests, Native/Kotlin parity and target ABI conformance.

**Result taxonomy remains mandatory:**
- `FEASIBLE` only with a certified exact/certified solution and `δ*>0`;
- `STRICT_SUFFICIENT_SYSTEM_INFEASIBLE` only after every finite piece assignment is exhausted or a complete infeasibility certificate is established;
- `NOT CERTIFIED` for omitted/uncertain pieces, unresolved comparisons, missing exact arithmetic, interrupted search, or absent proof certificates;
- never promote strict sufficient-system infeasibility to full `EPC_INFEASIBLE` where endpoint-only contact remains permitted.

**Implementation Gate:** `NOT AUTHORIZED`.  
**Owner acceptance:** `NOT PERFORMED`.  
**Independent GigaChat review:** `PENDING`.

## 11. Pair-local algebraic direction extension boundary

Exact normalized direction coefficients from finite binary64 endpoints are represented in a pair-local Q(sqrt(D)) field; the multiquadratic compositum and pairwise active-piece integration are now CI-VERIFIED. The end-to-end wrapper enumerate_active_pieces_from_binary64_endpoints feeds exact dyadic endpoint coordinates into the multiquadratic active-piece oracle. Exact commit a80739d3bcee9520a571f51437a062f873a44bc7, workflow run 49120049880: 317 tests PASS, including eight active-piece integration tests. See ADR006_STAGE3_ALGEBRAIC_BACKEND_AND_SAFE_BRANCH_BOUND_20261213.md, ADR006_STAGE3_MULTQUADRATIC_COMPOSITUM_20261213.md and the corresponding reference modules. The coupled multi-pair LP and algebraic certificate verifier remain rational-only.


## 6. Final PR-head CI

The final documentation-integrated PR head is 85ecf7ae6f8a67d475f80f6af493c8e0f7b754f5. Workflow run 49120388397 completed SUCCESS: 317 tests in 35.145 seconds, including all eight algebraic active-piece integration tests, all twelve multiquadratic-field tests, all six LP certificate tests, and all seven A–Z ledger integrity tests. Analyze was skipped by pull_request policy. The exact code integration itself was also run on commit a80739d3bcee9520a571f51437a062f873a44bc7 in run 49120049880 (317 tests, 50.080 seconds).


## 7. Shared-field pair-set generation

The pairwise active-piece oracle now exposes enumerate_active_pieces_for_pair_set. It collects exact pair-local radicands in stable directed-pair ID order, constructs one shared multiquadratic basis, and returns all pairwise active pieces in that basis. Both directions of each unordered pair are mandatory; reverse direction coefficients and per-edge half-thickness ownership are checked exactly.

Exact commit ecbb60b1d5e468e4c41f42fe58a5703da5531c92; workflow run 49121392910; 325 tests in 26.314 seconds; all eight pair-set methods PASS. This does not yet feed the coupled multi-pair LP.
